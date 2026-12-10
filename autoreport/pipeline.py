"""Orchestrates ingestion, analysis, charts, and report exports."""
from pathlib import Path
from autoreport.loader import load_data
from autoreport.analyzer import analyze_data
from autoreport.charts import create_static_chart, create_interactive_chart
from autoreport.report import generate_html_report, generate_pdf_report
from autoreport.config import load_template


def generate_report(source: str, template_path: str, output_dir: str = "reports",
                    source_type: str = None, table_name: str = None) -> dict:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    config = load_template(template_path)
    df = load_data(source, source_type=source_type, table_name=table_name)
    if df.empty:
        raise ValueError("The supplied dataset is empty.")
    analysis = analyze_data(df)
    chart_files = []
    for index, chart in enumerate(config.get("charts", []), start=1):
        chart_type = chart.get("type", "bar")
        x_col, y_col = chart.get("x"), chart.get("y")
        if chart_type == "histogram":
            y_col = y_col or x_col
            x_col = x_col or y_col
        if not x_col or not y_col:
            continue
        png = output / f"chart_{index}.png"
        chart_files.append(create_static_chart(df, chart_type, str(png), x_col, y_col))
        if chart_type in {"bar", "line", "scatter"}:
            interactive = output / f"chart_{index}.html"
            chart_files.append(create_interactive_chart(df, chart_type, str(interactive), x_col, y_col))
    title = config.get("name", "AutoReport Analytics Report")
    html_path, pdf_path = output / "report.html", output / "report.pdf"
    generate_html_report(title, analysis, str(html_path), chart_files)
    generate_pdf_report(title, analysis, str(pdf_path), chart_files)
    return {"status": "success", "rows_analyzed": len(df),
            "columns_analyzed": len(df.columns), "html_report": str(html_path),
            "pdf_report": str(pdf_path), "charts": chart_files}
