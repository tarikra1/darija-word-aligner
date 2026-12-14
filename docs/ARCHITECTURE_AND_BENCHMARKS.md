# Architecture, Acoustic Windowing & OpenAI Codex Maintainer Benchmarks

## 1. Why Single-Pass Forced Alignment Fails on Maghrebi Code-Switching

When speakers alternate within a single breath group between **Moroccan Darija** (written in Arabic script) and **French or English** technical vocabulary (written in Latin script), a single phoneme CTC head drops cross-script spans or assigns zero-width timestamps at script boundaries.

`darija-word-aligner` resolves this deterministically in two acoustic passes:

1. **Pass 1 — Arabic/Darija Backbone (`jonatasgrosman/wav2vec2-large-xlsr-53-arabic`):**
   - Spoken numerals (`0..360`, `100%`) and tech acronyms (`QR`, `AI`) are expanded via `DEFAULT_DARIJA_ALIASES` (or regional `ma` / `dz` / `tn` dialect packs) for acoustic CTC matching while preserving the original display token in the emitted subtitle stream.
2. **Pass 2 — Bounded French/English Acoustic Windows:**
   - Contiguous Latin runs are isolated into micro-windows tightly bounded (`±0.18s`) by the already-anchored preceding and following Darija word boundaries, preventing cross-sentence drift.
3. **Pass 3 — Proclitic Consolidation & BiDi Isolation:**
   - Standalone Arabic proclitics (`الـ`, `فـ`, `بـ`, `لـ`) merge cleanly onto the following token (`start = proclitic.start`, `end = head_word.end`).
   - Pure-Latin spans are wrapped in `<bdi dir="ltr">...</bdi>` so downstream HTML/CSS/WebVTT renderers never reverse punctuation or adjacent RTL words.

---

## 2. OpenAI Codex Maintainer Review Checklist

Automated PR reviews and Codex CI tasks verify four strict invariants on every pull request:

| Invariant | Verification Command / Test |
|---|---|
| Zero overlapping word cues (`word[i].end <= word[i+1].start`) | `pytest tests/test_darija_word_aligner.py` & `audit_alignment_quality()` |
| Mandatory `<bdi dir="ltr">` wrapping on Latin tokens inside RTL cues | `tests/test_v02_extensions.py::test_webvtt_and_audit` |
| Lazy GPU imports (`torch`, `whisperx`) so CPU/headless CI stays `<2s` | `.github/workflows/ci.yml` (`Python 3.10 / 3.11 / 3.12`) |
| Explicit `encoding="utf-8"` and `ensure_ascii=False` on all JSON/SRT/VTT | Static review via `AGENTS.md` |
