"""YAML template loading and validation."""
from pathlib import Path
import yaml


def validate_template(config: dict) -> bool:
    if not isinstance(config, dict):
        raise ValueError("Template must be a YAML mapping.")
    if not isinstance(config.get("name"), str) or not config["name"].strip():
        raise ValueError("Template must contain a non-empty name.")
    charts = config.get("charts", [])
    if not isinstance(charts, list):
        raise ValueError("'charts' must be a list.")
    for chart in charts:
        if not isinstance(chart, dict):
            raise ValueError("Each chart configuration must be a mapping.")
        if chart.get("type", "bar") not in {"bar", "line", "scatter", "histogram"}:
            raise ValueError(f"Unsupported chart type: {chart.get('type')}")
    return True


def load_template(template_path: str) -> dict:
    path = Path(template_path)
    if not path.is_file():
        raise FileNotFoundError(f"Template not found: {template_path}")
    with path.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    validate_template(config)
    return config
