import numpy as np
import pandas as pd


def compute_metrics(tl: pd.DataFrame) -> dict:
    equity = tl["equity"].values.astype(float)
    if equity.size < 2:
        returns = np.zeros_like(equity)
    else:
        ret = np.diff(equity) / equity[:-1]
        returns = np.concatenate([[0.0], ret])
    cum_return = float(equity[-1] / equity[0] - 1.0)
    dd = _max_drawdown(equity)
    sharpe = _sharpe_ratio(returns)
    return {
        "cum_return": cum_return,
        "max_drawdown": dd,
        "sharpe": sharpe,
    }


def _max_drawdown(equity: np.ndarray) -> float:
    peak = -np.inf
    max_dd = 0.0
    for v in equity:
        peak = max(peak, v)
        dd = (v - peak) / peak if peak > 0 else 0.0
        max_dd = min(max_dd, dd)
    return float(-max_dd)


def _sharpe_ratio(returns: np.ndarray, risk_free: float = 0.0) -> float:
    r = returns - risk_free
    if r.std() == 0:
        return 0.0
    # assume daily returns; annualize by sqrt(252)
    return float((r.mean() / r.std()) * np.sqrt(252))

