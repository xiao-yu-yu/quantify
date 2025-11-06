import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.graph_objects as go


# Ensure Quantify is importable when running `streamlit run app.py`
ROOT = Path(__file__).resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from quantify.core.config import load_settings, load_env, build_llm_config  # type: ignore
from quantify.data.loader import load_ohlcv_csv  # type: ignore
from quantify.data.features import add_basic_features  # type: ignore
from quantify.backtest.engine import run_backtest  # type: ignore
from quantify.backtest.metrics import compute_metrics  # type: ignore
from quantify.strategies.rule_based import ma_cross_signal  # type: ignore
from quantify.strategies.ai_policy import AIPolicy  # type: ignore
from quantify.models.llm_provider import LLMProvider  # type: ignore


def plot_candlestick(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure(data=[go.Candlestick(
        x=df["date"], open=df["open"], high=df["high"], low=df["low"], close=df["close"]
    )])
    if "ma5" in df.columns:
        fig.add_trace(go.Scatter(x=df["date"], y=df["ma5"], mode="lines", name="MA5"))
    if "ma20" in df.columns:
        fig.add_trace(go.Scatter(x=df["date"], y=df["ma20"], mode="lines", name="MA20"))
    fig.update_layout(height=500, margin=dict(l=10, r=10, t=30, b=10))
    return fig


def plot_equity(tl: pd.DataFrame) -> go.Figure:
    fig = go.Figure(data=[go.Scatter(x=tl["date"], y=tl["equity"], mode="lines", name="Equity")])
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10))
    return fig


def main() -> None:
    st.set_page_config(page_title="Quantify Dashboard", layout="wide")
    st.title("Quantify: 回测可视化 (Qwen 集成)")

    load_env()
    settings = load_settings(str(ROOT / "config" / "settings.yaml"))

    with st.sidebar:
        st.header("参数")
        strategy = st.selectbox("策略", ["rule", "ai"], index=0)
        symbol = st.text_input("标的", value="AAPL")
        cash = st.number_input("初始资金", value=100000, step=10000)
        model = st.text_input("LLM模型(用于AI策略)", value="qwen-turbo")
        run_btn = st.button("运行回测")

    csv_path = str(ROOT / "data" / "sample" / f"{symbol}_1d.csv")
    st.caption(f"数据路径: {csv_path}")

    df = load_ohlcv_csv(csv_path)
    df = add_basic_features(df)

    llm_cfg = build_llm_config(settings)
    if strategy == "rule":
        signal_fn = ma_cross_signal
    else:
        provider = LLMProvider(provider=llm_cfg.provider, model=model or llm_cfg.model, temperature=llm_cfg.temperature)
        policy = AIPolicy(provider)
        signal_fn = policy  # type: ignore

    if run_btn:
        res = run_backtest(
            df=df,
            initial_cash=float(cash),
            signal_fn=signal_fn,
            commission=float(settings["backtest"]["commission"]),
            slippage=float(settings["backtest"]["slippage"]),
        )
        tl = res["timeline"]
        metrics = compute_metrics(tl)

        st.subheader("K线与均线")
        st.plotly_chart(plot_candlestick(df), use_container_width=True)

        st.subheader("资金曲线")
        st.plotly_chart(plot_equity(tl), use_container_width=True)

        st.subheader("绩效指标")
        st.table(pd.DataFrame([metrics]))
    else:
        st.info("设置参数后点击 ‘运行回测’ 以查看结果。")


if __name__ == "__main__":
    main()


