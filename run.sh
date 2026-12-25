#!/usr/bin/env bash
# 统计 sensor.log 中各传感器的 ERROR 次数
# 用法: bash run.sh [日志文件]   默认读取 sensor.log
set -euo pipefail

LOG_FILE="${1:-sensor.log}"

# 日志文件不存在则报错退出
if [[ ! -f "$LOG_FILE" ]]; then
  echo "错误: 找不到日志文件 '$LOG_FILE'" >&2
  exit 1
fi

echo "=== 各传感器 ERROR 次数统计 ($LOG_FILE) ==="
# grep 过滤出含 " ERROR " 的行 -> awk 提取传感器字段(第4列)
# -> sort 排序 -> uniq -c 合并计数
# 末尾 || true 防止 grep 无匹配时(退出码1)触发 set -e/pipefail 中断脚本
grep " ERROR " "$LOG_FILE" \
  | awk '{print $4}' \
  | sort \
  | uniq -c \
  || true
