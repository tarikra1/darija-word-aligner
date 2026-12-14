#!/usr/bin/env python3
"""0-Credit Local GPU/CPU Chunk Transcriber for Moroccan Darija + French + English.
Auto-binds NVIDIA CUDA DLLs when present and falls back cleanly to CPU int8 if CUDA runtime is absent."""
import argparse, json, os, subprocess, sys
from pathlib import Path

def bind_cuda_dlls():
    sp = Path(sys.executable).resolve().parents[1] / "Lib" / "site-packages" / "nvidia"
    if sp.exists():
        for bin_d in sp.glob("*/bin"):
            os.environ["PATH"] = str(bin_d) + os.pathsep + os.environ.get("PATH", "")
            if hasattr(os, "add_dll_directory"):
                try:
                    os.add_dll_directory(str(bin_d))
                except Exception:
                    pass

def extract_wav16k(src: Path, wav_out: Path):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(wav_out)], check=True)

def main():
    ap = argparse.ArgumentParser(description="Transcribe mixed Moroccan Darija/French/English locally via faster-whisper.")
    ap.add_argument("input_media", type=Path)
    ap.add_argument("--out-dir", type=Path, default=Path("./darija_work"))
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--latin-default", choices=["fr", "en"], default="fr")
    args = ap.parse_args()

    bind_cuda_dlls()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    wav_path = args.out_dir / "audio.wav"
    extract_wav16k(args.input_media, wav_path)

    from faster_whisper import WhisperModel
    prompt = "هاد الفيديو بالدارجة المغربية مخلطة مع الفرنسية والإنجليزية: واش، شنو، كيفاش، دابا، بزاف، مزيان، خاصك."
    used_dev = "cuda"
    try:
        wm = WhisperModel(args.model, device="cuda", compute_type="float16")
        segs_list = list(wm.transcribe(str(wav_path), language=None, initial_prompt=prompt, condition_on_previous_text=False, vad_filter=True)[0])
    except Exception:
        used_dev = "cpu"
        wm = WhisperModel(args.model, device="cpu", compute_type="int8")
        segs_list = list(wm.transcribe(str(wav_path), language=None, initial_prompt=prompt, condition_on_previous_text=False, vad_filter=True)[0])

    segments = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segs_list if s.text.strip()]
    payload = {
        "audio": "audio.wav",
        "provider": f"faster-whisper-{args.model}-{used_dev}",
        "latin_default": args.latin_default,
        "aliases": {},
        "segments": segments,
    }
    out_json = args.out_dir / "transcript.json"
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[darija-word-aligner] Wrote {len(segments)} segments ({used_dev}) -> {out_json}")

if __name__ == "__main__":
    main()
