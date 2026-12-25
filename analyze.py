#!/usr/bin/env python3
"""分析 sensor.log：统计各传感器与日志级别数量，并保存图表。

用法:
    python analyze.py                       # 默认读 sensor.log，输出 outputs/sensor_summary.png
    python analyze.py --log other.log --out summary.png
"""

import argparse
import os
import re

import matplotlib

matplotlib.use("Agg")  # 无显示环境（WSL 无 X）也能直接保存图片
import matplotlib.pyplot as plt
import pandas as pd

# 行格式: [时间] 级别 传感器 描述
LINE_RE = re.compile(r"^\[(?P<ts>[^\]]+)\] +(?P<level>\w+) +(?P<sensor>\w+) +(?P<msg>.*)$")


def load_log(path: str) -> pd.DataFrame:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            m = LINE_RE.match(line)
            if not m:
                raise ValueError(f"{path}:{lineno} 无法解析: {line}")
            rows.append(m.groupdict())
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="统计 sensor.log 传感器/级别数量并出图")
    parser.add_argument("--log", default="sensor.log", help="日志文件路径")
    parser.add_argument(
        "--out",
        default="outputs/sensor_summary.png",
        help="输出图片路径（默认 outputs/sensor_summary.png）",
    )
    args = parser.parse_args()

    df = load_log(args.log)
    if df.empty:
        print("日志为空，无数据可统计")
        return

    sensor_counts = df["sensor"].value_counts()
    level_counts = df["level"].value_counts()
    cross = df.groupby(["level", "sensor"]).size().unstack(fill_value=0)

    print("=== 各传感器数量 ===")
    for sensor, n in sensor_counts.items():
        print(f"{sensor:<8} {n}")
    print("=== 各日志级别数量 ===")
    for level, n in level_counts.items():
        print(f"{level:<6} {n}")
    print("=== 传感器 × 级别 ===")
    print(cross)

    # 左图：按传感器；右图：按日志级别
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    bars1 = axes[0].bar(sensor_counts.index, sensor_counts.values, color="steelblue")
    axes[0].set_title("Count by Sensor")
    axes[0].set_ylabel("count")
    axes[0].bar_label(bars1)

    bars2 = axes[1].bar(level_counts.index, level_counts.values, color="tomato")
    axes[1].set_title("Count by Level")
    axes[1].set_ylabel("count")
    axes[1].bar_label(bars2)

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    fig.savefig(args.out, dpi=150)
    print(f"\n图片已保存: {args.out}")


if __name__ == "__main__":
    main()
