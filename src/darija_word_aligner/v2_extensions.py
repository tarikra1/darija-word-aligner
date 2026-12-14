"""v0.2.0 Extensions: WebVTT exporter, alignment quality auditor, and Maghrebi dialect alias packs."""

from __future__ import annotations
from typing import Any

DIALECT_ALIAS_PACKS: dict[str, dict[str, str]] = {
    "ma": {"2": "جوج", "3": "تلاتة", "100%": "مية فالمية", "دابا": "دابا"},
    "dz": {"2": "زوج", "3": "تلاتة", "100%": "مية بالمية", "درك": "درك"},
    "tn": {"2": "زوز", "3": "ثلاثة", "100%": "مية في المية", "توا": "توا"},
}


def get_dialect_aliases(dialect: str = "ma", overrides: dict[str, str] | None = None) -> dict[str, str]:
    if dialect not in DIALECT_ALIAS_PACKS:
        raise ValueError(f"Unsupported dialect {dialect!r}; choose from {sorted(DIALECT_ALIAS_PACKS)}")
    merged = dict(DIALECT_ALIAS_PACKS[dialect])
    if overrides:
        merged.update(overrides)
    return merged


def format_webvtt_timestamp(seconds: float) -> str:
    ms = max(0, int(round(float(seconds) * 1000)))
    hh, rem = divmod(ms, 3600000)
    mm, rem = divmod(rem, 60000)
    ss, mmm = divmod(rem, 1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d}.{mmm:03d}"


def export_webvtt(bdi_words: list[dict[str, Any]]) -> str:
    lines = ["WEBVTT", ""]
    for idx, item in enumerate(bdi_words, 1):
        start = format_webvtt_timestamp(item["start"])
        end = format_webvtt_timestamp(item["end"])
        payload = item.get("html") or item["word"]
        lines.append(f"{idx}")
        lines.append(f"{start} --> {end}")
        lines.append(payload)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def audit_alignment_quality(bdi_words: list[dict[str, Any]]) -> dict[str, Any]:
    overlaps = 0
    zero_dur = 0
    ltr_tokens = 0
    for i, w in enumerate(bdi_words):
        s, e = float(w["start"]), float(w["end"])
        if e <= s:
            zero_dur += 1
        if i > 0 and s < float(bdi_words[i - 1]["end"]) - 1e-6:
            overlaps += 1
        if w.get("dir") == "ltr":
            ltr_tokens += 1
    return {
        "total_words": len(bdi_words),
        "ltr_isolated_words": ltr_tokens,
        "overlaps": overlaps,
        "zero_duration": zero_dur,
        "clean": overlaps == 0 and zero_dur == 0,
    }
