## AI 量化交易项目（Qwen 集成）

本项目提供端到端的 AI 量化交易框架：数据→特征→信号→回测→执行→风控，并内置 Qwen 大模型信号提供器与可对比的规则策略基线。

### 目录结构

```
Quantify/
  README.md
  requirements.txt
  .env.example
  config/
    settings.yaml
  data/
    sample/
      AAPL_1d.csv
  src/
    cli.py
    core/
      config.py
      logging.py
    data/
      loader.py
      features.py
    backtest/
      engine.py
      metrics.py
    strategies/
      rule_based.py
      ai_policy.py
    models/
      llm_provider.py
      qwen_adapter.py
    risk/
      risk_manager.py
    execution/
      broker_sim.py
  notebooks/
    01_quickstart.ipynb (可选)
  scripts/
    run_backtest.sh
```

### 快速开始

1. 创建并激活虚拟环境（可选）
2. 安装依赖：`pip install -r requirements.txt`
3. 复制 `.env.example` 为 `.env` 并填写密钥（若使用 Qwen）
4. 运行基线回测：

```bash
python -m quantify.src.cli backtest --strategy rule --symbol AAPL --cash 100000
```

5. 运行 Qwen 驱动回测（需要 DASHSCOPE_API_KEY 或 OPENAI_API_KEY）：

```bash
python -m quantify.src.cli backtest --strategy ai --symbol AAPL --cash 100000 --model qwen-turbo
```

### 功能
- 读取本地 CSV（示例 `data/sample/AAPL_1d.csv`）
- 简单特征：移动均线、RSI
- 回测引擎：逐日撮合、现金与仓位管理
- 绩效指标：累计收益、最大回撤、夏普比率
- 策略：规则基线、Qwen 大模型信号
- 风控：最大仓位、止损/止盈（可扩展）

### 环境变量
- `DASHSCOPE_API_KEY`（Qwen 可选）
- `OPENAI_API_KEY`（可选）

### 免责声明
本项目仅用于研究与教育目的，不构成任何投资建议。历史回测不代表未来表现，实盘有滑点与各类风险，请谨慎使用。


