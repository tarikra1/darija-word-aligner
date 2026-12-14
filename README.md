# Darija Word Aligner (`darija-word-aligner`)

[![CI](https://github.com/tarikra1/darija-word-aligner/actions/workflows/ci.yml/badge.svg)](https://github.com/tarikra1/darija-word-aligner/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/tarikra1/darija-word-aligner?include_prereleases)](https://github.com/tarikra1/darija-word-aligner/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)

> Multi-model CTC acoustic word-level forced aligner for Moroccan Darija, Modern Standard Arabic, French, and English code-switched speech with BiDi HTML & SRT export.

---

## Why `darija-word-aligner` Exists

Standard ASR forced aligners break on North African code-switched speech where speakers switch mid-sentence between Moroccan Darija (Arabic script), French, and English technical terms. Single-language phoneme models either drop Latin tokens, transliterate them into unreadable Arabic letters, or scramble RTL/LTR visual word order in downstream subtitle renderers. `darija-word-aligner` solves this with two-pass bounded CTC acoustic alignment, Moroccan spoken numeral/brand pronunciation aliases, standalone Arabic proclitic merging, and BiDi-safe `<bdi dir="ltr">` output.

---

## Architecture

```mermaid
flowchart LR
    A["Audio / Video Input"] --> B["faster-whisper Draft (transcribe.py)"]
    B --> C["Code-Switched Span Splitter (Arabic / French / English)"]
    C --> D["Pass 1: Arabic/Darija wav2vec2 CTC Alignment"]
    D --> E["Pass 2: Bounded French/English CTC Alignment"]
    E --> F["Proclitic Merger (الـ / فـ / بـ / لـ)"]
    F --> G["Zero-Overlap SRT + BiDi <bdi dir='ltr'> JSON"]
```

---

## Installation

```bash
# Core lightweight CLI & library
pip install git+https://github.com/tarikra1/darija-word-aligner.git

# Local editable development setup with test suite
git clone https://github.com/tarikra1/darija-word-aligner.git
cd darija-word-aligner
pip install -e ".[dev]"
```

Optional runtime extras (when applicable):

```bash
pip install "darija-word-aligner[gpu]"
```

---

## Quick Start

### Command-Line Interface (`darija-align`)

```bash
# Inspect version and structured package diagnostics
darija-align --version
darija-align --info-json

# 1. Generate local verbatim code-switched transcript JSON
darija-align transcribe interview.mp4 --out-dir ./captions_work --latin-default fr

# 2. Run two-pass Arabic + French/English CTC acoustic word alignment
darija-align align ./captions_work/transcript.json --out ./captions_work/aligned

# 3. Validate an existing word-timing JSON for overlaps, unaligned tokens, or BiDi issues
darija-align audit ./captions_work/aligned/bdi_words.json --json
```

### Python API

```python
import darija_word_aligner

print(darija_word_aligner.__version__)
```

---

## Maintainer Workflow & OpenAI Codex Automation

This repository includes an explicit [`AGENTS.md`](AGENTS.md) operational contract designed for **OpenAI Codex** and automated maintainer workflows:

- **Automated Pull Request Verification:** Multi-version Python matrix (`3.10`, `3.11`, `3.12`) executes `pytest` on every push and pull request via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
- **Zero-Touch Tag & Release Publishing:** Merging a version bump into `main` triggers [`.github/workflows/release.yml`](.github/workflows/release.yml) to verify tests, create an annotated Git tag, and publish official GitHub Release notes.
- **Triage & Security Guardrails:** Contributors and Codex agents follow strict zero-PII, cross-platform path portability, and deterministic unit-test coverage rules documented in [`AGENTS.md`](AGENTS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## Running Tests

```bash
pytest
```

## License

Released under the [MIT License](LICENSE). Maintained by [@tarikra1](https://github.com/tarikra1).
