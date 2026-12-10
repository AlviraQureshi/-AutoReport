"""Static and interactive chart generation."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import pandas as pd


def create_static_chart(df: pd.DataFrame, chart_type: str, output_path: str,
                        x: str, y: str) -> str:
    if x not in df.columns or y not in df.columns:
        raise ValueError("Selected chart columns do not exist in the dataset.")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    if chart_type == "bar":
        sns.barplot(data=df, x=x, y=y, ax=ax)
    elif chart_type == "line":
        sns.lineplot(data=df, x=x, y=y, marker="o", ax=ax)
    elif chart_type == "scatter":
        sns.scatterplot(data=df, x=x, y=y, ax=ax)
    elif chart_type == "histogram":
        sns.histplot(data=df, x=y, kde=True, ax=ax)
    else:
        plt.close(fig)
        raise ValueError(f"Unsupported chart type: {chart_type}")
    ax.set_title(f"{chart_type.title()} Chart")
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(output, dpi=150)
    plt.close(fig)
    return str(output)


def create_interactive_chart(df: pd.DataFrame, chart_type: str,
                             output_path: str, x: str, y: str) -> str:
    if x not in df.columns or y not in df.columns:
        raise ValueError("Selected chart columns do not exist in the dataset.")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    makers = {"bar": px.bar, "line": px.line, "scatter": px.scatter}
    if chart_type not in makers:
        raise ValueError(f"Unsupported interactive chart: {chart_type}")
    fig = makers[chart_type](df, x=x, y=y, title=f"{chart_type.title()} Chart")
    fig.write_html(str(output), include_plotlyjs=True)
    return str(output)
