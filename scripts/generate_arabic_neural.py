"""Generate Arabic guides with SILMA TTS and a synthetic voice reference.

Install silma-tts and imageio-ffmpeg in a separate Python environment. Run
python scripts/generate_arabic_neural.py --output <staging-directory> [--site petra]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
import torch
from silma_tts.api import SilmaTTS

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'scripts/voices/clartts-synthetic-reference.wav'
REFERENCE_TEXT = 'تخيّل أنك تقترب من مدينة يصبح فيها الجبل نفسه مادة البناء.'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--site')
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    args = parser.parse_args()
    stories = json.loads((ROOT / 'assets/data/story_narratives.json').read_text(encoding='utf-8'))
    if args.site and args.site not in stories:
        parser.error('Unknown site')
    torch.set_num_threads(4)
    if args.device == 'cuda':
        # SILMA otherwise runs many batches concurrently, which can exhaust VRAM.
        import silma_tts.infer.utils_infer as inference
        inference.ThreadPoolExecutor = lambda: ThreadPoolExecutor(max_workers=1)
    model = SilmaTTS(device=args.device, enable_normalizer=False, force_tashkeel=False)
    args.output.mkdir(parents=True, exist_ok=True)
    for site, story in stories.items():
        if args.site and site != args.site:
            continue
        pieces = []
        rate = 24000
        for index, paragraph in enumerate(story['ar']):
            wav, rate, _ = model.infer(
                ref_file=str(REFERENCE), ref_text=REFERENCE_TEXT, gen_text=paragraph,
                force_tashkeel=False, normalize_numbers=False, speed=1.02, seed=1000 + index,
                progress=None,
            )
            pieces.extend([np.asarray(wav).reshape(-1), np.zeros(int(rate * .3), dtype=np.float32)])
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / 'story.wav'
            sf.write(wav_path, np.concatenate(pieces), rate)
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y',
                            '-i', str(wav_path), '-codec:a', 'libmp3lame', '-b:a', '96k',
                            str(args.output / (site + '.mp3'))], check=True)
        print('Generated', site, flush=True)


if __name__ == '__main__':
    main()
