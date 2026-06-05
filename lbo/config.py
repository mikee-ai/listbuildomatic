"""Configuration: env vars + brand/niche YAML."""
from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    # LLM
    anthropic_api_key: str = ""
    perplexity_api_key: str = ""

    # Email
    resend_api_key: str = ""
    resend_audience_id: str = ""
    resend_from_email: str = ""
    resend_reply_to: str = ""
    resend_webhook_secret: str = ""

    # Domain
    primary_domain: str = ""
    blog_base_url: str = ""

    # Google Ads
    google_ads_developer_token: str = ""
    google_ads_client_id: str = ""
    google_ads_client_secret: str = ""
    google_ads_refresh_token: str = ""
    google_ads_login_customer_id: str = ""
    google_ads_customer_id: str = ""

    # X
    x_bearer_token: str = ""
    x_api_key: str = ""
    x_api_secret: str = ""
    x_access_token: str = ""
    x_access_token_secret: str = ""

    # SparkLoop / Paved / Jeeng — browser-use creds
    sparkloop_email: str = ""
    sparkloop_password: str = ""
    paved_email: str = ""
    paved_password: str = ""
    jeeng_email: str = ""
    jeeng_password: str = ""

    # DB
    database_url: str = f"sqlite:///{DATA}/lbo.db"

    # Operator
    operator_email: str = ""
    default_send_tz: str = "America/New_York"
    default_send_hour: int = 19  # 7pm; the evening cohort opens / converts more than morning

    # Brand config
    brand_config: Path = ROOT / "config" / "brand.yaml"

    # Download gating
    download_token_secret: str = ""  # auto-generated if blank
    agent_zip_path: Path = DATA / "agent.zip"
    download_token_max_age_days: int = 30

    # Logging
    log_level: str = "INFO"
    log_dir: Path = DATA / "logs"


class Brand(BaseModel):
    """Niche-specific config the agents read."""
    name: str = "MediaPilot"
    tagline: str = "AI-driven list building for media buyers"
    primary_url: str = "https://yourdomain.example"
    blog_url: str = "https://yourdomain.example/blog"

    # Voice
    voice: str = Field(
        default=(
            "Direct, energetic, contrarian; concrete numbers and lived anecdotes "
            "over hype. Light, occasionally self-deprecating. Calls the reader "
            "'friend' or by first name. Plain trade vocabulary."
        )
    )
    audience: str = Field(
        default=(
            "Freelance media buyers, agency owners, and DTC marketers who run paid ads "
            "and want to grow their own email list."
        )
    )

    # Offers — the things we will pitch in the welcome sequence + cycles
    offers: list[dict] = Field(
        default_factory=lambda: [
            {
                "id": "academy",
                "name": "Pilot Academy",
                "url": "https://yourdomain.example/academy",
                "blurb": "For freelance ad-buyers who want more profitable ads.",
                "interest_tag": "INTEREST - More Profitable Ads",
            },
            {
                "id": "agency",
                "name": "Pilot Agency",
                "url": "https://yourdomain.example/agency",
                "blurb": "For agency owners who want more clients.",
                "interest_tag": "INTEREST - Client Getting",
            },
        ]
    )

    # Common enemies for the day-3 welcome email
    common_enemies: list[str] = Field(
        default_factory=lambda: [
            "Algorithm-driven ad platforms that punish small accounts",
            "The SEO grind (waiting years for traffic)",
            "Real-time, hand-cranked broadcast funnels that abandon subscribers",
        ]
    )

    # Lead-magnet seeds
    book_list_topic: str = "advertising"  # used by lead-magnet agent
    competitor_swipe: list[str] = Field(
        default_factory=lambda: ["yourdomain.example", "example.com"]
    )


def load_brand(path: Path | None = None) -> Brand:
    """Load brand.yaml. Falls back to defaults (generic placeholder) if file missing."""
    path = path or settings.brand_config
    if not path.exists():
        return Brand()
    raw = yaml.safe_load(path.read_text())
    return Brand(**raw)


# Module-level singleton
settings = Settings()
brand = load_brand()


# Model picker — matches the claude-api skill guidance
ClaudeRole = Literal["plan", "act", "extract"]
CLAUDE_MODELS: dict[ClaudeRole, str] = {
    "plan": "claude-opus-4-7",       # orchestrator / multi-step planning
    "act": "claude-sonnet-4-6",      # routine execution + tool use
    "extract": "claude-haiku-4-5-20251001",  # cheap classification, extraction
}
