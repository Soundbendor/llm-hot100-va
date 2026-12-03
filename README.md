# LLM-Hot100-VA 32k

**Valence and arousal labels from a large language model for 31,606 Billboard Hot 100 songs, August 1958 to December
2024.**

How has the mood of American popular music changed over six decades? Human emotion ratings exist for a few thousand songs
at most. LLM-Hot100-VA 32k labels every song that reached the Billboard Hot 100 between August 1958 and December 2024.
GPT-4o-mini was given only each song's title and artist, and labeled the song's emotion three ways:
- with numbers;
- with five words;
- with a paragraph.

The words and texts are also scored with standard word norms.

| | |
|---|---|
| Songs | 31,606 (every distinct title and artist on the weekly Hot 100, 1958-08-06 to 2024-12-04) |
| Labels per song | 4 (direct numbers; five words, reasons and paragraph scored with the Warriner norms) |
| Dimensions | Valence and arousal on [0, 1]; dominance for the lexicon scores |
| Text | The model's five words, reasons and paragraph |
| Chart facts | First and last chart week, peak position, weeks on the chart |
| License | Data CC BY-NC 4.0 · code MIT |

The three methods follow the design of Aamir and Donnelly (EvoMUSART 2026), which used them on five human-labeled music
emotion datasets (released as [LLM-MER-VA 23k](https://github.com/Soundbendor/llm-mer-va)). This dataset applies the same
design to the whole Hot 100. If you use it, please [cite that paper](#citation).

**Data:** everything is in [`data/`](data/) (50 MB).

> Billboard® and Hot 100® are trademarks of Billboard Media, LLC. This dataset is not affiliated with or endorsed by
> Billboard. It contains no Billboard images, no weekly chart tables and no lyrics files; the model's text sometimes
> quotes a line.

### An example: "I Can't Stop Loving You" by Ray Charles (No. 1, 1962)

| Method | Valence | Arousal | What the model said |
|---|---|---|---|
| Direct | 0.60 | 0.50 | |
| Words | 0.56 | 0.47 | *longing, heartbreak, nostalgic, soulful, unwavering* |
| Reasons | 0.59 | 0.41 | "The song expresses a deep longing for a lost love, revealing the emotional struggle of wanting to reconnect…" |
| Paragraph | 0.60 | 0.42 | "…a profound sense of longing and heartbreak, conveyed through heartfelt lyrics detailing an inability to let go of a past love…" |

## Contents

All files are in [`data/`](data/).

| File | Rows | What it holds |
|---|---|---|
| `songs.csv` | 31,606 | `uid` (`hot100:<n>`, in order of chart debut), `title`, `artist`, the strings as sent to the model (`title_prompted`, `artist_prompted`), `first_week`, `last_week`, `peak`, `weeks_on_chart`, `case_duplicate_of` |
| `gpt_labels.csv` | 126,424 | One row per song × method: `valence`, `arousal`, `dominance` on [0, 1], the raw values, `status`, `source` (`2025`, `2026` for a re-asked answer, or `2025+2026`), `n_words_matched` |
| `gpt_text.jsonl.gz` | 31,606 | The model's text per song: `words`, `word_reasons`, `paragraph`, `paragraph_reasons`, and the matched norm lemmas behind each lexicon score (`words_scored` with per-word values, `reasons_matched`, `paragraph_matched`), and `rerun_2026` (which answers were re-asked) |
| `rerun_2026.csv` | 249 | The answers re-asked in 2026: `uid`, `method`, `status_2025`, the `model` snapshot and `system_fingerprint` the API reported, `time_utc`, `attempts` |
| `lexicon_overrides.csv` | 56 | Hand-checked mappings for frequent words missing from the norms (see [Scoring](#scoring-the-words-and-texts)) |
| `prompts/` | 3 | The three prompt templates, verbatim (`{title}`, `{artist}`), and the call settings |

## The methods

All three prompts went to `gpt-4o-mini` through the OpenAI API in February–March 2025. Each was one request per song in
JSON mode. The model received the title and artist exactly as in the chart data, nothing else: no audio and no lyrics.
249 answers that were missing, unusable or incomplete in 2025 were asked again in December 2026 with the same setup (see
[Re-asked answers](#re-asked-answers)).

| Method | The model returns | Label | Songs with a label |
|---|---|---|---|
| `direct` | valence and arousal "between 0 and 1" | as returned | 31,606 |
| `words` | five emotion words, each with a reason | mean Warriner et al. (2013) norm of the five words, rescaled (x−1)/8 | 31,606 |
| `reasons` | the ten reasons (five for the words, five for the paragraph) | mean norm of their content words, rescaled | 31,606 |
| `paragraph` | a paragraph on the song's emotional content | mean norm of its content words, rescaled | 31,606 |

The prompts ask the model to consider "lyrics, analyses, reviews, interviews, fan discussions". If it doesn't know the song,
they ask it to "make an educated inference based on the artist's typical themes". The model never declines, so for
lesser-known songs the labels are inferences from the title and the artist.

Every song has all four labels (`status` `answered`).

### Re-asked answers
In 2025, 249 answers were unusable or incomplete:
- for 235 songs, the "paragraph" was only the song title;
- 9 paragraph answers and 1 five-word answer were still null after three tries;
- for 4 songs, the paragraph came without its reasons list, so their reasons score used the word-reasons only.

In December 2026 these were asked again, with the same prompts, model alias and settings. A reply was accepted when it
had no null field and, for the paragraph, more than three words other than the title and a reasons list. Otherwise it was retried, up to
three times as in 2025. Five songs, all with titles starting with a parenthesis or a contraction (e.g. "(He's My)
Dreamboat"), kept returning the title as the paragraph and needed 4 to 8 tries.

All 249 replies came from `gpt-4o-mini-2024-07-18`. Each accepted reply replaces that song's whole 2025 answer to that
prompt: the paragraph and its five reasons, or the five words and their reasons. These rows have `source` `2026`.
The song's `reasons` row then mixes both years, so its `source` is `2025+2026`. `rerun_2026.csv` lists the snapshot,
fingerprint, time and number of tries for each.

## Scales

| Labels | Raw scale | Rescaled |
|---|---|---|
| `direct` | 0–1 as returned (in steps of 0.05; 0.6 and 0.8 make up 76% of valence answers) | as is |
| `words`, `reasons`, `paragraph` | Warriner 1–9 | (x−1)/8, fixed endpoints |

The lexicon scores sit in a narrow band. For example, paragraph arousal has an SD of 0.023, because averaging many words pulls
every score toward the middle of the norms. They track the direct labels (r = 0.72–0.77 for valence), but their absolute
values aren't comparable to the direct ones. Standardize them if you need relative scores.

| | Mean valence | SD | Mean arousal | SD |
|---|---|---|---|---|
| direct | 0.648 | 0.154 | 0.573 | 0.115 |
| words | 0.624 | 0.127 | 0.473 | 0.061 |
| reasons | 0.638 | 0.033 | 0.420 | 0.017 |
| paragraph | 0.635 | 0.040 | 0.430 | 0.023 |

## Scoring the words and texts

Each word is looked up in the Warriner et al. (2013) norms. The first candidate found is used:
1. the lowercased word;
2. its spaCy (`en_core_web_sm` 3.8) lemma, in context;
3. a hand-checked override from `lexicon_overrides.csv`, for frequent words missing from the norms (for example, "longing"
   → *yearn* and "celebratory" → *celebration*);
4. its WordNet lemma.

For the five words only, a word still missing gets a WordNet synonym, a related form or a similar adjective. This covers rare
words: 1,033 uses in all. Every lookup is recorded in `gpt_text.jsonl.gz` (`matched_via`). 85 of 158,000 word answers
remain unmatched.

For the reasons and paragraph, the scoring:
- keeps content words only (nouns, verbs, adjectives, adverbs, interjections);
- drops the "Reason N:" prefixes;
- drops mentions of the song's own title and artist, so "I Can't Stop Loving You" doesn't score its own paragraph;
- averages over all matches, counting repeats.

The override table matters: about 26,600 uses in the five-word answers (for example "longing", "introspective",
"celebratory") would otherwise be lost or matched through a wrong-sense synonym.

## Trends by decade

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/trend-dark.png">
  <img src="figures/trend-light.png" alt="Line chart: mean direct valence and arousal by year of chart debut, 1958-2024. Arousal rises from about 0.51 to 0.63; valence stays near 0.64-0.69 until falling to about 0.60 after 2015." width="100%">
</picture>

Mean direct labels by decade of chart debut (`python reproduce.py data`):

| Decade | Songs | Valence | Arousal |
|---|---|---|---|
| 1950s | 918 | 0.661 | 0.516 |
| 1960s | 6,851 | 0.647 | 0.525 |
| 1970s | 5,288 | 0.664 | 0.545 |
| 1980s | 4,113 | 0.670 | 0.567 |
| 1990s | 3,429 | 0.655 | 0.575 |
| 2000s | 3,419 | 0.642 | 0.606 |
| 2010s | 4,421 | 0.644 | 0.631 |
| 2020s | 3,167 | 0.600 | 0.628 |

The model rates Hot 100 songs as steadily more energetic since the 1960s, and less positive in the 2020s.

The five-word answers show the shift in vocabulary. In the 1960s, "nostalgic" appears for 69% of songs. In the 2020s the
top words are "vulnerable", "nostalgic" and "reflective", and "confident" and "defiant" enter the top ten.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/words-dark.png">
  <img src="figures/words-light.png" alt="Bar charts of the ten most common emotion words, 1960s vs. 2020s. 1960s: nostalgic 69%, yearning 35%, hopeful 31%. 2020s: vulnerable 36%, nostalgic 35%, reflective 32%." width="100%">
</picture>

The figures are made by `python figures/make_figures.py` (needs `matplotlib`).

## Notes on the source data

- **Chart data.** The song list and chart facts come from a weekly Hot 100 table (345,887 rows) scraped from billboard.com
  for the project. We don't redistribute it.
  - `peak` is the best weekly rank; `weeks_on_chart` is the number of distinct chart weeks.
  - Dates are as in that table. They fall on Wednesdays (one on a Thursday), a few days off Billboard's own chart dates.
  - The table lacks the weeks of 1964-03-18, 1983-12-28 and 2024-05-29. 13 weeks in 1976–77 have 99 entries.
- **Commas.** The scraped table replaced commas with `;` in titles and `|` in artists, and the model saw those strings.
  `title` and `artist` restore the commas (771 titles, 526 artists). `title_prompted` and `artist_prompted` keep what the
  model saw.
- **Near-duplicates.** Three songs appear twice with different capitalization of the artist ("BossMan Dlow"/"BossMan
  DLow", "JENNIE"/"Jennie"), as Billboard listed them. Each was labeled separately. `case_duplicate_of` points the later row to
  the earlier one.
- **Lyrics.** The model's text is kept as written, including its occasional quotes of lyric lines: 17 quoted spans of six or
  more words other than titles, each a single line of at most ten words. Some may be misquoted or invented.

## Using the data

```bash
pip install -r requirements.txt
python reproduce.py data            # coverage, distributions, method agreement, decade trends
```

```python
from llm_hot100_va import wide, load_gpt_text
w = wide("data")          # one row per song: chart facts and <method>_valence / <method>_arousal
w.groupby(w.first_week.dt.year).direct_arousal.mean()
```

`llm_hot100_va.Lexicon` scores lemmas with the Warriner norms. The norms aren't included (CC BY-NC-ND 3.0); download them
from the article's supplementary material.

## Caveats

- **These are model outputs, not human judgments.** They may be wrong, and the reasons may be invented, including lyrics
  attributed to the wrong song.
- The model saw only the title and artist. It knows famous songs better than obscure ones, so label quality varies with
  popularity and era. Nothing in the data marks which songs the model actually knew.
- **Settings.** One sample per song at the API's default temperature. Answers with a null field were retried up to three
  times; which songs were retried in 2025 isn't recorded. The 2025 model snapshot wasn't recorded. In early 2025
  `gpt-4o-mini` pointed to `gpt-4o-mini-2024-07-18`, the snapshot that answered the 2026 re-asks. See `DATASHEET.md`.
- 249 answers (0.2%) were collected in December 2026, not 2025 (`source`).
- OpenAI's terms apply to the model outputs.

## License

- **Data:** CC BY-NC 4.0 (`LICENSE-DATA`).
- **Code:** MIT (`LICENSE`).

The per-word values in `gpt_text.jsonl.gz` are Warriner et al. norms (CC BY-NC-ND 3.0), included with attribution.

## Citation

If you use this dataset, please cite the paper whose design it follows, and the word norms:

- J. Aamir and P. J. Donnelly. "Addressing Dataset Scarcity in Music Emotion Recognition with LLMs." EvoMUSART 2026,
  LNCS 16523, pp. 3–20. doi:[10.1007/978-3-032-24350-8_1](https://doi.org/10.1007/978-3-032-24350-8_1).
- **Warriner norms:** A. B. Warriner, V. Kuperman, M. Brysbaert. "Norms of valence, arousal, and dominance for 13,915
  English lemmas." *Behavior Research Methods* 45(4), 2013.

## Acknowledgments

The labels were collected by Isaac Brickner during his 2025 Cascades Research Fellowship at Oregon State University,
working with Janita Aamir on her design. His symposium poster, *LLM Emotion Prediction*, is
[here](https://www.soundbendor.org/assets/pdf/projects/2025-llm-emotion-prediction-poster.pdf).

## Contact

Patrick J. Donnelly, Soundbendor Lab, Oregon State University (https://www.soundbendor.org).
