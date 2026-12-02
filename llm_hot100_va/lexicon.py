"""Score words with the Warriner et al. (2013) norms, as the words, reasons and paragraph methods do.

The norms are not shipped (CC BY-NC-ND 3.0). Download Ratings_Warriner_et_al.csv (or BRM-emot-submit.csv) from
https://link.springer.com/article/10.3758/s13428-012-0314-x and pass its path.
Raw scores are means on the 1-9 scale; rescaled scores are (x - 1) / 8.

The release's own lemmas (in gpt_text.jsonl.gz) are already looked up; `score` takes those lemmas directly.
"""
import pandas as pd


class Lexicon:
    def __init__(self, path):
        w = pd.read_csv(path)
        w["Word"] = w["Word"].astype(str).str.lower()
        self.v = dict(zip(w["Word"], w["V.Mean.Sum"]))
        self.a = dict(zip(w["Word"], w["A.Mean.Sum"]))
        self.d = dict(zip(w["Word"], w["D.Mean.Sum"]))

    def score(self, lemmas):
        """Mean (valence, arousal, dominance) on 1-9 over the lemmas found in the norms, plus the count found.
        Repeated lemmas count each time, as in the release."""
        hits = [x for x in (str(t).lower() for t in lemmas) if x in self.v]
        if not hits:
            return float("nan"), float("nan"), float("nan"), 0
        n = len(hits)
        return (sum(self.v[x] for x in hits) / n, sum(self.a[x] for x in hits) / n,
                sum(self.d[x] for x in hits) / n, n)

    @staticmethod
    def rescale(x):
        return (x - 1) / 8
