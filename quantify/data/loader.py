from pathlib import Path
import pandas as pd


def load_ohlcv_csv(csv_path: str) -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"])  # type: ignore
    df = df.sort_values("date").reset_index(drop=True)
    return df

