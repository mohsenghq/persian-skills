#!/usr/bin/env python3
"""Build ToobaTech proposal documents from content modules.

Usage:
    python build.py content_phase1.py [content_phase2.py ...] [--out DIR]

Each content module must expose:

    META = {
        'key': 'p1',                 # file name stem, e.g. p1
        'title': 'سامانه Agentic SOC',        # cover line 1 (core property Subject)
        'subtitle': 'فاز ۱: ...',              # cover line 2 (core property Title)
        'doc_title': 'فاز ۱: ...',            # شناسنامه / عنوان سند
        'doc_no': 'tt_soc_p1_14050910',
        'version': '1.0',
        'date': '10 آذر 1405',
        'client': 'شرکت ارتباطات سیار همراه اول',
    }
    def build(d): ...                # uses Doc2 API

The script writes <key>.docx and <key>.pdf to the output directory and
recomputes TOC page numbers until they are stable.
"""
import argparse
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toobatech_builder import Doc2  # noqa: E402


def load_module(path):
    name = 'content_' + re.sub(r'\W+', '_', os.path.splitext(os.path.basename(path))[0])
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, 'META') or not hasattr(mod, 'build'):
        raise SystemExit(f'{path}: missing META or build(d)')
    return mod


def spacify(x):
    """The company name is split across runs in the template; add a real space."""
    for a, b in (('تحليل\u200cافزار', 'تحليل افزار'), ('تحليل‌افزار', 'تحليل افزار'),
                 ('تحليلافزار', 'تحليل افزار'), ('طوبي\u200cتک', 'طوبي تک'),
                 ('طوبي‌تک', 'طوبي تک'), ('طوبيتک', 'طوبي تک'),
                 ('تحلیل\u200cافزار', 'تحلیل افزار'), ('تحلیل‌افزار', 'تحلیل افزار'),
                 ('تحلیلافزار', 'تحلیل افزار'), ('طوبی\u200cتک', 'طوبی تک'),
                 ('طوبی‌تک', 'طوبی تک'), ('طوبیتک', 'طوبی تک')):
        x = x.replace(a, b)
    return x


def fix_package(path, meta):
    """Rewrite header/footer parts: running titles, company name spacing."""
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith('word/header') and item.filename.endswith('.xml'):
                try:
                    x = data.decode('utf-8')
                    x = x.replace('راهکار پیشنهادی پروژه SOC', meta['title'])
                    x = x.replace('پروپوزال طراحی و پیاده‌سازی', meta['subtitle'])
                    data = spacify(x).encode('utf-8')
                except Exception:
                    pass
            elif (item.filename.startswith('word/') and item.filename.endswith('.xml')) or \
                    item.filename in ('docProps/core.xml', 'docProps/custom.xml', 'docProps/app.xml'):
                try:
                    data = spacify(data.decode('utf-8')).encode('utf-8')
                except Exception:
                    pass
            zout.writestr(item, data)
    shutil.move(tmp, path)


def read_pages(pdf):
    subprocess.run(['pdftohtml', '-xml', '-i', '-q', pdf, pdf + '.xml'],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import xml.etree.ElementTree as ET
    root = ET.parse(pdf + '.xml').getroot()
    sizes = {f.get('id'): float(f.get('size')) for f in root.iter('fontspec')}
    out = []
    for page in root.findall('page'):
        lines = {}
        for t in page.findall('text'):
            if sizes.get(t.get('font'), 0) < 17.5:
                continue
            top = int(round(float(t.get('top')) / 4.0))
            lines.setdefault(top, []).append((float(t.get('left')), ''.join(t.itertext())))
        texts = []
        for top in sorted(lines):
            runs = sorted(lines[top], key=lambda x: -x[0])
            texts.append(''.join(r[1] for r in runs)[::-1])
        out.append(texts)
    return out


ALEF = 'اآأإ'


def key(s):
    s = re.sub(r'[\u064b-\u065f\u202a-\u202e\u200b-\u200f]', '', s)
    s = s.replace('\u200c', '').replace('ي', 'ی').replace('ك', 'ک')
    for ch in ALEF:
        s = s.replace(ch, '')
    return re.sub(r'[^0-9A-Za-z\u0621-\u06cc]', '', s)


def compute_pages(pdf, d):
    """Map every heading to its printed body page by matching large-font lines."""
    pages = read_pages(pdf)
    import difflib
    pm = {}
    body_start = None
    pointer = 0
    for (level, num, text) in d._numbered:
        k = key(text)
        best, best_score = None, 0.0
        for i in range(pointer, len(pages)):
            for line in pages[i]:
                lk = key(line)
                if not lk or not k:
                    continue
                score = 1.0 if lk == k else difflib.SequenceMatcher(None, k, lk).ratio()
                if score > best_score:
                    best, best_score = i, score
            if best_score >= 0.82:
                break
        if best is None or best_score < 0.55:
            pm[text] = (pm[list(pm)[-1]] + 1) if pm else 1
            continue
        if body_start is None:
            body_start = best
        pm[text] = best - body_start + 1
        pointer = best
    return pm, len(pages)


def build_once(meta, mod, outdir, outname=None):
    outname = outname or (meta['key'] + '.docx')
    d = Doc2(meta)
    d.clear_body()
    mod.build(d)
    d.finalize()
    path = os.path.join(outdir, outname)
    d.doc.save(path)
    fix_package(path, meta)
    pdf = path.replace('.docx', '.pdf')
    if os.path.exists(pdf):
        os.remove(pdf)  # never trust a stale render
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', path, '--outdir', outdir],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    if not os.path.exists(pdf):
        raise RuntimeError('PDF conversion failed: ' + path)
    return d, path, pdf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('modules', nargs='+')
    ap.add_argument('--out', default='out')
    args = ap.parse_args()
    outdir = os.path.abspath(args.out)
    os.makedirs(outdir, exist_ok=True)
    for mpath in args.modules:
        mod = load_module(mpath)
        meta = dict(mod.META)
        used = {}
        total = 0
        for it in range(5):
            meta['pages_map'] = used
            d, path, pdf = build_once(meta, mod, outdir)
            pm, total = compute_pages(pdf, d)
            print(f'{meta["key"]}: pass {it} pages={total} changed={pm != used}')
            if pm == used:
                break
            used = pm
        meta['pages_map'] = used
        meta['pages'] = str(total)
        d, path, pdf = build_once(meta, mod, outdir)
        print('saved', path, 'and', pdf)


if __name__ == '__main__':
    main()
