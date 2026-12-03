# Datasheet: LLM-Hot100-VA 32k

Following Gebru et al., "Datasheets for Datasets" (2021).

## Motivation
- **Purpose.** Human emotion ratings exist for only a few thousand songs. The question was whether a large language model
  can give valence and arousal labels for a whole chart history, so emotion trends in popular music can be studied at that
  scale.
- **Creators.** Janita Aamir and Patrick J. Donnelly, Soundbendor Lab, Oregon State University. The design follows Aamir
  and Donnelly (EvoMUSART 2026). The labels were collected by Isaac Brickner (Cascades Research Fellowship 2025).

## Composition
- **Instances.** 31,606 songs: every distinct title–artist pair on the weekly Billboard Hot 100 from 1958-08-06 to
  2024-12-04. Each song has four labelings (direct, words, reasons, paragraph) and the model's text.
- **What a record holds.**
  - Title and artist, both as sent to the model and with the commas restored.
  - First and last chart week, peak position, weeks on the chart.
  - Valence, arousal and (lexicon methods) dominance.
  - The model's words, reasons and paragraph, and the norm lemmas behind each score.
  - No audio, no lyrics files, no weekly chart tables, no images, no personal data. The model's text occasionally quotes
    a lyric line (17 quotes, one line each).
- **Missing values.** None. 249 answers that were unusable or incomplete in 2025 were re-asked in 2026 (see Collection).
- **Duplicates.** Three songs appear twice with different capitalization of the artist name, as charted. They are flagged
  by `case_duplicate_of`.
- **Splits.** None.
- **Errors and noise.**
  - The labels are model outputs and may be wrong. The reasons can contain invented facts, including invented lyrics.
  - The direct labels are coarse: 0.6 and 0.8 make up 76% of valence answers.
  - The lexicon scores are compressed toward the middle of the scale.

## Collection
- **How.** For each song and method, one chat completion request to the OpenAI API, given the title and artist from the
  chart data (`data/prompts/`). Answers with a null field were retried up to three times.
- **Model and settings.**
  - Model: `gpt-4o-mini`; the snapshot wasn't recorded. In early 2025 the alias pointed to `gpt-4o-mini-2024-07-18`.
  - The prompt went as a single `developer` message, in JSON mode.
  - Temperature and max tokens were the API defaults.
  - Time frame: February–March 2025.
- **2026 re-asks.** In 2025, 235 "paragraphs" were only the song title, and 9 paragraph answers and 1 five-word answer
  were null after three tries; 4 paragraphs came without their reasons. These 249 were asked again on 2026-12-02 with the same prompts and settings. Title-only
  replies were also rejected, with up to three tries; 5 songs needed 4–8. Every reply came from
  `gpt-4o-mini-2024-07-18`. The rows are marked `source` = `2026`, with details in `rerun_2026.csv`.
- **Chart data.** A weekly Hot 100 table scraped from billboard.com for the project. Who scraped it isn't recorded. Only
  per-song summaries are released.
- **Lexicon scoring.** Words are looked up in Warriner et al. (2013) (`V.Mean.Sum`, `A.Mean.Sum`, `D.Mean.Sum`) and
  rescaled (x − 1) / 8. Each lookup goes through the lowercased word, then the spaCy 3.8 lemma, then the hand-checked
  overrides (`lexicon_overrides.csv`), then the WordNet lemma. Five-word answers that are still missing get WordNet
  fallbacks. The reasons and paragraph are scored on content words only, without the song's own title and artist.
- **Human subjects.** No data were collected from people.

## Preprocessing
- Responses were parsed as JSON in 2025. Statuses are recorded per row.
- Commas restored in titles and artists, with the strings as sent kept alongside.
- The model's text is kept as written, including its quotes of lyric lines.

## Uses
- **Intended.**
  - Studying emotion trends in popular music over time.
  - Comparing LLM emotion judgments across methods, or with other sources.
  - Weak supervision for music emotion recognition.
- **Not intended.** Treating the labels as ground truth; inferring listeners' emotions; any commercial use (CC BY-NC).
- **Risks.**
  - The model knows famous songs better than obscure ones, so label quality varies with popularity, era and genre.
  - The prompts ask for an inference when the song is unknown.

## Distribution
- **License.** Data CC BY-NC 4.0, code MIT. The Warriner values are CC BY-NC-ND 3.0, included with attribution.
- **Trademarks.** Billboard and Hot 100 are trademarks of Billboard Media, LLC. Not affiliated with or endorsed by Billboard.
- **OpenAI terms.** These apply to the model outputs.

## Maintenance
- Maintained by the Soundbendor Lab (Patrick J. Donnelly). Errata are recorded in the README.
- Version 0.1.0.
