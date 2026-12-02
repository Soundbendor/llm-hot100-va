"""Readers for the release tables. `root` is the folder holding songs.csv, gpt_labels.csv, scores_2025.csv and
gpt_text.jsonl.gz (the repository's data/ folder)."""
import gzip
import json
from pathlib import Path

import pandas as pd

METHODS = ["direct", "words", "reasons", "paragraph"]


def load_songs(root):
    return pd.read_csv(Path(root) / "songs.csv", keep_default_na=False, na_values=[""],
                       parse_dates=["first_week", "last_week"])


def load_gpt_labels(root):
    return pd.read_csv(Path(root) / "gpt_labels.csv", dtype={"n_words_matched": "Int64"})


def load_scores_2025(root):
    """The lexicon scores as computed in 2025 (used by the Hot 100 Emotion demo), one row per song."""
    return pd.read_csv(Path(root) / "scores_2025.csv")


def load_gpt_text(root):
    """Yield one dict per song from gpt_text.jsonl.gz (or an unzipped gpt_text.jsonl)."""
    p = Path(root) / "gpt_text.jsonl.gz"
    opener = (lambda: gzip.open(p, "rt", encoding="utf-8")) if p.exists() else \
        (lambda: open(Path(root) / "gpt_text.jsonl", encoding="utf-8"))
    with opener() as f:
        for line in f:
            yield json.loads(line)


def wide(root, dims=("valence", "arousal")):
    """One row per song: chart summary plus <method>_<dim> for each method. Only usable labels are kept
    (status answered or partial); everything else is NaN."""
    s = load_songs(root)
    g = load_gpt_labels(root)
    g = g[g.status.isin(["answered", "partial"])]
    g = g.pivot(index="uid", columns="method", values=list(dims))
    g.columns = [f"{m}_{d}" for d, m in g.columns]
    return s.merge(g.reset_index(), on="uid", how="left")
