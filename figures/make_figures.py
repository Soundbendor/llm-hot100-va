"""Make the README figures (light and dark versions) from the release data.

Usage: python figures/make_figures.py [DATA_DIR] [OUT_DIR]     (needs matplotlib)
"""
import sys
from collections import Counter
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from llm_hot100_va import load_gpt_text, wide  # noqa: E402

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent

# Oregon State colors, checked for colorblind separation and contrast on GitHub's light and dark backgrounds.
THEMES = {
    "light": dict(surface="#ffffff", text="#1f2328", muted="#59636e", grid="#d8dee4",
                  valence="#D73F09", arousal="#00859B"),
    "dark": dict(surface="#0d1117", text="#e6edf3", muted="#9198a1", grid="#30363d",
                 valence="#E8590C", arousal="#00A3BD"),
}

w = wide(DATA)
w["year"] = w.first_week.dt.year
w["decade"] = (w.year // 10) * 10


def style(ax, t):
    ax.set_facecolor(t["surface"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(t["grid"])
    ax.tick_params(colors=t["muted"], labelsize=9, length=0)
    ax.grid(color=t["grid"], linewidth=0.6)
    ax.set_axisbelow(True)


def fig_trend(t, path):
    y = w.groupby("year").agg(n=("uid", "size"), v=("direct_valence", "mean"), vs=("direct_valence", "std"),
                              a=("direct_arousal", "mean"), as_=("direct_arousal", "std"))
    y = y[y.n >= 20]
    fig, ax = plt.subplots(figsize=(9, 4.2), facecolor=t["surface"])
    style(ax, t)
    ax.grid(axis="x", visible=False)
    for col, sd, name in (("v", "vs", "Valence"), ("a", "as_", "Arousal")):
        c = t[name.lower()]
        ci = 1.96 * y[sd] / np.sqrt(y.n)
        ax.fill_between(y.index, y[col] - ci, y[col] + ci, color=c, alpha=0.18, linewidth=0)
        ax.plot(y.index, y[col], color=c, linewidth=2, label=name)
        ax.annotate(name, (y.index[-1], y[col].iloc[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=10, color=t["text"], fontweight="bold")
    ax.set_xlim(y.index.min(), y.index.max() + 6)
    ax.set_xticks(range(1960, 2021, 10))
    ax.set_ylabel("Mean direct label (0–1)", color=t["muted"], fontsize=9)
    ax.set_title("GPT-4o-mini hears the Hot 100 getting more energetic", loc="left", color=t["text"],
                 fontsize=13, fontweight="bold", pad=22)
    ax.text(0, 1.02, "Mean valence and arousal by year of chart debut; bands = 95% CI. Axis does not start at 0.",
            transform=ax.transAxes, color=t["muted"], fontsize=9)
    leg = ax.legend(loc="lower left", frameon=False, fontsize=9, ncol=2)
    for txt in leg.get_texts():
        txt.set_color(t["text"])
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=t["surface"])
    plt.close(fig)


def word_shares():
    dec = dict(zip(w.uid, w.decade))
    cnt, n = {}, Counter()
    for r in load_gpt_text(DATA):
        d = dec[r["uid"]]
        n[d] += 1
        cnt.setdefault(d, Counter()).update({x.strip().lower() for x in r["words"]})
    return {d: pd.Series(c).div(n[d]).sort_values(ascending=False) for d, c in cnt.items()}


SHARES = word_shares()


def fig_words(t, path, decades=(1960, 2020), k=10):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), facecolor=t["surface"], sharex=True)
    xmax = max(SHARES[d].iloc[:k].max() for d in decades) * 100
    for ax, d in zip(axes, decades):
        style(ax, t)
        ax.grid(axis="y", visible=False)
        s = SHARES[d].iloc[:k][::-1] * 100
        ax.barh(s.index, s.values, color=t["arousal"], height=0.7)
        for i, v in enumerate(s.values):
            ax.text(v + xmax * 0.015, i, f"{v:.0f}%", va="center", fontsize=8.5, color=t["muted"])
        ax.set_xlim(0, xmax * 1.15)
        ax.tick_params(axis="y", labelsize=10, labelcolor=t["text"])
        ax.set_title(f"{d}s ({int((w.decade == d).sum()):,} songs)", loc="left", color=t["text"], fontsize=11,
                     fontweight="bold")
        ax.set_xlabel("% of the decade's songs", color=t["muted"], fontsize=9)
    fig.suptitle("The model's most common emotion words, 1960s vs. 2020s", x=0.01, ha="left", color=t["text"],
                 fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=t["surface"])
    plt.close(fig)


for mode, t in THEMES.items():
    fig_trend(t, OUT / f"trend-{mode}.png")
    fig_words(t, OUT / f"words-{mode}.png")
for d in (1960, 2020):
    print(d, SHARES[d].iloc[:10].round(3).to_dict())
print("wrote", sorted(p.name for p in OUT.glob("*.png")))
