"""Centralized application configuration, paths, and developer branding metadata."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(env_path: Path) -> None:
    """Load key=value pairs from a local .env file without overriding existing env vars."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


_load_dotenv(ROOT_DIR / ".env")


def _resolve_path(env_var: str, default_relative: str) -> Path:
    raw = os.getenv(env_var, default_relative).strip()
    candidate = Path(raw)
    return candidate if candidate.is_absolute() else ROOT_DIR / candidate


def _env_bool(env_var: str, default: bool) -> bool:
    raw = os.getenv(env_var)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AppConfig:
    """Application runtime paths and operational settings."""

    app_name: str
    app_tagline: str
    version: str
    app_env: str
    data_dir: Path
    database_path: Path
    models_dir: Path
    reports_dir: Path
    auto_seed_demo_data: bool
    auto_train_models: bool
    ml_random_seed: int
    log_level: str


@dataclass(frozen=True)
class DeveloperInfo:
    """Centralized developer attribution, support links, and academic metadata."""

    name: str
    email: str
    phone: str
    github_repo: str
    role: str
    affiliation: str
    paper_title: str
    paper_citation: str

    @property
    def email_href(self) -> str:
        return f"mailto:{self.email}"

    @property
    def phone_href(self) -> str:
        sanitized = "".join(ch for ch in self.phone if ch.isdigit() or ch == "+")
        return f"tel:{sanitized}"


APP_CONFIG = AppConfig(
    app_name="RetailMind AI",
    app_tagline="AI-Powered Retail & E-Commerce Intelligence Platform",
    version="2.0.0",
    app_env=os.getenv("APP_ENV", "development"),
    data_dir=ROOT_DIR / "data",
    database_path=_resolve_path("DATABASE_PATH", "data/retail_ecommerce.db"),
    models_dir=_resolve_path("MODELS_DIR", "models"),
    reports_dir=_resolve_path("REPORTS_DIR", "reports"),
    auto_seed_demo_data=_env_bool("AUTO_SEED_DEMO_DATA", True),
    auto_train_models=_env_bool("AUTO_TRAIN_MODELS", True),
    ml_random_seed=int(os.getenv("ML_RANDOM_SEED", "42")),
    log_level=os.getenv("LOG_LEVEL", "INFO"),
)

DEVELOPER_INFO = DeveloperInfo(
    name=os.getenv("DEVELOPER_NAME", "Prashant Kumar"),
    email=os.getenv("DEVELOPER_EMAIL", "developer.prashant.kumar@gmail.com"),
    phone=os.getenv("DEVELOPER_PHONE", "+91 8102985206"),
    github_repo=os.getenv(
        "GITHUB_REPO_URL",
        "https://github.com/prashantkumardeveloper/Artificial_Intelligence_in_Retail_and_E_commerce__Transforming_Customer_Experience-",
    ),
    role="Full-Stack AI/ML Engineer & Software Architect",
    affiliation="Chandigarh University, Mohali, India",
    paper_title="Artificial Intelligence in Retail and E-commerce: Transforming Customer Experience",
    paper_citation=(
        "R N Prajapati, Prashant Kumar, Aditya Prasad, Mayank Rai, Sunny Kumar, "
        "and Gaurav Kumar (2024)"
    ),
)
