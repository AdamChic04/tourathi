"""Generate bundled English story recordings with Kokoro ONNX.

Install kokoro-onnx, soundfile and imageio-ffmpeg in a separate environment.
Download the Kokoro v1.0 ONNX model and voices-v1.0.bin from kokoro-onnx releases.
Usage: python scripts/generate_narration.py --models <directory> [--site petra]
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[1]


class FloatSpeedSession:
    """Adapt ONNX exports whose speed input is float rather than integer."""
    def __init__(self, session, speed):
        self.session = session
        self.speed = speed

    def __getattr__(self, name):
        return getattr(self.session, name)

    def run(self, outputs, inputs, *args, **kwargs):
        if "speed" in inputs:
            inputs = {**inputs, "speed": np.asarray([self.speed], dtype=np.float32)}
        return self.session.run(outputs, inputs, *args, **kwargs)


def segments(paragraph):
    result, current = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+", paragraph.strip()):
        if current and len(current) + len(sentence) + 1 > 320:
            result.append(current)
            current = ""
        current = (current + " " + sentence).strip()
    if current:
        result.append(current)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--site")
    parser.add_argument("--voice", default="af_heart")
    args = parser.parse_args()
    stories = json.loads((ROOT / "assets/data/story_narratives.json").read_text(encoding="utf-8"))
    if args.site and args.site not in stories:
        parser.error("Unknown site")
    model = Kokoro(str(args.models / "kokoro-v1.0.onnx"), str(args.models / "voices-v1.0.bin"))
    if any(i.name == "speed" and i.type == "tensor(float)" for i in model.sess.get_inputs()):
        model.sess = FloatSpeedSession(model.sess, .95)
    output = ROOT / "assets/audio/story/en"
    output.mkdir(parents=True, exist_ok=True)
    for site, story in stories.items():
        if args.site and site != args.site:
            continue
        audio = []
        rate = 24000
        for paragraph in story["en"]:
            for segment in segments(paragraph):
                samples, rate = model.create(segment, voice=args.voice, speed=0.95, lang="en-us")
                audio.append(samples)
                audio.append(np.zeros(int(rate * 0.10), dtype=np.float32))
            audio.append(np.zeros(int(rate * 0.35), dtype=np.float32))
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "story.wav"
            sf.write(wav, np.concatenate(audio), rate)
            subprocess.run([
                imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(wav), "-codec:a", "libmp3lame", "-b:a", "96k",
                str(output / (site + ".mp3")),
            ], check=True)
        print("Generated", site, flush=True)


if __name__ == "__main__":
    main()
