"""HTML and PDF report generation with embedded static charts."""
import base64
from pathlib import Path
from jinja2 import Environment, BaseLoader, select_autoescape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image


def generate_html_report(title: str, analysis: dict, output_path: str,
                         chart_files: list = None) -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    charts = []
    for item in chart_files or []:
        path = Path(item)
        if path.suffix.lower() == ".png" and path.is_file():
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            charts.append(f'<figure><img alt="Analytics chart" src="data:image/png;base64,{encoded}"></figure>')
    template = """
    <!doctype html><html><head><meta charset="utf-8"><title>{{ title }}</title>
    <style>
    body{font-family:Arial,sans-serif;background:#f3f5f8;color:#263238;margin:32px}
    main{max-width:1000px;margin:auto;background:white;padding:32px;border-radius:12px}
    h1{color:#174a72}h2{color:#236b91;margin-top:30px}
    table{border-collapse:collapse;width:100%;margin:12px 0 24px}
    th,td{border:1px solid #d8dee5;padding:9px;text-align:left}
    th{background:#174a72;color:white}figure{margin:24px 0;text-align:center}
    img{max-width:100%;height:auto}pre{background:#f2f4f7;padding:14px;overflow:auto}
    </style></head><body><main><h1>{{ title }}</h1>
    <h2>Dataset Overview</h2><p><b>Rows:</b> {{ analysis.rows }} |
    <b>Columns:</b> {{ analysis.columns }} |
    <b>Duplicate rows:</b> {{ analysis.duplicate_rows }}</p>
    <h2>Basic Statistics</h2>
    {% for column, stats in analysis.basic_statistics.items() %}
    <h3>{{ column }}</h3><table><tr><th>Metric</th><th>Value</th></tr>
    {% for metric, value in stats.items() %}<tr><td>{{ metric }}</td><td>{{ value }}</td></tr>{% endfor %}
    </table>{% endfor %}
    <h2>Missing Values</h2><pre>{{ analysis.missing_values | tojson(indent=2) }}</pre>
    <h2>Correlation</h2><pre>{{ analysis.correlation | tojson(indent=2) }}</pre>
    <h2>Data Visualizations</h2>{{ charts | safe }}</main></body></html>
    """
    env = Environment(loader=BaseLoader(), autoescape=select_autoescape(["html", "xml"]))
    html = env.from_string(template).render(title=title, analysis=analysis,
                                            charts="".join(charts))
    output.write_text(html, encoding="utf-8")
    return str(output)


def generate_pdf_report(title: str, analysis: dict, output_path: str,
                        chart_files: list = None) -> str:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output), pagesize=A4,
                            rightMargin=40, leftMargin=40,
                            topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    story = [Paragraph(title, styles["Title"]), Spacer(1, 18),
             Paragraph("Dataset Overview", styles["Heading2"])]
    overview = [["Metric", "Value"], ["Total Rows", str(analysis["rows"])],
                ["Total Columns", str(analysis["columns"])],
                ["Duplicate Rows", str(analysis["duplicate_rows"])]]
    table = Table(overview, colWidths=[240, 240])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    story += [table, Spacer(1, 18), Paragraph("Basic Statistics", styles["Heading2"])]
    for column, stats in analysis["basic_statistics"].items():
        story.append(Paragraph(str(column), styles["Heading3"]))
        rows = [["Metric", "Value"]] + [[str(k), str(v)] for k, v in stats.items()]
        stat_table = Table(rows, colWidths=[240, 240])
        stat_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story += [stat_table, Spacer(1, 10)]
    story.append(Paragraph("Missing Values", styles["Heading2"]))
    missing = [["Column", "Missing Values"]] + [[str(k), str(v)] for k, v in analysis["missing_values"].items()]
    missing_table = Table(missing, colWidths=[240, 240])
    missing_table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                                       ("PADDING", (0, 0), (-1, -1), 6)]))
    story += [missing_table, Spacer(1, 14), Paragraph("Correlation", styles["Heading2"]),
              Paragraph(str(analysis["correlation"]), styles["Code"]),
              Spacer(1, 16), Paragraph("Data Visualizations", styles["Heading2"])]
    for item in chart_files or []:
        path = Path(item)
        if path.suffix.lower() == ".png" and path.is_file():
            story += [Image(str(path), width=450, height=270, kind="proportional"), Spacer(1, 12)]
    doc.build(story)
    return str(output)
