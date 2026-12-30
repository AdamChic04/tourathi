"""Translates assets/i18n/en.json with TranslateGemma running in llama-server:

    llama-server -m translategemma-12b-it.Q4_K_M.gguf -c 4096 --port 8089 &
    python3 machine.py <code> [...]

Texts that already have a translation written by hand (hand/<code>.json) are
skipped. A text is left out (null) when the result does not pass the checks
below, and the app then shows English."""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:8089/completion'
NUMBERS = ['17', '23', '38', '46', '59']
# Slots that hold a name or a sentence, where a number would change the text
# around it ("Welcome, 17" became "17 years old").
WORDS = ['ABC', 'XYZ']
NAMED = {
    'Photo: {0}': [0], 'Could not create the itinerary: {0}': [0], 'Could not save plan: {0}': [0],
    '“{0}” will be removed from this device.': [0], 'Could not delete plan: {0}': [0], 'Save failed: {0}': [0],
    'Entry to {0} for your group costs more than the money left for activities.': [0],
    'We sent a confirmation link to {0}. Open it, then return to TouRathi and sign in.': [0], 'Say: {0}': [0],
    'Hi {0}, I found you on TouRathi. I would like to book a meal on: ': [0],
    'Hi, I booked {0} for {1}, {2} guests.': [0], 'Welcome, {0}': [0], ' onto {0}': [0], 'Start on {0}': [0],
    'Hello, I found {0} on TouRathi. I would like to book or visit on: ': [0], 'Hi, I booked {0} on TouRathi.': [0],
    'Hi, I have a question about {0} on TouRathi.': [0], 'Redeem {0} points for {1}?': [1], 'Say hello to {0}': [0],
    'Sent to {0}.': [0], 'Block {0}': [0], 'Block {0}?': [0], 'commented: {0}': [0],
    'Replied to your story: {0}': [0], 'Reply to {0}…': [0],
    'Nearest ATM on the map: {0}, {1} away. Tap for directions.': [0],
}
NAMES = {r.split('|')[0]: r.split('|')[2]
         for r in (HERE / 'languages.txt').read_text(encoding='utf-8').splitlines() if r}
SCRIPTS = {
    'CYRILLIC': 'be bg kk ky mk mn ru tg tt uk', 'ARABIC': 'fa ps sd ug ur', 'HEBREW': 'he yi',
    'DEVANAGARI': 'hi mr ne', 'BENGALI': 'as bn', 'GREEK': 'el', 'ETHIOPIC': 'am', 'GUJARATI': 'gu', 'ARMENIAN': 'hy',
    'GEORGIAN': 'ka', 'KHMER': 'km', 'KANNADA': 'kn', 'HANGUL': 'ko', 'LAO': 'lo', 'MALAYALAM': 'ml', 'MYANMAR': 'my',
    'ORIYA': 'or', 'GURMUKHI': 'pa', 'SINHALA': 'si', 'TAMIL': 'ta', 'TELUGU': 'te', 'THAI': 'th', 'CJK': 'zh', 'JAPANESE': 'ja',
}


def script_of(lang):
    return next((s for s, l in SCRIPTS.items() if lang in l.split()), 'LATIN')


def share(text, script):
    letters = [c for c in text if c.isalpha()]
    names = {'JAPANESE': ('CJK', 'HIRAGANA', 'KATAKANA')}.get(script, (script,))
    return sum(any(n in unicodedata.name(c, '') for n in names) for c in letters) / max(1, len(letters))


def digits(s):
    return ''.join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in s)


def prepare(s):
    if s.isupper() and len(s) > 3:
        s = s.capitalize().replace('jordan', 'Jordan')
    for i in NAMED.get(s, []):
        s = s.replace('{%d}' % i, WORDS[i])
    for i, n in enumerate(NUMBERS):
        s = s.replace('{%d}' % i, n)
    return s.strip()


def ask(text, src, dst, room):
    a, b = NAMES[src], NAMES[dst]
    prompt = (
        f'<start_of_turn>user\nYou are a professional {a} ({src}) to {b} ({dst}) translator. Your goal is to '
        f'accurately convey the meaning and nuances of the original {a} text while adhering to {b} grammar, '
        f'vocabulary, and cultural sensitivities.\nProduce only the {b} translation, without any additional '
        f'explanations or commentary. Please translate the following {a} text into {b}:\n\n\n{text}<end_of_turn>\n'
        '<start_of_turn>model\n')
    body = json.dumps({'prompt': prompt, 'n_predict': room, 'temperature': 0, 'cache_prompt': True,
                       'stop': ['<end_of_turn>']}).encode()
    r = urllib.request.Request(URL, body, {'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=1800).read())['content'].strip()


ROMAN = {r: i for i, r in enumerate(
    'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI'.split(), 1)}


def numbers(s):
    s = re.sub(r'(?<=\d)[,.\u00a0\u202f ](?=\d{3}\b)', '', s)
    return Counter(int(x) for x in re.findall(r'\d+', s))


def same_numbers(source, out):
    """The same numbers, where a century may be written as "VI"."""
    a, b = numbers(source), numbers(out)
    if b - a:
        return False
    roman = Counter(ROMAN[x] for x in re.findall(r'[IVX]+', out) if x in ROMAN)
    return 'entur' in source and not (a - b) - roman or a == b


def one_alphabet(source, out, lang):
    """No letters of a third alphabet, and no word that changes alphabet
    halfway, such as the model's "جordan"."""
    mine = script_of(lang)
    names = {'JAPANESE': ('CJK', 'HIRAGANA', 'KATAKANA', 'FULLWIDTH')}.get(mine, (mine,))
    for c in out:
        if c.isalpha() and c not in source:
            n = unicodedata.name(c, '')
            if not n.startswith((*names, 'LATIN', 'IDEOGRAPHIC', 'MODIFIER', 'FEMININE', 'MASCULINE')):
                return False
    return mine == 'LATIN' or not re.search(r'[^\W\d_a-zA-Z\u00c0-\u024f][a-z]{2,}', out)


def ok(source, out, lang):
    if not out or '\ufffd' in out or '<' in out:
        return False
    if len(source) > 20 and not .22 < len(out) / len(source) < 3:
        return False
    if len(source) <= 20 and len(out) > 70:
        return False
    if source.count('\n') != out.count('\n') or re.search(r'(.{4,}?)\1{3,}', out):
        return False
    if any(c in out for c in '{}[]|*') and not any(c in source for c in '{}[]|*'):
        return False
    if not same_numbers(source, digits(out)):
        return False
    if not one_alphabet(source, out, lang):
        return False
    s = script_of(lang)
    # Names such as WhatsApp and Petra stay in Latin letters.
    return out == source or share(out, s) >= (.9 if s == 'LATIN' else .35)


def finish(s, t):
    """Puts the slots, capitals and outer spaces of the English back."""
    t = digits(t)
    for i in NAMED.get(s, []):
        t = t.replace(WORDS[i], '{%d}' % i)
    for k, n in enumerate(NUMBERS):
        if '{%d}' % k in s and n not in s:
            t = re.sub(rf'(?<!\d){n}(?!\d)', '{%d}' % k, t)
    if Counter(re.findall(r'\{\d\}', s)) != Counter(re.findall(r'\{\d\}', t)):
        return None
    if not re.search(r'[.!?…:]\s*$', s):
        t = re.sub(r'\s*[.。।۔։:：]+$', '', t)
    if s.isupper() and len(s) > 3:
        t = t.upper()
    elif s[:1].isupper() and t[:1].islower():
        t = t[:1].upper() + t[1:]
    return s[:len(s) - len(s.lstrip())] + t + s[len(s.rstrip()):]


def translate(en, lang, limit):
    done, start, last = {}, time.time(), 0
    batch = []

    def flush():
        nonlocal last
        if not batch:
            return
        src = [prepare(s) for s in batch]
        out = []
        if len(src) > 1:
            out = [x.strip() for x in ask('\n'.join(src), 'en', lang, 900).split('\n') if x.strip()]
        for i, s in enumerate(batch):
            t = out[i] if len(out) == len(src) else ''
            if not ok(src[i], t, lang):
                t = ask(src[i], 'en', lang, 60 + 3 * len(src[i]))
                if not ok(src[i], t, lang):
                    continue
            t = finish(s, t)
            if t:
                done[s] = t
        batch.clear()
        if time.time() - last > 300:
            last = time.time()
            print(f'{lang} {len(done)} {last - start:.0f}s', flush=True)

    for s in en:
        if time.time() - start > limit:
            break
        # Short labels next to each other come from one page and explain each other.
        if '\n' in s or len(s) > 160:
            flush()
            batch.append(s)
            flush()
            continue
        batch.append(s)
        if len(batch) == 12 or sum(map(len, batch)) > 700:
            flush()
    flush()
    return done


def chrf(a, b, n=4):
    a, b = a.lower().replace(' ', ''), b.lower().replace(' ', '')
    score = []
    for k in range(1, n + 1):
        x, y = Counter(a[i:i + k] for i in range(len(a) - k + 1)), Counter(b[i:i + k] for i in range(len(b) - k + 1))
        same = sum((x & y).values())
        if x and y:
            p, r = same / sum(x.values()), same / sum(y.values())
            score.append(5 * p * r / (4 * p + r) if same else 0)
    return sum(score) / max(1, len(score))


if __name__ == '__main__':
    en = json.loads((ROOT / 'assets/i18n/en.json').read_text(encoding='utf-8'))
    if os.environ.get('EVERY'):
        en = [s for i, s in enumerate(en) if i // 12 % int(os.environ['EVERY']) == 0]
    for lang in sys.argv[1:]:
        start = time.time()
        hand = HERE / f'hand/{lang}.json'
        known = json.loads(hand.read_text(encoding='utf-8')) if hand.exists() else {}
        before = HERE / f'machine/{lang}.json'
        if before.exists():
            old = json.loads(before.read_text(encoding='utf-8'))
            known |= {s: x for s, x in old.items()
                      if one_alphabet(s, x, lang) and (s not in NAMED or not os.environ.get('AGAIN'))}
        todo = [s for s in en if s not in known]
        got = translate(todo, lang, float(os.environ.get('LIMIT', 19000)))
        used = time.time() - start
        (HERE / f'machine-{lang}.json').write_text(json.dumps(got, ensure_ascii=False, indent=0), encoding='utf-8')
        # Back into English: how much of the meaning came through?
        sample = [] if os.environ.get('AGAIN') else [s for s in got if 30 < len(s) < 160][::7][:45]
        score = sum(chrf(ask(prepare(got[s]), lang, 'en', 200), prepare(s)) for s in sample) / max(1, len(sample))
        print(f'RESULT {lang} kept={len(got)}/{len(todo)} back={score:.3f} seconds={used:.0f}', flush=True)
        for s in list(got)[::max(1, len(got) // 14)]:
            print('  ', s[:100].replace('\n', '/'), '=>', got[s][:130].replace('\n', '/'), flush=True)
