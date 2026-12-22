"""Generate Arabic guides with Piper's Jordanian Kareem voice.

Install piper-tts and imageio-ffmpeg, then run
python scripts/generate_arabic_narration.py --model <path-to-voice.onnx> [--site petra]
The matching .onnx.json configuration must be beside the model.
"""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import imageio_ffmpeg
from piper_tts import PiperVoice

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--site')
    args = parser.parse_args()
    stories = json.loads((ROOT / 'assets/data/story_narratives.json').read_text(encoding='utf-8'))
    if args.site and args.site not in stories:
        parser.error('Unknown site')
    voice = PiperVoice.load(args.model)
    output = ROOT / 'assets/audio/story/ar'
    output.mkdir(parents=True, exist_ok=True)
    for site, story in stories.items():
        if args.site and site != args.site:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / 'story.wav'
            with wave.open(str(wav), 'wb') as stream:
                voice.synthesize_wav('\n'.join(story['ar']), stream)
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y',
                            '-i', str(wav), '-codec:a', 'libmp3lame', '-b:a', '96k',
                            str(output / (site + '.mp3'))], check=True)
        print('Generated', site, flush=True)


if __name__ == '__main__':
    main()
