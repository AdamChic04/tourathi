# Languages

English and Arabic are written next to each other in the code. Every other
language is made from the English text.

- `lib/core/i18n/translate.dart` – `tr('Save')`, `tr('{0} places', [7])`
- `extract.py` – collects the English texts into `assets/i18n/en.json`
- `hand/<code>.json` – translations written for the app; they always win
- `machine.py` – fills the rest with TranslateGemma into `machine/<code>.json`
- `languages.txt` – code, own name, English name and direction
- `build.py` – makes `assets/i18n/<code>.json` and the list on the language page

After changing English texts:

    cd scripts/translations
    python3 extract.py
    pip install opencc-python-reimplemented && python3 build.py

A new text shows in English until it is translated. To correct a word, put the
English text and the right translation in `hand/<code>.json` and run `build.py`.

Not translated on purpose: names of places and restaurants, what people write,
the audio stories (English and Arabic voices), and the augmented reality pages.
