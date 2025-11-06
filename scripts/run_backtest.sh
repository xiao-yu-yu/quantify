#!/usr/bin/env bash
set -e
PYTHONPATH=$(cd "$(dirname "$0")"/..; pwd) python -m quantify.cli backtest --strategy "$1" --symbol AAPL --cash 100000

