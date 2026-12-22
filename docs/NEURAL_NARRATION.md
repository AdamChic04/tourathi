# Neural audio guides

The curated English stories use bundled MP3 recordings generated with Kokoro v1.0, voice `af_heart`, through kokoro-onnx. The recordings match `assets/data/story_narratives.json` and play offline. They are synthetic voices, not recordings of a particular person.

Kokoro model weights are distributed under Apache 2.0. See the [model card](https://huggingface.co/hexgrad/Kokoro-82M) and [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). The app bundles audio output only.

To regenerate, install `kokoro-onnx`, `soundfile`, and `imageio-ffmpeg` in a separate Python environment. Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the project's releases, then run

```powershell
python scripts/generate_narration.py --models <model-directory>
```

Use `--site petra` for a single guide. Review the pronunciation and compare each recording with the updated text before release.

Arabic guides use conversational Modern Standard Arabic with shorter phrases and natural pauses. SILMA TTS v1 generates the speech using a synthetic reference from Piper's clartts voice. The 14 MP3s are bundled in `assets/audio/story/ar/` and the on-screen Arabic transcripts match the scripts. The English and Arabic voices are distinct. Newly generated AI stories still use optional device speech.

To regenerate Arabic audio, install `silma-tts` and `imageio-ffmpeg` in a separate Python environment. The generator uses the bundled synthetic reference WAV, created with Piper's [clartts voice](https://huggingface.co/rhasspy/piper-voices/tree/main/ar/ar_JO/clartts/medium). SILMA downloads its model weights on first use. Run

```powershell
python scripts/generate_arabic_neural.py --output <staging-directory> --device cuda
```

Use `--device cpu` without a GPU and `--site petra` for a single guide. The generator disables automatic normalization and diacritization. The [SILMA model card](https://huggingface.co/silma-ai/silma-tts) lists Apache 2.0 weights. Review the reference dataset terms and pronunciation with an Arabic speaker before public release. Automated transcription checks can miss pronunciation issues.

Master raw Arabic recordings once with `python scripts/master_arabic_audio.py --input <raw-directory> --output <mastered-directory>`. This reduces loudness and upper-frequency sharpness and slightly tightens pacing. The player also has a volume control. Device volume still determines the listening level.

The clartts model card credits [CLARTTS](https://www.clartts.com/) and lists the dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution is included in the app's licenses.
