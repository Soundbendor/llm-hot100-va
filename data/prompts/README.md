# Prompts and call settings

`direct.txt`, `words.txt` and `paragraph.txt` are the three prompt templates exactly as sent, including their leading
whitespace and, for `direct.txt`, a stray opening quote character. `{title}` and `{artist}` were filled with
`title_prompted` and `artist_prompted` from `songs.csv`.

| Setting | Value | Source |
|---|---|---|
| API | OpenAI Chat Completions | project code |
| Model | `gpt-4o-mini` (alias). In early 2025 it pointed to `gpt-4o-mini-2024-07-18` | alias from code; snapshot inferred |
| Messages | one message, role `developer`, holding the prompt; no system prompt | project code |
| Response format | `{"type": "json_object"}` | project code |
| Temperature, max tokens | API defaults (not set) | project code |
| Samples | one per song and method | project code |
| Retries | up to 3 when the JSON had a null field; failures kept as missing | project code |
| Time frame | February–March 2025 | project history |

**2026 re-asks.** The 249 answers that were unusable or incomplete in 2025 (`rerun_2026.csv`) were asked again on 2026-12-02 with the
same templates and settings. Each reply was checked for null fields and, for the paragraph prompt, a paragraph that
isn't just the title and has a reasons list. Failures were retried, three times in the first pass and up to ten for the last five songs. The
API reported `gpt-4o-mini-2024-07-18` for every reply.
