"""Gently master Arabic guides. Run on raw SILMA recordings once.

Requires imageio-ffmpeg. Use separate input and output directories.
"""
import argparse
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg

FILTER = 'highpass=f=65,equalizer=f=3500:t=q:w=1:g=-2.5,lowpass=f=9500,atempo=1.05'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('Input and output directories must differ')
    args.output.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    for source in sorted(args.input.glob('*.mp3')):
        command = [ffmpeg, '-hide_banner', '-nostats', '-i', str(source)]
        measured = subprocess.run(command + ['-af', FILTER + ',loudnorm=I=-25.5:TP=-7:LRA=8:print_format=json',
                                             '-f', 'null', '-'], capture_output=True, text=True, check=True)
        stats = json.loads(measured.stderr[measured.stderr.rfind('{'):measured.stderr.rfind('}') + 1])
        loudness, peak = float(stats['input_i']), float(stats['input_tp'])
        gain = min(-25.5 - loudness, -7.0 - peak)
        subprocess.run(command + ['-y', '-loglevel', 'error', '-af', FILTER + f',volume={gain:.3f}dB',
                                  '-codec:a', 'libmp3lame', '-b:a', '128k', str(args.output / source.name)], check=True)
        print(source.name, f'{loudness:.1f} LUFS, gain {gain:.1f} dB', flush=True)


if __name__ == '__main__':
    main()
