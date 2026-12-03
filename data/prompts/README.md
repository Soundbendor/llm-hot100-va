# Prompts and call settings

`direct.txt`, `words.txt` and `paragraph.txt` are the three prompt templates exactly as sent, including their leading
whitespace and, for `direct.txt`, a stray opening quote character. `{title}` and `{artist}` were filled with
`title_prompted` and `artist_prompted` from `songs.csv`.

| Setting | Value | Source |
|---|---|---|
| API | OpenAI Chat Completions | project code |
| Model | `gpt-4o-mini` (snapshot `gpt-4o-mini-2024-07-18`) | project code; API |
| Messages | one message, role `developer`, holding the prompt; no system prompt | project code |
| Response format | `{"type": "json_object"}` | project code |
| Temperature, max tokens | API defaults (not set) | project code |
| Samples | one per song and method | project code |
| Retries | asked again when the JSON had a null field or the paragraph only repeated the title | project code |
| Time frame | February 2025 to December 2026 | project history |
