from darija_word_aligner.v2_extensions import audit_alignment_quality, export_webvtt, get_dialect_aliases


def test_webvtt_and_audit():
    sample = [
        {"index": 1, "start": 0.10, "end": 0.45, "word": "هاد", "html": "هاد", "dir": "rtl"},
        {"index": 2, "start": 0.46, "end": 0.92, "word": "OpenAI", "html": '<bdi dir="ltr">OpenAI</bdi>', "dir": "ltr"},
    ]
    vtt = export_webvtt(sample)
    assert vtt.startswith("WEBVTT\n")
    assert "00:00:00.100 --> 00:00:00.450" in vtt
    assert '<bdi dir="ltr">OpenAI</bdi>' in vtt

    report = audit_alignment_quality(sample)
    assert report["clean"] is True
    assert report["ltr_isolated_words"] == 1
    assert get_dialect_aliases("tn")["2"] == "زوز"
