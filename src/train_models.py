"""Machine Learning training and evaluation pipeline for Customer Purchase Prediction.

Implements Logistic Regression, Random Forest, XGBoost, and a Soft-Voting
Hybrid Ensemble using a reproducible stratified 80/20 train/test split.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.config import APP_CONFIG
from src.generate_demo_data import generate_all_datasets

try:
    from xgboost import XGBClassifier

    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

FEATURE_COLUMNS = [
    "pages_viewed",
    "time_on_site_min",
    "cart_additions",
    "previous_purchases",
    "avg_order_value",
    "discount_offered_pct",
    "loyalty_score",
    "email_click_rate",
    "chatbot_engaged",
    "price_sensitivity",
    "days_since_last_visit",
]
TARGET_COLUMN = "purchased"

MODEL_FILE_MAP = {
    "Logistic Regression": "logistic_regression.joblib",
    "Random Forest": "random_forest.joblib",
    "XGBoost": "xgboost.joblib",
    "Proposed Hybrid AI Model": "hybrid_ensemble.joblib",
}


def load_or_generate_ml_dataset(seed: int = 42) -> pd.DataFrame:
    """Load the synthetic ML dataset from CSV or generate it deterministically."""
    csv_path = APP_CONFIG.data_dir / "synthetic_model_data.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        if all(col in df.columns for col in FEATURE_COLUMNS + [TARGET_COLUMN]):
            return df
    datasets = generate_all_datasets(seed=seed, export_csv=True)
    return datasets["synthetic_model_data"]


def _build_models(random_seed: int) -> dict[str, Any]:
    lr = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=random_seed)),
        ]
    )
    rf = RandomForestClassifier(
        n_estimators=180,
        max_depth=10,
        min_samples_leaf=4,
        random_state=random_seed,
        n_jobs=-1,
    )
    if HAS_XGBOOST:
        xgb_name = "XGBoost"
        xgb = XGBClassifier(
            n_estimators=160,
            max_depth=4,
            learning_rate=0.06,
            subsample=0.85,
            colsample_bytree=0.85,
            eval_metric="logloss",
            random_state=random_seed,
        )
    else:
        xgb_name = "HistGradientBoosting (XGBoost Fallback)"
        xgb = HistGradientBoostingClassifier(
            max_iter=160,
            max_depth=4,
            learning_rate=0.06,
            random_state=random_seed,
        )

    hybrid = VotingClassifier(
        estimators=[("lr", lr), ("rf", rf), ("xgb", xgb)],
        voting="soft",
        weights=[1.2, 1.0, 1.2],
    )
    return {
        "Logistic Regression": lr,
        "Random Forest": rf,
        xgb_name: xgb,
        "Proposed Hybrid AI Model": hybrid,
    }


def _extract_feature_importance(model_name: str, estimator: Any) -> dict[str, float] | None:
    """Extract normalized feature importances (%) where supported by the estimator."""
    raw_imp: np.ndarray | None = None
    if model_name == "Logistic Regression":
        clf = estimator.named_steps["clf"]
        raw_imp = np.abs(clf.coef_[0])
    elif hasattr(estimator, "feature_importances_"):
        raw_imp = np.asarray(estimator.feature_importances_, dtype=float)
    elif model_name == "Proposed Hybrid AI Model" and hasattr(estimator, "named_estimators_"):
        # Average normalized importances from LR + RF + XGB inside the ensemble
        sub_imps = []
        for sub_key, sub_est in estimator.named_estimators_.items():
            if sub_key == "lr":
                arr = np.abs(sub_est.named_steps["clf"].coef_[0])
            elif hasattr(sub_est, "feature_importances_"):
                arr = np.asarray(sub_est.feature_importances_, dtype=float)
            else:
                continue
            s = arr.sum()
            if s > 0:
                sub_imps.append(arr / s)
        if sub_imps:
            raw_imp = np.mean(sub_imps, axis=0)

    if raw_imp is None or raw_imp.sum() <= 0:
        return None
    norm = (raw_imp / raw_imp.sum()) * 100.0
    pairs = sorted(zip(FEATURE_COLUMNS, norm), key=lambda x: x[1], reverse=True)
    return {feat: round(float(val), 2) for feat, val in pairs}


def train_and_evaluate(
    random_seed: int | None = None,
    models_dir: Path | str | None = None,
    reports_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Train all 4 models on stratified 80/20 split, persist artifacts, and return evaluation payload."""
    seed = APP_CONFIG.ml_random_seed if random_seed is None else int(random_seed)
    m_dir = Path(models_dir) if models_dir is not None else APP_CONFIG.models_dir
    r_dir = Path(reports_dir) if reports_dir is not None else APP_CONFIG.reports_dir
    m_dir.mkdir(parents=True, exist_ok=True)
    r_dir.mkdir(parents=True, exist_ok=True)

    df = load_or_generate_ml_dataset(seed=seed)
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=seed, stratify=y
    )

    models = _build_models(seed)
    metrics_list: list[dict[str, Any]] = []
    confusion_matrices: dict[str, dict[str, int]] = {}
    feature_importances: dict[str, dict[str, float]] = {}
    roc_curves: dict[str, dict[str, list[float]]] = {}
    classification_reports: dict[str, dict[str, Any]] = {}

    for name, est in models.items():
        est.fit(X_train, y_train)
        y_pred = est.predict(X_test)
        y_prob = est.predict_proba(X_test)[:, 1]

        acc = accuracy_score(y_test, y_pred) * 100.0
        prec = precision_score(y_test, y_pred, zero_division=0) * 100.0
        rec = recall_score(y_test, y_pred, zero_division=0) * 100.0
        f1 = f1_score(y_test, y_pred, zero_division=0) * 100.0
        auc = roc_auc_score(y_test, y_prob) * 100.0

        metrics_list.append(
            {
                "model": name,
                "accuracy": round(float(acc), 2),
                "precision": round(float(prec), 2),
                "recall": round(float(rec), 2),
                "f1_score": round(float(f1), 2),
                "roc_auc": round(float(auc), 2),
            }
        )

        tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
        confusion_matrices[name] = {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp),
        }

        fpr, tpr, _ = roc_curve(y_test, y_prob)
        # Downsample ROC points cleanly for compact JSON storage
        step = max(1, len(fpr) // 60)
        roc_curves[name] = {
            "fpr": [round(float(v), 4) for v in fpr[::step]] + ([1.0] if fpr[-1] != fpr[::step][-1] else []),
            "tpr": [round(float(v), 4) for v in tpr[::step]] + ([1.0] if tpr[-1] != tpr[::step][-1] else []),
        }

        classification_reports[name] = classification_report(
            y_test,
            y_pred,
            target_names=["No Purchase (0)", "Purchase (1)"],
            output_dict=True,
            zero_division=0,
        )

        fi = _extract_feature_importance(name, est)
        if fi is not None:
            feature_importances[name] = fi

        filename = MODEL_FILE_MAP.get(name, "xgboost.joblib")
        joblib.dump(est, m_dir / filename)

    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "dataset_name": "synthetic_model_data.csv (Synthetic Retail Session Dataset)",
        "total_samples": int(len(df)),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "positive_rate_pct": round(float(y.mean() * 100.0), 2),
        "split_ratio": "80% Train / 20% Test (Stratified)",
        "random_seed": seed,
        "target_variable": "purchased (Binary Purchase Intent: 0 or 1)",
        "xgboost_native": HAS_XGBOOST,
        "features": FEATURE_COLUMNS,
        "metrics": metrics_list,
        "roc_curves": roc_curves,
        "classification_reports": classification_reports,
    }

    (r_dir / "experimental_metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    (r_dir / "confusion_matrices.json").write_text(json.dumps(confusion_matrices, indent=2), encoding="utf-8")
    (r_dir / "feature_importances.json").write_text(json.dumps(feature_importances, indent=2), encoding="utf-8")

    return payload


def predict_purchase_intent(
    features: dict[str, float],
    models_dir: Path | str | None = None,
) -> dict[str, Any]:
    """Run live customer purchase intent inference across all trained models."""
    m_dir = Path(models_dir) if models_dir is not None else APP_CONFIG.models_dir
    if not (m_dir / "hybrid_ensemble.joblib").exists():
        train_and_evaluate(models_dir=m_dir)

    row_df = pd.DataFrame([{col: float(features[col]) for col in FEATURE_COLUMNS}])
    predictions: list[dict[str, Any]] = []

    for model_name, filename in MODEL_FILE_MAP.items():
        model_path = m_dir / filename
        if not model_path.exists():
            continue
        est = joblib.load(model_path)
        prob = float(est.predict_proba(row_df)[0, 1])
        pred = int(prob >= 0.50)
        predictions.append(
            {
                "model": model_name,
                "probability_pct": round(prob * 100.0, 2),
                "prediction": "Likely to Purchase" if pred == 1 else "Low Purchase Intent",
                "predicted_class": pred,
            }
        )

    hybrid_entry = next((p for p in predictions if p["model"] == "Proposed Hybrid AI Model"), predictions[-1])
    return {
        "ensemble_probability_pct": hybrid_entry["probability_pct"],
        "ensemble_prediction": hybrid_entry["prediction"],
        "ensemble_class": hybrid_entry["predicted_class"],
        "model_breakdown": predictions,
    }


if __name__ == "__main__":
    result = train_and_evaluate()
    print(f"Trained 4 models on {result['total_samples']} samples (test={result['test_samples']}):")
    for m in result["metrics"]:
        print(
            f"  - {m['model']}: Acc={m['accuracy']:.2f}% | Prec={m['precision']:.2f}% | "
            f"Rec={m['recall']:.2f}% | F1={m['f1_score']:.2f}% | AUC={m['roc_auc']:.2f}%"
        )
