import pandas as pd


def ma_cross_signal(df: pd.DataFrame, i: int) -> int:
    if i < 20:
        return 0
    ma5 = df.loc[i, "ma5"]
    ma20 = df.loc[i, "ma20"]
    prev_ma5 = df.loc[i - 1, "ma5"]
    prev_ma20 = df.loc[i - 1, "ma20"]
    if pd.isna(ma5) or pd.isna(ma20) or pd.isna(prev_ma5) or pd.isna(prev_ma20):
        return 0
    if prev_ma5 <= prev_ma20 and ma5 > ma20:
        return 1
    if prev_ma5 >= prev_ma20 and ma5 < ma20:
        return -1
    return 0

