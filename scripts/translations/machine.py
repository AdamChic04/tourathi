"""Translates assets/i18n/en.json with MADLAD-400 (Apache 2.0) on a computer
with 8 GB of memory: python3 machine.py <model folder> <code> [...]

A text is left out (null) when the result does not pass the checks below, and
the app then shows English."""
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

import ctranslate2
import sentencepiece

ROOT = Path(__file__).resolve().parents[2]
NUMBERS = ['17', '23', '38', '46', '59']
NO_SPACE = {'zh', 'ja', 'th', 'lo', 'km', 'my'}
TAGS = {'he': ['iw', 'he'], 'jv': ['jv', 'jw'], 'fil': ['fil', 'tl'], 'no': ['no', 'nb']}
SCRIPTS = {
    'LATIN': None, 'CYRILLIC': 'be bg kk ky mk mn ru sr tg tt uk', 'ARABIC': 'fa ps sd ug ur', 'HEBREW': 'he yi',
    'DEVANAGARI': 'hi mr ne', 'BENGALI': 'as bn', 'GREEK': 'el', 'ETHIOPIC': 'am', 'GUJARATI': 'gu', 'ARMENIAN': 'hy',
    'GEORGIAN': 'ka', 'KHMER': 'km', 'KANNADA': 'kn', 'HANGUL': 'ko', 'LAO': 'lo', 'MALAYALAM': 'ml', 'MYANMAR': 'my',
    'ORIYA': 'or', 'GURMUKHI': 'pa', 'SINHALA': 'si', 'TAMIL': 'ta', 'TELUGU': 'te', 'THAI': 'th', 'CJK': 'zh', 'JAPANESE': 'ja',
}


def script_of(lang):
    return next((s for s, l in SCRIPTS.items() if l and lang in l.split()), 'LATIN')


def share(text, script):
    letters = [c for c in text if c.isalpha()]
    names = {'JAPANESE': ('CJK', 'HIRAGANA', 'KATAKANA')}.get(script, (script,))
    return sum(any(n in unicodedata.name(c, '') for n in names) for c in letters) / max(1, len(letters))


def sentences(s):
    return re.split(r'(?<=[.!?;:])\s+(?=[A-Z“"{])', s)


def prepare(s):
    s = s.replace('jordan', 'Jordan')
    for i, n in enumerate(NUMBERS):
        s = s.replace('{%d}' % i, n)
    return s


def ok(source, out, lang):
    if not out.strip() or '<' in out or '\ufffd' in out or '⁇' in out:
        return False
    if len(source) > 12 and not .25 < len(out) / len(source) < 3.2:
        return False
    if len(source) <= 12 and len(out) > 60:
        return False
    words = out.split()
    if len(words) > 6 and max(map(words.count, words)) > max(6, len(words) * .34):
        return False
    if re.search(r'(.{3,}?)\1{3,}', out):
        return False
    if any(c in out for c in '{}[]|') and not any(c in source for c in '{}[]|'):
        return False
    if sorted(re.findall(r'\d+', source)) != sorted(re.findall(r'\d+', out)):
        return False
    s = script_of(lang)
    return out == source or share(out, s) >= (.9 if s == 'LATIN' else .45)


def digits(s):
    return ''.join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in s)


class Model:
    def __init__(self, folder):
        self.sp = sentencepiece.SentencePieceProcessor(str(Path(folder) / 'spiece.model'))
        self.mt = ctranslate2.Translator(str(folder), device='cpu', compute_type='auto', inter_threads=1)

    def tag(self, lang):
        for code in TAGS.get(lang, [lang]):
            piece = f'<2{code}>'
            if self.sp.piece_to_id(piece) != self.sp.unk_id():
                return piece
        return None

    def run(self, texts, tag):
        rows = [[tag, *self.sp.encode(x, out_type=str), '</s>'] for x in texts]
        got = self.mt.translate_batch(
            rows, batch_type='tokens', max_batch_size=1500, beam_size=2,
            repetition_penalty=1.05, max_decoding_length=220)
        return [self.sp.decode(r.hypotheses[0]).strip() for r in got]


def translate(model, en, lang):
    tag = model.tag(lang)
    parts, where = [], []
    for i, s in enumerate(en):
        shout = s.isupper() and len(s) > 3
        for p in sentences(prepare(s.capitalize() if shout else s)):
            parts.append(p)
            where.append(i)
    done = [digits(x) for x in model.run(parts, tag)]
    out = [[] for _ in en]
    bad = set()
    for i, p, d in zip(where, parts, done):
        if not ok(p, d, lang):
            bad.add(i)
        # The model sometimes adds or drops the full stop of a label.
        if not re.search(r'[.!?…]$', p):
            d = re.sub(r'[.。።।۔]+$', '', d)
        out[i].append(d)
    result = []
    for i, s in enumerate(en):
        t = ('' if lang in NO_SPACE else ' ').join(out[i])
        slots = sorted(set(re.findall(r'\{\d\}', s)))
        for k, n in enumerate(NUMBERS):
            if '{%d}' % k in slots and n not in s:
                t = re.sub(rf'(?<!\d){n}(?!\d)', '{%d}' % k, t)
        if sorted(re.findall(r'\{\d\}', s)) != sorted(re.findall(r'\{\d\}', t)):
            bad.add(i)
        if s.isupper() and len(s) > 3:
            t = t.upper()
        elif s[:1].isupper() and t[:1].islower():
            t = t[:1].upper() + t[1:]
        result.append(None if i in bad else t)
    return result


def chrf(a, b, n=4):
    a, b = a.lower().replace(' ', ''), b.lower().replace(' ', '')
    score = []
    for k in range(1, n + 1):
        x = [a[i:i + k] for i in range(len(a) - k + 1)]
        y = [b[i:i + k] for i in range(len(b) - k + 1)]
        if x and y:
            from collections import Counter
            same = sum((Counter(x) & Counter(y)).values())
            p, r = same / len(x), same / len(y)
            score.append(0 if not same else 5 * p * r / (4 * p + r))
    return sum(score) / max(1, len(score))


if __name__ == '__main__':
    model = Model(sys.argv[1])
    en = json.loads((ROOT / 'assets/i18n/en.json').read_text(encoding='utf-8'))
    for lang in sys.argv[2:]:
        start = time.time()
        if not model.tag(lang):
            print('NO_TAG', lang, flush=True)
            continue
        to = translate(model, en, lang)
        (ROOT / f'assets/i18n/{lang}.json').write_text(json.dumps(to, ensure_ascii=False, indent=0), encoding='utf-8')
        # Back into English: how much of the meaning came through?
        sample = [i for i, t in enumerate(to) if t and 25 < len(en[i]) < 160][::9][:110]
        back = model.run([prepare(to[i]) for i in sample], '<2en>')
        score = sum(chrf(b, prepare(en[i])) for i, b in zip(sample, back)) / max(1, len(sample))
        print(f'RESULT {lang} kept={sum(t is not None for t in to)}/{len(to)} back={score:.3f} seconds={time.time() - start:.0f}', flush=True)
        for i in sample[:6]:
            print('  ', en[i][:90], '=>', to[i][:110], flush=True)
