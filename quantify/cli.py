import argparse
from pathlib import Path

import pandas as pd
from tabulate import tabulate

from .core.logging import setup_logging, logger
from .core.config import load_settings, load_env, build_llm_config
from .data.loader import load_ohlcv_csv
from .data.features import add_basic_features
from .backtest.engine import run_backtest
from .backtest.metrics import compute_metrics
from .strategies.rule_based import ma_cross_signal
from .strategies.ai_policy import AIPolicy
from .models.llm_provider import LLMProvider


def _resolve_sample_path(symbol: str, root: Path) -> str:
    return str(root / "data" / "sample" / f"{symbol}_1d.csv")


def main() -> None:
    parser = argparse.ArgumentParser(prog="quantify")
    sub = parser.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("backtest", help="run backtest")
    b.add_argument("--strategy", choices=["rule", "ai"], default="rule")
    b.add_argument("--symbol", default="AAPL")
    b.add_argument("--cash", type=float, default=100000)
    b.add_argument("--model", default=None)

    args = parser.parse_args()

    setup_logging()
    load_env()
    # project root is the Quantify directory (one level up from this file's package root)
    root = Path(__file__).resolve().parents[1]
    settings = load_settings(str(root / "config" / "settings.yaml"))

    csv_path = _resolve_sample_path(args.symbol, root)
    logger.info(f"Loading data: {csv_path}")
    df = load_ohlcv_csv(csv_path)
    df = add_basic_features(df)

    if args.strategy == "rule":
        signal_fn = ma_cross_signal
    else:
        llm_cfg = build_llm_config(settings)
        model = args.model or llm_cfg.model
        provider = LLMProvider(provider=llm_cfg.provider, model=model, temperature=llm_cfg.temperature)
        policy = AIPolicy(provider)
        signal_fn = policy  # type: ignore

    res = run_backtest(
        df=df,
        initial_cash=float(args.cash),
        signal_fn=signal_fn,
        commission=float(settings["backtest"]["commission"]),
        slippage=float(settings["backtest"]["slippage"]),
    )
    tl = res["timeline"]
    metrics = compute_metrics(tl)
    table = [[k, f"{v:.4f}"] for k, v in metrics.items()]
    print(tabulate(table, headers=["metric", "value"], tablefmt="github"))


if __name__ == "__main__":
    main()

