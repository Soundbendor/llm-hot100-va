"""Summary numbers for LLM-Hot100-VA 32k: coverage, label distributions, agreement between methods, trends by decade.

Usage: python reproduce.py DATA_DIR
"""
import sys

import pandas as pd

from llm_hot100_va import METHODS, load_gpt_labels, wide

root = sys.argv[1] if len(sys.argv) > 1 else "data"
pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)
g = load_gpt_labels(root)
print("== Label status by method\n", g.groupby(["method", "status"]).size().unstack(fill_value=0).loc[METHODS], "\n")

w = wide(root)
cols = [f"{m}_{d}" for d in ("valence", "arousal") for m in METHODS]
print("== Means and SDs (0-1 scale)\n", w[cols].agg(["count", "mean", "std"]).T.round(3), "\n")
for d in ("valence", "arousal"):
    c = [f"{m}_{d}" for m in METHODS]
    print(f"== Pearson r between methods, {d}\n", w[c].corr().round(3), "\n")

w["decade"] = (w.first_week.dt.year // 10 * 10).astype(str) + "s"
for label, sub in [("all songs", w), ("top 10 hits (peak <= 10)", w[w.peak <= 10])]:
    t = sub.groupby("decade").agg(n=("uid", "size"), direct_valence=("direct_valence", "mean"),
                                  direct_arousal=("direct_arousal", "mean"), words_valence=("words_valence", "mean"),
                                  words_arousal=("words_arousal", "mean"))
    print(f"== By decade of chart debut, {label}\n", t.round(3), "\n")

print("== Re-asked in 2026 (rows by method and source)\n",
      g.groupby(["method", "source"]).size().unstack(fill_value=0).loc[METHODS])
