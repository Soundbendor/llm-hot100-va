"""LLM-Hot100-VA 32k: GPT-4o-mini valence and arousal labels for 31,606 Billboard Hot 100 songs (1958-2024)."""
from .load import METHODS, load_gpt_labels, load_gpt_text, load_scores_2025, load_songs, wide
from .lexicon import Lexicon

__version__ = "0.1.0"
