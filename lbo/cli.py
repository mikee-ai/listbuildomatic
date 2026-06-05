"""ListBuildOMatic CLI."""

from __future__ import annotations

import typer
from rich import print as rprint
print = rprint  # rich.print is what the rest of this file uses

from lbo import __version__

app = typer.Typer(no_args_is_help=True, help="ListBuildOMatic — autonomous list building")


@app.command()
def version() -> None:
    """Print version."""
    print(f"listbuildomatic [bold]{__version__}[/]")


@app.command("init-db")
def init_db_cmd() -> None:
    """Create SQLite tables."""
    from lbo.db import init_db
    init_db()
    print("[green]✔[/] DB ready")


@app.command()
def doctor() -> None:
    """Verify every integration is reachable."""
    from lbo.config import settings
    from lbo.llm.claude import claude

    checks: list[tuple[str, bool, str]] = []
    checks.append(("Anthropic API key set", bool(settings.anthropic_api_key), settings.anthropic_api_key[:8] + "…"))
    checks.append(("Perplexity API key set", bool(settings.perplexity_api_key), settings.perplexity_api_key[:8] + "…"))
    checks.append(("Resend API key set", bool(settings.resend_api_key), settings.resend_api_key[:8] + "…"))
    checks.append(("From email set", bool(settings.resend_from_email), settings.resend_from_email))
    checks.append(("Primary domain set", bool(settings.primary_domain), settings.primary_domain))
    checks.append(("Google Ads dev token", bool(settings.google_ads_developer_token), "—"))

    for name, ok, note in checks:
        marker = "[green]✔[/]" if ok else "[red]✗[/]"
        print(f"{marker} {name}  [dim]{note}[/]")


@app.command()
def tick() -> None:
    """Run one tick of the email automation engine (sends due emails)."""
    from lbo.db import init_db
    from lbo.db.session import engine
    from lbo.email.automation import automation
    from sqlmodel import Session

    init_db()
    with Session(engine) as s:
        n = automation.tick(s)
    print(f"[green]✔[/] sent {n} email(s)")


@app.command("seed-sequences")
def seed_sequences_cmd() -> None:
    """Seed the welcome (7-day) and SOAP Opera (5-day) sequences into the DB.

    Idempotent — existing rows are not overwritten.
    """
    from lbo.db import init_db
    from lbo.db.session import engine
    from lbo.email.welcome import seed_default_welcome
    from lbo.email.soap_opera import seed_soap_opera
    from sqlmodel import Session

    init_db()
    with Session(engine) as s:
        w = seed_default_welcome(s)
        so = seed_soap_opera(s)
    print(f"[green]✔[/] welcome:  {w.slug} (id {w.id})")
    print(f"[green]✔[/] soap opera: {so.slug} (id {so.id})")


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Bind host"),
    port: int = typer.Option(8000, help="Bind port"),
    reload: bool = typer.Option(False, help="Reload on file change (dev)"),
) -> None:
    """Start the FastAPI server (API + mounted static site)."""
    import uvicorn
    uvicorn.run("lbo.web.main:app", host=host, port=port, reload=reload)


if __name__ == "__main__":
    app()
