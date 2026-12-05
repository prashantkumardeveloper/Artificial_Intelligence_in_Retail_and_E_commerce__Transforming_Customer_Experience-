"""Hybrid Product Recommendation Engine with Explainable AI (XAI).

Combines:
1. Content-Based Filtering (TF-IDF + Cosine Similarity over product metadata & queries)
2. Collaborative Filtering (customer-product behavioral interaction matrix & category affinities)
3. Social Proof & Quality Signals (Bayesian-weighted ratings and review counts)
4. Hard Business Filters (category, budget ceiling, minimum rating, stock availability)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.database import (
    load_customers_df,
    load_interactions_df,
    load_products_df,
    load_transactions_df,
)

EVENT_WEIGHTS = {"view": 1.0, "click": 2.0, "cart": 3.5, "purchase": 5.0}


class HybridRecommender:
    """Hybrid content + collaborative retail product recommender with XAI justifications."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path
        self.products_df = load_products_df(db_path)
        self.customers_df = load_customers_df(db_path)
        self.interactions_df = load_interactions_df(db_path)
        self.transactions_df = load_transactions_df(db_path)

        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.tfidf_matrix = None
        self.item_sim_matrix = None
        self.user_item_matrix = pd.DataFrame()
        self._fit()

    def _fit(self) -> None:
        if self.products_df.empty:
            return
        corpus = (
            self.products_df["name"].fillna("")
            + " "
            + self.products_df["category"].fillna("")
            + " "
            + self.products_df["brand"].fillna("")
            + " "
            + self.products_df["tags"].fillna("")
            + " "
            + self.products_df["description"].fillna("")
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
        self.item_sim_matrix = cosine_similarity(self.tfidf_matrix)

        if not self.interactions_df.empty:
            inter = self.interactions_df.copy()
            inter["weight"] = inter["event_type"].map(EVENT_WEIGHTS).fillna(1.0)
            self.user_item_matrix = inter.pivot_table(
                index="customer_id",
                columns="product_id",
                values="weight",
                aggfunc="sum",
                fill_value=0.0,
            )

    def get_customer_profile(self, customer_id: str) -> dict[str, Any] | None:
        """Retrieve customer profile enriched with historical purchase categories."""
        if self.customers_df.empty:
            return None
        match = self.customers_df[self.customers_df["customer_id"] == customer_id]
        if match.empty:
            return None
        profile = match.iloc[0].to_dict()

        purchased_cats: list[str] = []
        if not self.transactions_df.empty:
            tx = self.transactions_df[self.transactions_df["customer_id"] == customer_id]
            if not tx.empty:
                purchased_cats = tx["category"].value_counts().head(3).index.tolist()
        profile["purchased_categories"] = ", ".join(purchased_cats) if purchased_cats else "None yet"
        profile["purchased_categories_list"] = purchased_cats
        return profile

    def _collaborative_scores(self, customer_id: str | None) -> pd.Series:
        """Compute user-based collaborative filtering affinity scores in [0, 1]."""
        base = pd.Series(0.35, index=self.products_df["product_id"].values, dtype=float)
        if not customer_id or self.user_item_matrix.empty or customer_id not in self.user_item_matrix.index:
            return base

        user_vec = self.user_item_matrix.loc[[customer_id]].values
        all_vecs = self.user_item_matrix.values
        sims = cosine_similarity(user_vec, all_vecs).ravel()
        sim_series = pd.Series(sims, index=self.user_item_matrix.index)
        sim_series = sim_series.drop(index=customer_id, errors="ignore")
        top_peers = sim_series[sim_series > 0.05].nlargest(15)

        if top_peers.empty:
            return base

        peer_weights = self.user_item_matrix.loc[top_peers.index]
        weighted_sum = peer_weights.mul(top_peers.values, axis=0).sum(axis=0)
        max_val = float(weighted_sum.max()) if float(weighted_sum.max()) > 0 else 1.0
        norm_scores = (weighted_sum / max_val).reindex(base.index).fillna(0.15)
        return norm_scores

    def recommend(
        self,
        customer_id: str | None = None,
        category: str | None = None,
        max_budget: float | None = None,
        min_rating: float = 0.0,
        search_query: str | None = None,
        preference_tags: list[str] | None = None,
        in_stock_only: bool = True,
        top_k: int = 6,
        w_content: float = 0.45,
        w_collab: float = 0.35,
        w_rating: float = 0.20,
    ) -> list[dict[str, Any]]:
        """Generate ranked hybrid recommendations with XAI score breakdown."""
        if self.products_df.empty:
            return []

        df = self.products_df.copy()
        profile = self.get_customer_profile(customer_id) if customer_id else None

        # Normalize fusion weights cleanly
        w_sum = max(w_content + w_collab + w_rating, 1e-6)
        wc, wk, wr = w_content / w_sum, w_collab / w_sum, w_rating / w_sum

        # 1. Content-Based Similarity Score
        query_parts: list[str] = []
        if search_query and search_query.strip():
            query_parts.append(search_query.strip())
        if preference_tags:
            query_parts.extend(preference_tags)
        if category:
            query_parts.append(category)
        if profile:
            query_parts.append(str(profile.get("preferred_category", "")))

        if query_parts and self.tfidf_matrix is not None:
            q_vec = self.vectorizer.transform([" ".join(query_parts)])
            content_raw = cosine_similarity(q_vec, self.tfidf_matrix).ravel()
            c_max = float(content_raw.max()) if float(content_raw.max()) > 0 else 1.0
            content_scores = pd.Series(content_raw / c_max, index=df.index)
        else:
            content_scores = pd.Series(0.50, index=df.index)

        # Boost content score if product matches customer's preferred category
        if profile:
            pref_cat = profile.get("preferred_category")
            content_scores = np.where(
                df["category"] == pref_cat,
                np.clip(content_scores + 0.25, 0.0, 1.0),
                content_scores,
            )
            content_scores = pd.Series(content_scores, index=df.index)

        # 2. Collaborative Filtering Score
        collab_by_pid = self._collaborative_scores(customer_id)
        collab_scores = df["product_id"].map(collab_by_pid).fillna(0.30)

        # 3. Rating & Social Proof Score (normalized 0-1)
        rating_norm = np.clip((df["rating"] - 3.0) / 2.0, 0.0, 1.0)
        pop_norm = np.clip(np.log1p(df["reviews_count"]) / np.log1p(df["reviews_count"].max()), 0.0, 1.0)
        quality_scores = 0.75 * rating_norm + 0.25 * pop_norm

        df["content_score"] = content_scores.values
        df["collab_score"] = collab_scores.values
        df["quality_score"] = quality_scores.values
        df["hybrid_score"] = (
            wc * df["content_score"] + wk * df["collab_score"] + wr * df["quality_score"]
        )

        # Hard Constraints Filtering
        if category:
            df = df[df["category"] == category]
        if max_budget is not None:
            df = df[df["current_price"] <= float(max_budget)]
        if min_rating > 0:
            df = df[df["rating"] >= float(min_rating)]
        if in_stock_only:
            df = df[df["stock"] > 0]

        if df.empty:
            return []

        # If search query was specified, require either semantic match or substring match when possible
        if search_query and search_query.strip():
            q_lower = search_query.strip().lower()
            text_blob = (df["name"] + " " + df["tags"] + " " + df["description"] + " " + df["brand"]).str.lower()
            direct_hit = text_blob.str.contains(q_lower, regex=False)
            if (df["content_score"] > 0.08).any() or direct_hit.any():
                df = df[(df["content_score"] > 0.08) | direct_hit]

        if df.empty:
            return []

        df = df.sort_values(by=["hybrid_score", "rating", "reviews_count"], ascending=False).head(top_k)

        results: list[dict[str, Any]] = []
        for rank_idx, (_, row) in enumerate(df.iterrows(), start=1):
            explanations = self._build_explanations(
                row=row,
                profile=profile,
                max_budget=max_budget,
                search_query=search_query,
            )
            results.append(
                {
                    "rank": rank_idx,
                    "product_id": row["product_id"],
                    "name": row["name"],
                    "category": row["category"],
                    "brand": row["brand"],
                    "price": float(row["current_price"]),
                    "base_price": float(row["base_price"]),
                    "rating": float(row["rating"]),
                    "reviews_count": int(row["reviews_count"]),
                    "stock": int(row["stock"]),
                    "is_essential": bool(row["is_essential"]),
                    "description": row["description"],
                    "match_score_pct": round(float(np.clip(row["hybrid_score"] * 100, 15, 99)), 1),
                    "content_pct": round(float(row["content_score"] * 100), 1),
                    "collab_pct": round(float(row["collab_score"] * 100), 1),
                    "quality_pct": round(float(row["quality_score"] * 100), 1),
                    "explanations": explanations,
                }
            )
        return results

    def find_similar_products(self, product_id: str, top_k: int = 4) -> list[dict[str, Any]]:
        """Find top-k content-similar items for a reference product using TF-IDF cosine similarity."""
        if self.products_df.empty or self.item_sim_matrix is None:
            return []
        matches = self.products_df.index[self.products_df["product_id"] == product_id].tolist()
        if not matches:
            return []
        ref_idx = matches[0]
        ref_row = self.products_df.iloc[ref_idx]
        sims = self.item_sim_matrix[ref_idx]

        ranked_indices = np.argsort(sims)[::-1]
        results: list[dict[str, Any]] = []
        for idx in ranked_indices:
            if idx == ref_idx:
                continue
            row = self.products_df.iloc[idx]
            sim_pct = round(float(sims[idx]) * 100, 1)
            results.append(
                {
                    "product_id": row["product_id"],
                    "name": row["name"],
                    "category": row["category"],
                    "brand": row["brand"],
                    "price": float(row["current_price"]),
                    "rating": float(row["rating"]),
                    "reviews_count": int(row["reviews_count"]),
                    "stock": int(row["stock"]),
                    "similarity_pct": sim_pct,
                    "reason": (
                        f"Shares {sim_pct:.1f}% feature/tag similarity with {ref_row['name']}"
                        + (f" within {row['category']}." if row["category"] == ref_row["category"] else ".")
                    ),
                }
            )
            if len(results) >= top_k:
                break
        return results

    @staticmethod
    def _build_explanations(
        row: pd.Series,
        profile: dict[str, Any] | None,
        max_budget: float | None,
        search_query: str | None,
    ) -> list[str]:
        reasons: list[str] = []
        if profile:
            if row["category"] == profile.get("preferred_category"):
                reasons.append(
                    f"Preference Alignment: Matches {profile['name']}'s preferred category ({row['category']})."
                )
            elif row["category"] in profile.get("purchased_categories_list", []):
                reasons.append(f"Repeat Affinity: Aligns with recent {row['category']} purchases.")
        if search_query and search_query.strip():
            reasons.append(
                f"Semantic Relevance: {row['content_score'] * 100:.0f}% TF-IDF match for '{search_query.strip()}'."
            )
        if row["collab_score"] >= 0.45:
            reasons.append(
                f"Collaborative Signal: {row['collab_score'] * 100:.0f}% peer-shopper behavioral affinity."
            )
        if max_budget is not None:
            headroom = max_budget - float(row["current_price"])
            reasons.append(
                f"Budget Fit: ₹{row['current_price']:,.0f} is within your ₹{max_budget:,.0f} ceiling (saves ₹{headroom:,.0f})."
            )
        reasons.append(
            f"Social Proof: Rated {row['rating']:.1f}★ across {int(row['reviews_count'])} verified reviews."
        )
        return reasons


def get_recommender(db_path: Path | str | None = None) -> HybridRecommender:
    """Factory helper returning a ready HybridRecommender instance."""
    return HybridRecommender(db_path=db_path)
