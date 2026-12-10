import pandas as pd
from autoreport.analyzer import (
    get_basic_statistics, get_missing_values, get_correlation,
    get_trend, detect_anomalies, analyze_data
)


def test_basic_statistics():
    result = get_basic_statistics(pd.DataFrame({"sales": [100, 200, 300, 400]}))
    assert result["sales"]["mean"] == 250
    assert result["sales"]["minimum"] == 100
    assert result["sales"]["maximum"] == 400


def test_missing_values():
    assert get_missing_values(pd.DataFrame({"sales": [100, None, 300]}))["sales"] == 1


def test_correlation():
    result = get_correlation(pd.DataFrame({"sales": [10, 20, 30], "profit": [5, 10, 15]}))
    assert round(result["sales"]["profit"], 2) == 1.0


def test_trend():
    result = get_trend(pd.DataFrame({"sales": [100, 200, 300]}), "sales")
    assert result["percentage_growth"] == 200


def test_anomaly_detection():
    result = detect_anomalies(pd.DataFrame({"sales": [100, 110, 105, 1000]}),
                              "sales", method="iqr")
    assert bool(result["is_anomaly"].iloc[3])


def test_complete_analysis():
    result = analyze_data(pd.DataFrame({"sales": [100, 200, 300]}))
    assert result["rows"] == 3
    assert result["columns"] == 1
    assert "sales" in result["column_names"]
