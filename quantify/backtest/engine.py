from dataclasses import dataclass
from typing import Callable, Dict, List

import numpy as np
import pandas as pd


SignalFn = Callable[[pd.DataFrame, int], int]  # -1, 0, 1


@dataclass
class PortfolioState:
    cash: float
    position: float  # shares
    equity: float


def run_backtest(
    df: pd.DataFrame,
    initial_cash: float,
    signal_fn: SignalFn,
    commission: float = 0.0,
    slippage: float = 0.0,
) -> Dict[str, pd.DataFrame]:
    df = df.reset_index(drop=True).copy()
    close = df["close"].values
    dates = df["date"].values

    cash = initial_cash
    position = 0.0
    equity_curve: List[float] = []
    pos_curve: List[float] = []

    for i in range(len(df)):
        price = float(close[i])
        signal = int(signal_fn(df, i))

        # simple position target: full long / flat / full short (short not executed in sim)
        target_position_value = 0.0
        if signal > 0:
            target_position_value = cash + position * price
        elif signal < 0:
            target_position_value = 0.0

        target_shares = target_position_value / price
        trade_shares = target_shares - position
        if abs(trade_shares) > 1e-8:
            trade_price = price * (1 + slippage * np.sign(trade_shares))
            trade_cost = trade_shares * trade_price
            fee = abs(trade_cost) * commission
            cash -= trade_cost + fee
            position += trade_shares

        equity = cash + position * price
        equity_curve.append(equity)
        pos_curve.append(position)

    result = pd.DataFrame({
        "date": dates,
        "close": close,
        "equity": equity_curve,
        "position": pos_curve,
    })
    return {"timeline": result}

