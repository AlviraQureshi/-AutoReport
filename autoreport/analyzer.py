"""Statistical analysis, trend analysis, and anomaly detection."""
import numpy as np
import pandas as pd


def get_basic_statistics(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include=np.number)
    result = {}
    for column in numeric.columns:
        values = numeric[column].dropna()
        mode = values.mode()
        result[column] = {
            "count": int(values.count()),
            "mean": float(values.mean()) if len(values) else None,
            "median": float(values.median()) if len(values) else None,
            "mode": float(mode.iloc[0]) if not mode.empty else None,
            "minimum": float(values.min()) if len(values) else None,
            "maximum": float(values.max()) if len(values) else None,
            "standard_deviation": float(values.std()) if len(values) > 1 else 0.0,
        }
    return result


def get_correlation(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include=np.number)
    if numeric.shape[1] < 2:
        return {}
    return numeric.corr().round(3).to_dict()


def get_missing_values(df: pd.DataFrame) -> dict:
    return {str(col): int(count) for col, count in df.isna().sum().items()}


def get_trend(df: pd.DataFrame, column: str, window: int = 3) -> dict:
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")
    if window < 1:
        raise ValueError("Window must be at least 1.")
    values = pd.to_numeric(df[column], errors="coerce").dropna()
    if values.empty:
        raise ValueError(f"No numeric data found in: {column}")
    growth = None
    if len(values) > 1 and values.iloc[0] != 0:
        growth = float((values.iloc[-1] - values.iloc[0]) / abs(values.iloc[0]) * 100)
    return {"moving_average": values.rolling(window, min_periods=1).mean().tolist(),
            "percentage_growth": growth}


def detect_anomalies(df: pd.DataFrame, column: str, method: str = "zscore",
                     threshold: float = 3.0) -> pd.DataFrame:
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")
    values = pd.to_numeric(df[column], errors="coerce")
    if method == "zscore":
        std = values.std()
        if pd.isna(std) or std == 0:
            flags = pd.Series(False, index=df.index)
        else:
            flags = ((values - values.mean()) / std).abs() > threshold
    elif method == "iqr":
        q1, q3 = values.quantile([0.25, 0.75])
        spread = q3 - q1
        flags = (values < q1 - 1.5 * spread) | (values > q3 + 1.5 * spread)
    else:
        raise ValueError("method must be 'zscore' or 'iqr'.")
    result = df.copy()
    result["is_anomaly"] = flags.fillna(False).astype(bool)
    return result


def analyze_data(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": [str(c) for c in df.columns],
        "basic_statistics": get_basic_statistics(df),
        "correlation": get_correlation(df),
        "missing_values": get_missing_values(df),
        "duplicate_rows": int(df.duplicated().sum()),
    }
