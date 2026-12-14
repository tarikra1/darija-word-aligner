"""Darija Word Aligner — Multi-model CTC acoustic word-level forced aligner for Moroccan Darija, Modern Standard Arabic, French, and English code-switched speech with BiDi HTML & SRT export."""

__version__ = "0.2.0"
from . import v2_extensions
__all__ = ['aligner', 'transcribe', 'v2_extensions', '__version__']
