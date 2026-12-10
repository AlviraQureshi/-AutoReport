"""Command-line interface for AutoReport."""
from pathlib import Path
import typer
from apscheduler.schedulers.blocking import BlockingScheduler
from autoreport.pipeline import generate_report
from autoreport.config import load_template
from autoreport.loader import load_data

app = typer.Typer(help="AutoReport - Automated Report and Analytics Generator")


@app.command()
def generate(source: str = typer.Option(..., "--source", "-s"),
             template: str = typer.Option(..., "--template", "-t"),
             output: str = typer.Option("reports", "--output", "-o")):
    """Generate HTML and PDF analytics reports."""
    try:
        result = generate_report(source, template, output)
        typer.echo("AutoReport completed successfully!")
        for key, value in result.items():
            typer.echo(f"{key}: {value}")
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)


@app.command()
def validate(source: str = typer.Option(..., "--source", "-s")):
    """Check whether a supported dataset can be loaded."""
    try:
        frame = load_data(source)
        typer.echo(f"Dataset is valid: {len(frame)} rows, {len(frame.columns)} columns")
    except Exception as exc:
        typer.echo(f"Validation failed: {exc}", err=True)
        raise typer.Exit(code=1)


@app.command("list-templates")
def list_templates():
    """List YAML templates in the templates directory."""
    directory = Path("templates")
    files = sorted(directory.glob("*.yaml")) if directory.exists() else []
    if not files:
        typer.echo("No templates found.")
        return
    for path in files:
        try:
            config = load_template(str(path))
            typer.echo(f"- {config['name']} ({path})")
        except Exception as exc:
            typer.echo(f"- {path}: invalid ({exc})")


@app.command()
def schedule(source: str = typer.Option(..., "--source"),
             template: str = typer.Option(..., "--template"),
             output: str = typer.Option("reports", "--output"),
             hour: int = typer.Option(9, min=0, max=23),
             minute: int = typer.Option(0, min=0, max=59)):
    """Run report generation every day at the specified local time."""
    def job():
        try:
            generate_report(source, template, output)
            typer.echo("Scheduled report generated.")
        except Exception as exc:
            typer.echo(f"Scheduled report failed: {exc}", err=True)
    scheduler = BlockingScheduler()
    scheduler.add_job(job, "cron", hour=hour, minute=minute)
    typer.echo(f"Scheduler active. Daily run at {hour:02d}:{minute:02d}. Press Ctrl+C to stop.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        typer.echo("Scheduler stopped.")


if __name__ == "__main__":
    app()
