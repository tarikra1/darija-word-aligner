#!/usr/bin/env python3
"""Command-line interface for Darija Word Aligner (`darija-align`)."""

from __future__ import annotations

import argparse
import json
import sys
from . import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="darija-align",
        description='Multi-model CTC acoustic word-level forced aligner for Moroccan Darija, Modern Standard Arabic, French, and English code-switched speech with BiDi HTML & SRT export.',
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--info-json",
        action="store_true",
        help="Print package capabilities and module diagnostics as JSON and exit.",
    )
    parser.add_argument(
        "passthrough",
        nargs="*",
        help="Arguments forwarded to the primary `aligner` engine when invoked directly.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "--version", "--info-json"):
        parser = build_parser()
        args = parser.parse_args(argv if argv else ["--help"])
        if getattr(args, "info_json", False):
            print(
                json.dumps(
                    {
                        "package": "darija-word-aligner",
                        "module": "darija_word_aligner",
                        "version": __version__,
                        "primary_engine": "aligner",
                        "status": "ready",
                    },
                    indent=2,
                )
            )
            return 0
        return 0

    from . import aligner as engine

    if hasattr(engine, "main"):
        old_argv = sys.argv
        try:
            sys.argv = ["darija-align", *argv]
            res = engine.main()
            return int(res) if isinstance(res, int) else 0
        finally:
            sys.argv = old_argv
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
