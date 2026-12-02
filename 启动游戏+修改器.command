#!/bin/bash
# 双击运行：先开修改器，再开游戏。关掉这个终端窗口 = 关闭修改器。
cd "$(dirname "$0")" || exit 1
PY="$(command -v python3)"
if [ -z "$PY" ]; then
  echo "没找到 python3，请先安装（brew install python）。"
  read -r -p "按回车退出…" _
  exit 1
fi
"$PY" "修改器/trainer.py" &
TRAINER=$!
sleep 1
open "启动游戏.app"
wait $TRAINER
