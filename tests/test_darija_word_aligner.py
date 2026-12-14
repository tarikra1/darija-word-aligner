import json
from darija_word_aligner import __version__
from darija_word_aligner.cli import main as cli_main


def test_cli_info_json(capsys):
    rc = cli_main(["--info-json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["package"] == "darija-word-aligner"
    assert payload["version"] == __version__

from pathlib import Path
from darija_word_aligner.aligner import DEFAULT_DARIJA_ALIASES, export_srt_and_bdi, script_lang


def test_script_lang_detection():
    assert script_lang("مزيان", "fr") == "ar"
    assert script_lang("commande", "fr") == "fr"
    assert script_lang("workflow", "en") == "en"
    assert script_lang("123", "fr") is None


def test_proclitic_merge_and_bidi_isolation(tmp_path: Path):
    words = [
        {"word": "فـ", "start": 0.10, "end": 0.22, "lang": "ar"},
        {"word": "المغرب", "start": 0.22, "end": 0.65, "lang": "ar"},
        {"word": "كنخدمو", "start": 0.66, "end": 1.10, "lang": "ar"},
        {"word": "OpenAI", "start": 1.05, "end": 1.55, "lang": "en"},
    ]
    export_srt_and_bdi(words, tmp_path)
    bdi = json.loads((tmp_path / "bdi_words.json").read_text(encoding="utf-8"))
    srt = (tmp_path / "captions_darija.srt").read_text(encoding="utf-8")
    assert bdi[0]["word"] == "فـالمغرب"
    assert bdi[0]["dir"] == "rtl"
    assert bdi[2]["html"] == '<bdi dir="ltr">OpenAI</bdi>'
    assert bdi[1]["end"] <= bdi[2]["start"]
    assert "00:00:00,100 --> 00:00:00,650" in srt
    assert DEFAULT_DARIJA_ALIASES["2"] == "جوج"
