from pathlib import Path
from autoreport.loader import load_data


def test_load_csv():
    frame = load_data(str(Path("data") / "sales.csv"))
    assert frame.shape == (10, 4)
    assert "sales" in frame.columns
