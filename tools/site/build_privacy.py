"""Writes site/privacy.html from the policy inside the app, so that the two never differ.

Run it after changing lib/features/account/privacy_policy_screen.dart. The app
stores ask for this page's web address."""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
code = (ROOT / 'lib/features/account/privacy_policy_screen.dart').read_text(encoding='utf-8')
mail = re.search(r"defaultValue: '([^']+@[^']+)'", code)[1]
block = code[code.index('static const sections'):]
block = block[:block.index('\n  ];')]
texts = [t.replace("\\'", "'") for t in re.findall(r"^      '((?:[^'\\]|\\.)*)',$", block, re.M)]
if not texts or len(texts) % 4:
    sys.exit(f'The policy could not be read: {len(texts)} texts')
rows = [texts[i:i + 4] for i in range(0, len(texts), 4)]
e = html.escape
part = lambda a, b: ''.join(f'<h2>{e(r[a])}</h2><p>{e(r[b])}</p>\n' for r in rows)
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TouRathi privacy policy</title>
<style>body{{font:17px/1.6 system-ui,sans-serif;max-width:720px;margin:0 auto;padding:24px;color:#22302a;background:#faf7ee}}h1{{color:#173c2f}}h2{{font-size:19px;margin:28px 0 4px}}p{{margin:0}}a{{color:#7a4a12}}[dir=rtl]{{margin-top:56px;border-top:2px solid #d9c99a}}</style>
</head><body>
<section><h1>TouRathi privacy policy</h1><p><a href="#ar">العربية</a></p>
{part(0, 1)}<h2>Contact</h2><p><a href="mailto:{mail}">{mail}</a></p></section>
<section id="ar" lang="ar" dir="rtl"><h1>سياسة الخصوصية في تراثي</h1>
{part(2, 3)}<h2>التواصل</h2><p><a href="mailto:{mail}" dir="ltr">{mail}</a></p></section>
</body></html>
'''
out = ROOT / 'site/privacy.html'
if '--check' in sys.argv:
    ok = out.exists() and out.read_text(encoding='utf-8') == page
    print('up to date' if ok else 'OUT OF DATE: run tools/site/build_privacy.py')
    sys.exit(not ok)
out.write_text(page, encoding='utf-8', newline='\n')
print(len(rows), 'sections')
