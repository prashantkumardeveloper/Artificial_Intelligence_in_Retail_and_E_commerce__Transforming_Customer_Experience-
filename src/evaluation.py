"""Model evaluation loaders, paper benchmarks, and Plotly chart builders."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import APP_CONFIG

# Published benchmarks directly from Table I of Prajapati et al. (2024).
# Strictly kept separate from experimental runs on synthetic data.
PAPER_REPORTED_RESULTS = [
    {
        "model": "Logistic Regression",
        "accuracy": 89.4,
        "precision": 88.7,
        "recall": 87.9,
        "f1_score": 88.3,
    },
    {
        "model": "Random Forest",
        "accuracy": 93.1,
        "precision": 92.6,
        "recall": 92.2,
        "f1_score": 92.4,
    },
    {
        "model": "XGBoost",
        "accuracy": 95.0,
        "precision": 94.5,
        "recall": 94.1,
        "f1_score": 94.3,
    },
    {
        "model": "Proposed Hybrid AI Model",
        "accuracy": 96.7,
        "precision": 96.2,
        "recall": 95.9,
        "f1_score": 96.0,
    },
]


def _load_json(filename: str, reports_dir: Path | str | None = None) -> dict[str, Any] | None:
    r_dir = Path(reports_dir) if reports_dir is not None else APP_CONFIG.reports_dir
    path = r_dir / filename
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def load_experimental_metrics(reports_dir: Path | str | None = None) -> dict[str, Any] | None:
    return _load_json("experimental_metrics.json", reports_dir)


def load_confusion_matrices(reports_dir: Path | str | None = None) -> dict[str, Any] | None:
    return _load_json("confusion_matrices.json", reports_dir)


def load_feature_importances(reports_dir: Path | str | None = None) -> dict[str, Any] | None:
    return _load_json("feature_importances.json", reports_dir)


def build_paper_vs_experimental_comparison(reports_dir: Path | str | None = None) -> pd.DataFrame:
    """Merge published Table I benchmarks with measured experimental results."""
    paper_df = pd.DataFrame(PAPER_REPORTED_RESULTS).rename(
        columns={
            "model": "Model",
            "accuracy": "Paper Accuracy (%)",
            "precision": "Paper Precision (%)",
            "recall": "Paper Recall (%)",
            "f1_score": "Paper F1 (%)",
        }
    )

    exp_payload = load_experimental_metrics(reports_dir)
    if not exp_payload or not exp_payload.get("metrics"):
        for col in ("Our Accuracy (%)", "Our Precision (%)", "Our Recall (%)", "Our F1 (%)", "Our ROC-AUC (%)", "Diff Acc (%)", "Diff F1 (%)"):
            paper_df[col] = 0.0
        return paper_df

    exp_df = pd.DataFrame(exp_payload["metrics"]).rename(
        columns={
            "model": "Model",
            "accuracy": "Our Accuracy (%)",
            "precision": "Our Precision (%)",
            "recall": "Our Recall (%)",
            "f1_score": "Our F1 (%)",
            "roc_auc": "Our ROC-AUC (%)",
        }
    )
    # Match XGBoost fallback naming if ever encountered
    exp_df["Model"] = exp_df["Model"].replace(
        {"HistGradientBoosting (XGBoost Fallback)": "XGBoost"}
    )

    merged = paper_df.merge(exp_df, on="Model", how="left")
    merged["Diff Acc (%)"] = (merged["Our Accuracy (%)"] - merged["Paper Accuracy (%)"]).round(2)
    merged["Diff F1 (%)"] = (merged["Our F1 (%)"] - merged["Paper F1 (%)"]).round(2)
    return merged[
        [
            "Model",
            "Paper Accuracy (%)",
            "Our Accuracy (%)",
            "Diff Acc (%)",
            "Paper F1 (%)",
            "Our F1 (%)",
            "Diff F1 (%)",
            "Paper Precision (%)",
            "Our Precision (%)",
            "Paper Recall (%)",
            "Our Recall (%)",
            "Our ROC-AUC (%)",
        ]
    ]


def plot_metrics_comparison_chart(metrics_df: pd.DataFrame, title: str) -> go.Figure:
    melted = metrics_df.melt(
        id_vars="model",
        value_vars=["accuracy", "precision", "recall", "f1_score", "roc_auc"],
        var_name="Metric",
        value_name="Score (%)",
    )
    melted["Metric"] = melted["Metric"].replace(
        {
            "accuracy": "Accuracy",
            "precision": "Precision",
            "recall": "Recall",
            "f1_score": "F1-Score",
            "roc_auc": "ROC-AUC",
        }
    )
    fig = px.bar(
        melted,
        x="model",
        y="Score (%)",
        color="Metric",
        barmode="group",
        title=title,
        color_discrete_sequence=["#2563EB", "#0EA5E9", "#10B981", "#6366F1", "#F59E0B"],
    )
    fig.update_layout(
        template="plotly_white",
        yaxis=dict(range=[45, 100]),
        height=410,
        title=dict(text=title, x=0.0, y=0.96),
        legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="center", x=0.5, title_text=""),
        margin=dict(l=30, r=20, t=55, b=90),
    )
    return fig


def plot_radar_comparison(metrics_df: pd.DataFrame, title: str) -> go.Figure:
    categories = ["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]
    cols = ["accuracy", "precision", "recall", "f1_score", "roc_auc"]
    colors = ["#64748B", "#0EA5E9", "#10B981", "#2563EB"]

    fig = go.Figure()
    for idx, (_, row) in enumerate(metrics_df.iterrows()):
        vals = [float(row[c]) for c in cols]
        fig.add_trace(
            go.Scatterpolar(
                r=vals + [vals[0]],
                theta=categories + [categories[0]],
                fill="toself",
                opacity=0.25 if idx < len(metrics_df) - 1 else 0.38,
                name=row["model"],
                line=dict(color=colors[idx % len(colors)], width=2),
            )
        )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[50, 100])),
        title=dict(text=title, x=0.0, y=0.96),
        template="plotly_white",
        height=410,
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
        margin=dict(l=65, r=65, t=55, b=90),
    )
    return fig


def plot_roc_curves(roc_curves: dict[str, dict[str, list[float]]], metrics_df: pd.DataFrame) -> go.Figure:
    auc_map = {r["model"]: r["roc_auc"] for _, r in metrics_df.iterrows()}
    colors = ["#64748B", "#0EA5E9", "#10B981", "#2563EB"]
    fig = go.Figure()
    for idx, (model_name, coords) in enumerate(roc_curves.items()):
        auc_val = auc_map.get(model_name, 0.0)
        fig.add_trace(
            go.Scatter(
                x=coords["fpr"],
                y=coords["tpr"],
                mode="lines",
                name=f"{model_name} (AUC = {auc_val:.1f}%)",
                line=dict(color=colors[idx % len(colors)], width=2.5),
            )
        )
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Random Baseline",
            line=dict(color="#CBD5E1", dash="dash"),
        )
    )
    fig.update_layout(
        title="ROC-AUC Curve Comparison (Test Split)",
        xaxis_title="False Positive Rate",
        yaxis_title="True Positive Rate",
        template="plotly_white",
        height=380,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def plot_confusion_matrix_heatmap(model_name: str, cm: dict[str, int]) -> go.Figure:
    z = [[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]]
    labels = [
        [f"TN: {cm['tn']}", f"FP: {cm['fp']}"],
        [f"FN: {cm['fn']}", f"TP: {cm['tp']}"],
    ]
    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=["Predicted: No Purchase", "Predicted: Purchase"],
            y=["Actual: No Purchase", "Actual: Purchase"],
            text=labels,
            texttemplate="%{text}",
            textfont={"size": 15},
            colorscale="Blues",
            showscale=True,
        )
    )
    fig.update_layout(
        title=f"Confusion Matrix — {model_name}",
        template="plotly_white",
        height=340,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


def plot_feature_importance_chart(model_name: str, fi_dict: dict[str, float]) -> go.Figure:
    df = pd.DataFrame(
        [{"Feature": k.replace("_", " ").title(), "Importance (%)": v} for k, v in fi_dict.items()]
    ).sort_values("Importance (%)", ascending=True)
    fig = px.bar(
        df,
        x="Importance (%)",
        y="Feature",
        orientation="h",
        title=f"Predictive Feature Drivers — {model_name}",
        color="Importance (%)",
        color_continuous_scale="Blues",
    )
    fig.update_layout(
        template="plotly_white",
        height=380,
        showlegend=False,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig
