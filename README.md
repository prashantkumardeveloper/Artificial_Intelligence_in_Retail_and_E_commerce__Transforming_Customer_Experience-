# Artificial Intelligence in Retail and E-commerce: Transforming Customer Experience

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5%2B-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-2.0%2B-189AB4)](https://xgboost.readthedocs.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Analytics-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/)
[![SQLite](https://img.shields.io/badge/Database-SQLite3-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15.5-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![Vercel](https://img.shields.io/badge/Deployed%20on-Vercel-000000?logo=vercel&logoColor=white)](https://retailmind-ai-nine.vercel.app)

[![Live Demo](https://img.shields.io/badge/🚀%20Live%20Demo-Visit%20RetailMind%20AI-2563EB?style=for-the-badge&logo=vercel&logoColor=white)](https://retailmind-ai-nine.vercel.app)

> **RetailMind AI** — A full-stack, modular AI-powered Retail & E-Commerce Intelligence Platform featuring a **live Vercel production web app** (`web/`, Next.js + TypeScript + Tailwind CSS + API Routes) alongside the complete **Python & Streamlit** academic/local analytics suite (`app.py`, `src/`, `tests/`).

---

## 🚀 Live Demo

### RetailMind AI — Production Application
**[Visit RetailMind AI → https://retailmind-ai-nine.vercel.app](https://retailmind-ai-nine.vercel.app)**

The application is publicly accessible through its production deployment on Vercel:
- **Production URL**: [https://retailmind-ai-nine.vercel.app](https://retailmind-ai-nine.vercel.app)
- **Deployment Platform**: Vercel (`retailmind-ai` project, `web/` root directory)
- **Production Stack**: Next.js 15.5 (App Router), React 19, TypeScript, Tailwind CSS, and serverless REST API routes (`/api/overview`, `/api/recommend`, `/api/support`, `/api/tickets`, `/api/pricing`, `/api/predict`, `/api/analytics`, `/api/research`, `/api/explorer`) powered by deterministic retail datasets and exported scikit-learn/XGBoost model artifacts.
- **Quick Usage**: Open the live link above and use the left sidebar (or mobile menu drawer) to explore all 8 modules—including personalized TF-IDF + collaborative recommendations with XAI, `ORD-1002` order tracking, ethical dynamic pricing simulation, live purchase intent inference, interactive analytics exports, and research benchmarks.

---

## 📋 Table of Contents
- [Live Demo](#-live-demo)
- [Project Overview](#-project-overview)
- [Problem Statement & Objectives](#-problem-statement--objectives)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [AI & ML Methodology](#-ai--ml-methodology)
- [Dataset Description](#-dataset-description)
- [Application Screenshots](#-application-screenshots)
- [Folder Structure](#-folder-structure)
- [Local Setup & Execution](#-local-setup--execution)
- [Testing & Verification](#-testing--verification)
- [Deployment Readiness & Hosting Guide](#-deployment-readiness--hosting-guide)
- [Limitations & Future Enhancements](#-limitations--future-enhancements)
- [Research References](#-research-references)
- [Developer & Support](#-developer--support)

---

## 📖 Project Overview

Modern e-commerce platforms frequently suffer from fragmented AI tooling—recommendation engines, support assistants, pricing rules, and conversion analytics often operate in disconnected silos without shared state or ethical guardrails.

**RetailMind AI** unifies these capabilities into a single, cohesive SaaS analytics and simulation platform backed by an embedded SQLite relational database (`data/retail_ecommerce.db`), modular Python AI/ML services (`src/`), and an 8-view interactive Streamlit workspace (`app.py`).

---

## 🎯 Problem Statement & Objectives

### Problem Statement
Retailers face high cart abandonment, generic non-explainable product suggestions, slow order-support resolution, and pricing volatility that risks eroding consumer trust when optimization lacks fairness bounds.

### Core Objectives
1. **Unified Retail Intelligence**: Connect catalog inventory, customer profiles, orders, behavioral interactions, and pricing logs through a single relational data layer.
2. **Explainable Personalization**: Combine content-based TF-IDF similarity with collaborative behavioral signals and human-readable Explainable AI (XAI) justifications.
3. **Grounded Conversational Support**: Provide local NLU customer assistance backed by live SQLite order tracking, product search, and persistent support ticket escalation—without relying on paid external LLM APIs or fabricating capabilities.
4. **Ethical Dynamic Pricing**: Optimize prices using demand, scarcity, sales velocity, ratings, and competitor benchmarks while enforcing hard surge ceilings (`+25%`), markdown floors (`-20%`), supplier cost protection, essential-goods exemptions, and zero demographic discrimination.
5. **Honest ML Benchmarking**: Train and evaluate Logistic Regression, Random Forest, XGBoost, and a Soft-Voting Hybrid Ensemble with reproducible train/test splits, clearly separating published paper results from independent experimental metrics.

---

## ✨ Key Features

| Module | Capabilities |
|---|---|
| **🏠 Home Dashboard** | Executive KPI strip (40 SKUs, 250 customers, 150 orders, gross revenue, low-stock alerts), monthly revenue trend, category share, recent transactions, AI-generated operational insights, quick module navigation, and developer support card |
| **🎯 AI Product Recommender** | Personalized shopper mode + guest mode, TF-IDF keyword/semantic search, category/budget/rating/stock filters, adjustable fusion weights, Explainable AI (XAI) breakdowns, and Product-to-Product similarity tab |
| **💬 AI Customer Support** | Local NLU intent engine (`ORD-XXXX` tracking, `CUST-XXXX` history, live catalog search, 30-day returns, shipping, UPI/EMI payments, cancellations), persistent chat logging, and SQLite-backed Support Ticket creation & queue |
| **📈 Dynamic Pricing Engine** | Multi-signal price calculator (demand, stock scarcity, competitor gap, rating & 30-day velocity), surge/floor ethical guardrails, essential-goods surge block, demand elasticity curve, portfolio batch audit, and SQLite pricing audit logs |
| **🤖 Purchase Intent Prediction** | Real-time conversion probability simulator across all 4 models + stratified 80/20 evaluation dashboard (Accuracy, Precision, Recall, F1, ROC-AUC, ROC curves, confusion matrices, classification reports, feature importances) |
| **📊 Retail Analytics** | Interactive date-range, category, and loyalty-tier filters; monthly revenue trends; category performance; top 10 products; payment mix; RFM-style customer value segmentation; inventory health classification; CSV/JSON report downloads |
| **📑 Research & Model Audit** | Side-by-side comparison separating **Published Paper Benchmarks (Table I)** from **Independent Synthetic Experimental Results**, plus a systematic paper-vs-implementation audit |
| **🗄️ Data & Inventory Explorer** | Interactive SQLite inspector across Products, Customers, Orders, Transactions, Pricing Audit Logs, and Support Tickets |

---

## 🛠️ Technology Stack

- **Frontend & Dashboard**: Python `3.12`, `Streamlit >= 1.38.0`, `Plotly >= 5.22.0`
- **Data & Persistence**: `SQLite3` (embedded relational DBMS), `Pandas >= 2.2.0`, `NumPy >= 1.26.0`
- **Machine Learning & NLP**: `scikit-learn >= 1.5.0` (TF-IDF Vectorizer, Cosine Similarity, StandardScaler, Logistic Regression, Random Forest, Soft VotingClassifier), `XGBoost >= 2.0.0`, `joblib >= 1.4.0`
- **Testing & QA**: `pytest >= 8.0.0`, `unittest`, `streamlit.testing.v1.AppTest`

---

## 🏛️ System Architecture

The application implements the **Four-Layer Architecture** described in Section III of Prajapati et al. (2024):

```mermaid
flowchart TB
    L1["Layer 1: Data Acquisition & Simulation<br/>(Catalog SKUs, User Sessions, Clicks/Carts, Order Events)"]
    L2["Layer 2: Relational Storage Layer (SQLite DBMS)<br/>(products, customers, orders, transactions, interactions, pricing_logs, chat_logs, support_tickets)"]
    L3A["Hybrid Recommender<br/>(TF-IDF + Collab + XAI)"]
    L3B["Local NLU Support<br/>(Intents + Order Lookup + Tickets)"]
    L3C["Dynamic Pricing Engine<br/>(Elasticity + Ethical Guardrails)"]
    L3D["Purchase Intent ML<br/>(LR, RF, XGBoost, Hybrid Voting)"]
    L4["Layer 4: Streamlit SaaS Dashboard<br/>(8 Interactive Views, Plotly Charts, CSV/JSON Exports)"]

    L1 --> L2
    L2 --> L3A
    L2 --> L3B
    L2 --> L3C
    L2 --> L3D
    L3A --> L4
    L3B --> L4
    L3C --> L4
    L3D --> L4
```

---

## 🔬 AI & ML Methodology

### Purchase Intent Classification Pipeline (`src/train_models.py`)
- **Dataset**: `data/synthetic_model_data.csv` (`3,200` customer session records, `11` behavioral/transactional features, `55.34%` positive conversion rate).
- **Validation Protocol**: Stratified `80%` Train (`2,560`) / `20%` Test (`640`) split with fixed `random_state=42`.
- **Models Evaluated**:
  1. **Logistic Regression**: `StandardScaler` + L2-regularized `LogisticRegression`
  2. **Random Forest**: `RandomForestClassifier(n_estimators=180, max_depth=10, min_samples_leaf=4)`
  3. **XGBoost**: `XGBClassifier(n_estimators=160, max_depth=4, learning_rate=0.06, subsample=0.85)`
  4. **Proposed Hybrid AI Model**: `VotingClassifier(voting="soft", weights=[1.2, 1.0, 1.2])` combining LR + RF + XGBoost.

### Research Integrity: Paper Benchmarks vs. Experimental Results
The published paper (Prajapati et al., 2024, Table I) evaluated models on a proprietary, undisclosed dataset. To preserve strict academic integrity, **this repository never hardcodes or fabricates scores to match the paper**:

| Model | Paper Accuracy (Table I) | Experimental Accuracy (Synthetic) | Experimental Precision | Experimental Recall | Experimental F1 | Experimental ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|
| **Logistic Regression** | 89.4% | 81.41% | 83.67% | 82.49% | 83.07% | 87.86% |
| **Random Forest** | 93.1% | 80.16% | 81.27% | 83.33% | 82.29% | 87.91% |
| **XGBoost** | 95.0% | 80.62% | 81.94% | 83.33% | 82.63% | 88.34% |
| **Proposed Hybrid AI Model** | **96.7%** | 81.09% | 82.63% | 83.33% | 82.98% | **88.62%** |

---

## 🗄️ Dataset Description

All included data is **clearly labelled synthetic demonstration data** generated deterministically by `src/generate_demo_data.py` (`seed=42`):
- **`products`** (`40` rows): 6 retail categories (*Electronics, Fashion, Home & Kitchen, Health & Wellness, Beauty & Personal Care, Sports & Fitness*), base/cost/competitor prices, stock counts, ratings, review counts, and `is_essential` flags.
- **`customers`** (`250` rows): Customer profiles across Bronze, Silver, Gold, and Platinum tiers with preferred categories, budgets, and lifetime spend.
- **`orders`** (`150` rows): Trackable orders (`ORD-1001`–`ORD-1150`) with carrier, tracking numbers, and delivery statuses.
- **`transactions`** (`800` rows): 12-month historical transaction log across payment methods and device channels.
- **`interactions`** (`1,500` rows): View, click, cart, and purchase signals powering collaborative filtering.
- **`synthetic_model_data`** (`3,200` rows): Session behavior dataset for ML purchase intent prediction.

---

## 📸 Application Screenshots

All screenshots below were captured directly from the live running Streamlit application (`http://localhost:8501`):

### Home Dashboard & Executive KPIs
![Home Dashboard](docs/screenshots/home_dashboard.png)

### AI Product Recommendation Engine (Explainable AI)
![AI Product Recommender](docs/screenshots/product_recommender.png)

### Conversational AI Customer Support & Order Tracking
![AI Customer Support Chatbot](docs/screenshots/ai_chatbot.png)

### Adaptive Dynamic Pricing & Ethical Guardrails
![Dynamic Pricing Engine](docs/screenshots/dynamic_pricing.png)

### Interactive Retail Analytics
![Retail Analytics](docs/screenshots/retail_analytics.png)

### Machine Learning Model Evaluation
![ML Model Evaluation](docs/screenshots/ml_evaluation.png)

---

## 📁 Folder Structure

```text
.
├── .env.example                    # Environment configuration template (no secrets)
├── .gitignore                      # Excludes .venv, caches, .env, runtime logs
├── .streamlit/
│   └── config.toml                 # SaaS theme & headless server configuration
├── app.py                          # Main Streamlit application (8 interactive pages)
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── src/
│   ├── __init__.py
│   ├── config.py                   # Centralized settings, env loader & developer metadata
│   ├── database.py                 # SQLite DBMS schema, queries, logs & support tickets
│   ├── generate_demo_data.py       # Deterministic synthetic dataset generator & DB seeder
│   ├── recommender.py              # Hybrid TF-IDF + collaborative recommender with XAI
│   ├── chatbot.py                  # Local NLU support assistant & order lookup
│   ├── dynamic_pricing.py          # Multi-signal pricing engine with ethical safeguards
│   ├── train_models.py             # ML training pipeline (LR, RF, XGBoost, Hybrid)
│   ├── evaluation.py               # Paper vs experimental comparisons & Plotly charts
│   ├── analytics.py                # KPIs, RFM segmentation, inventory health & insights
│   └── ui_components.py            # Shared SaaS UI cards, styles & persistent footer
├── tests/
│   ├── __init__.py
│   └── test_all.py                 # Automated unit & integration tests
├── data/                           # Seeded SQLite database & CSV datasets
├── models/                         # Serialized trained joblib models
├── reports/                        # Evaluation JSON metrics, ROC & confusion matrices
└── docs/
    └── screenshots/                # Live screenshots captured from the running app
```

---

## ⚙️ Local Setup & Execution

### 1. Clone the Repository
```bash
git clone https://github.com/prashantkumardeveloper/Artificial_Intelligence_in_Retail_and_E_commerce__Transforming_Customer_Experience-.git
cd Artificial_Intelligence_in_Retail_and_E_commerce__Transforming_Customer_Experience-
```

### 2. Create & Activate Virtual Environment
**Windows (PowerShell):**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables (Optional)
```bash
cp .env.example .env
```
All defaults work out-of-the-box for local execution with zero API keys required.

### 4. Seed Database & Train ML Models
*(Also runs automatically on first launch if `AUTO_SEED_DEMO_DATA=true` and `AUTO_TRAIN_MODELS=true`)*
```bash
python -m src.generate_demo_data
python -m src.train_models
```

### 5. Launch the Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Testing & Verification

Run the automated test suite (`7` end-to-end unit and integration tests covering config/branding, SQLite queries/tickets, recommender XAI, chatbot intents, pricing fairness guardrails, ML training/inference, and analytics):
```bash
pytest -v
```

Verify Python bytecode compilation across all source and test files:
```bash
python -m compileall app.py src tests
```

---

## 🚀 Deployment Readiness & Hosting Guide

> **Note:** Deployment is intentionally deferred for future release. Do not deploy directly to Vercel's standard serverless runtime—Vercel is built for Node.js/Edge and static frontends, whereas **this project is a stateful Python + Streamlit + SQLite + XGBoost application**.

### Recommended Hosting Platforms for Streamlit
1. **Streamlit Community Cloud (Fastest Free Option)**
   - Connect this GitHub repository, set main file path to `app.py`, and select Python `3.12`.
2. **Render / Railway / Fly.io (Web Service)**
   - Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
3. **Containerized Deployment (Google Cloud Run / AWS ECS / Azure Container Apps)**
   - Package with Python `3.12-slim`, install `requirements.txt`, expose port `8501`, and mount persistent storage (or point `DATABASE_PATH` to a managed volume/PostgreSQL migration for multi-instance production).

### Environment Variables (`.env.example`)
| Variable | Default | Purpose |
|---|---|---|
| `APP_ENV` | `development` | Runtime environment identifier |
| `DATABASE_PATH` | `data/retail_ecommerce.db` | SQLite database file location |
| `MODELS_DIR` | `models` | Serialized `.joblib` models directory |
| `REPORTS_DIR` | `reports` | Evaluation JSON reports directory |
| `AUTO_SEED_DEMO_DATA` | `true` | Auto-seed database if tables are empty |
| `AUTO_TRAIN_MODELS` | `true` | Auto-train ML pipeline if reports are missing |
| `ML_RANDOM_SEED` | `42` | Reproducible train/test split seed |
| `DEVELOPER_NAME` / `EMAIL` / `PHONE` | Prashant Kumar | Centralized support & footer branding |

---

## ⚠️ Limitations & Future Enhancements

- **Synthetic Data Scope**: Current metrics and catalog transactions use generated demonstration data; production deployments should connect to live e-commerce POS/clickstream pipelines and migrate SQLite to PostgreSQL.
- **Dynamic Pricing Algorithm**: Currently uses transparent multi-factor elasticity equations with hard ethical caps rather than online Multi-Agent Deep Q-Networks (DQN).
- **Local NLU Chatbot**: Deterministic intent + SQLite retrieval ensures zero hallucination and zero API cost; optional `OPENAI_API_KEY` / `GEMINI_API_KEY` slots in `.env.example` allow future RAG/LLM upgrades.
- **Future Enhancements**: Real-time Kafka/webhook event ingestion, visual similarity search via CLIP embeddings, and A/B experimentation telemetry.

---


---

## 👨‍💻 Developer & Support

- **Developer**: **Prashant Kumar**
- **Email**: [developer.prashant.kumar@gmail.com](mailto:developer.prashant.kumar@gmail.com)
- **Mobile**: [+91 8102985206](tel:+918102985206)
- **GitHub Repository**: [Artificial_Intelligence_in_Retail_and_E_commerce__Transforming_Customer_Experience-](https://github.com/prashantkumardeveloper/Artificial_Intelligence_in_Retail_and_E_commerce__Transforming_Customer_Experience-)
