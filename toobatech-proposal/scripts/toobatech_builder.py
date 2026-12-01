# -*- coding: utf-8 -*-
"""Builder for the ToobaTech proposal template (Too-...-SOC-proposal family).

Usage: from toobatech_builder import Doc2; d = Doc2(meta); d.clear_body();
       build(d); d.finalize(); d.doc.save(path)
See references/formatting-rules.md for the API semantics.
"""
import copy, os, re
import docx
import docx.text.paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm

TPL = os.path.expanduser('~/Templates/docx/toobatech/proposal-template.docx')
TEXT_W = 8710
HFONT = 'B Nazanin'
BODY_SZ = 24
FONT = HFONT

FA = '۰۱۲۳۴۵۶۷۸۹'


def fa(n):
    return ''.join(FA[int(c)] if c.isdigit() else c for c in str(n))


def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn('w:' + k), str(v))
    return e


def rpr(bold=False, size=BODY_SZ, rtl=True, italic=False, color=None):
    r = el('w:rPr')
    r.append(el('w:rFonts', cs=HFONT, eastAsia='Calibri'))
    if bold:
        r.append(el('w:b')); r.append(el('w:bCs'))
    if italic:
        r.append(el('w:i')); r.append(el('w:iCs'))
    if color:
        r.append(el('w:color', val=color))
    r.append(el('w:sz', val=size)); r.append(el('w:szCs', val=size))
    if rtl:
        r.append(el('w:rtl', val='true'))
    return r


def run(text, bold=False, size=BODY_SZ, rtl=True, italic=False, color=None):
    r = el('w:r')
    r.append(rpr(bold, size, rtl, italic, color))
    t = el('w:t')
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    t.text = text
    r.append(t)
    return r


def _p(text, style='Normal', size=BODY_SZ, bold=False, align=None, before=None,
       after=None, line=None, start=None, hanging=None, first=None, keep=False,
       page_break=False, tabs=None, color=None, italic=False):
    p = el('w:p')
    pPr = el('w:pPr')
    pPr.append(el('w:pStyle', val=style))
    if keep:
        pPr.append(el('w:keepNext', val='true'))
    if page_break:
        pPr.append(el('w:pageBreakBefore', val='true'))
    if tabs:
        t = el('w:tabs')
        for val, pos, lead in tabs:
            t.append(el('w:tab', val=val, pos=pos, leader=lead))
        pPr.append(t)
    pPr.append(el('w:bidi', val='1'))
    sp = el('w:spacing', lineRule='auto')
    sp.set(qn('w:line'), str(line or 276))
    if before is not None:
        sp.set(qn('w:before'), str(before))
    if after is not None:
        sp.set(qn('w:after'), str(after))
    pPr.append(sp)
    ind = el('w:ind')
    ch = False
    for k, v in (('start', start), ('hanging', hanging), ('firstLine', first)):
        if v is not None:
            ind.set(qn('w:' + k), str(v)); ch = True
    if ch:
        pPr.append(ind)
    if align:
        pPr.append(el('w:jc', val=align))
    pPr.append(rpr(bold, size, True, italic, color))
    p.append(pPr)
    if text:
        p.append(run(text, bold=bold, size=size, italic=italic, color=color))
    return p


class Doc2:
    def __init__(self, meta):
        self.meta = meta
        self.doc = docx.Document(TPL)
        self.fig_no = 0
        self.tbl_no = 0
        self._numbered = []

    # ---------------------------------------------------------------- front
    def clear_body(self):
        body = self.doc.element.body
        ch = list(body.iterchildren())
        sdt = next(i for i, e in enumerate(ch) if e.tag == qn('w:sdt'))
        keep_break = None
        if sdt + 1 < len(ch):
            nxt = ch[sdt + 1]
            if nxt.tag == qn('w:p'):
                pPr = nxt.find(qn('w:pPr'))
                if pPr is not None and pPr.find(qn('w:sectPr')) is not None:
                    keep_break = nxt
        for e in ch[sdt + 1:]:
            if e.tag == qn('w:sectPr') or e is keep_break:
                continue
            body.remove(e)
        self.body = body
        self.sdt = ch[sdt]

    def append(self, elem):
        if isinstance(elem, list):
            for e in elem:
                self.body.insert(len(self.body) - 1, e)
        else:
            self.body.insert(len(self.body) - 1, elem)

    def fill_front(self):
        meta = self.meta
        # cover titles
        allp = [docx.text.paragraph.Paragraph(p, self.doc._body)
                for p in self.doc.element.body.iter(qn('w:p'))]
        for p in allp:
            txt = p.text.strip()
            if 'راهکار پیشنهادی' in txt or txt == 'راهکار پیشنهادی پروژه SOC':
                self._replace_para(p, meta['title'])
            elif 'طراحی و پیاده' in txt:
                self._replace_para(p, meta['subtitle'])
        # cover meta cell (dotted fields)
        cover = self.doc.tables[0]
        cell = cover.rows[4].cells[0]
        tc = cell._tc
        for p in list(tc.findall(qn('w:p'))):
            tc.remove(p)
        p0 = el('w:p')
        lines = [('شمارة سند', meta['doc_no']), ('تاریخ نگارش', meta['date']),
                 ('شمارة نگارش', meta['version']), ('کارفرما', meta['client']),
                 ('مجری', 'شرکت تحلیل افزار طوبی تک')]
        for label, val in lines:
            p = el('w:p')
            tc.append(p)
            pPr = el('w:pPr')
            pPr.append(el('w:pStyle', val='Normal'))
            tt = el('w:tabs')
            tt.append(el('w:tab', val='right', pos=str(TEXT_W), leader='dot'))
            pPr.append(tt)
            pPr.append(el('w:bidi', val='1'))
            pPr.append(el('w:spacing', lineRule='auto', line='240', before='0', after='0'))
            pPr.append(el('w:ind', start='0', end='0'))
            pPr.append(el('w:jc', val='both'))
            p.append(pPr)
            p.append(run(label + '\t', size=22))
            p.append(run(val, size=22))
            p.append(run('\t', size=22))
        # حق طبع
        for p in [docx.text.paragraph.Paragraph(x, self.doc._body) for x in self.doc.element.body.iter(qn('w:p'))]:
            if p.text.startswith('اين سند توسط شرکت تحليل افزار'):
                new = _p('', after='120', line='312')
                new.append(run('اين سند توسط شرکت تحليل افزار طوبي تک، در راستاي ', size=BODY_SZ))
                new.append(run('«' + meta['title'] + '»', size=BODY_SZ, bold=True))
                new.append(run(' براي ارايه به ', size=BODY_SZ))
                new.append(run('«' + meta['client'] + '»', size=BODY_SZ, bold=True))
                new.append(run(' تهيه گرديده است. کلية حقوق اين مستند متعلق به شرکت تحليل‌افزار طوبيتک بوده و هرگونه نسخه‌برداري از آن اعم از كپي، نسخه‌برداري الكترونيكي و يا ترجمه تمام يا بخشي از آن منوط به كسب اجازه از صاحب اثر مي‌باشد.', size=BODY_SZ))
                p._p.addnext(new)
                p._p.getparent().remove(p._p)
                break
        # شناسنامه
        sm = None
        for t in self.doc.tables:
            try:
                if t.rows[0].cells[0].text.strip().startswith('عنوان پروژه'):
                    sm = t; break
            except Exception:
                pass
        if sm is not None:
            vals = [meta['title'], meta['subtitle'], meta['doc_no'], meta['client'],
                    'شرکت تحلیل افزار طوبی تک']
            for i, v in enumerate(vals[:len(sm.rows)]):
                self._set_cell(sm.rows[i].cells[1], v, size=22, bold=False, align='right')
        # تاریخچه نگارش
        hist = None
        for t in self.doc.tables:
            if t.rows and len(t.rows[0].cells) == 7 and 'نگارش' in t.rows[0].cells[1].text:
                hist = t; break
        if hist is not None:
            for c in hist.rows[0].cells:
                for p in c.paragraphs:
                    for r in p.runs:
                        for a, b in (('أ', 'ا'), ('إ', 'ا'), ('ؤ', 'و'), ('ئ', 'ی')):
                            r.text = r.text.replace(a, b)
            trs = hist._tbl.findall(qn('w:tr'))
            for extra in trs[2:]:
                hist._tbl.remove(extra)
            row = hist.rows[1].cells
            self._set_cell(row[1], meta['version'], size=18)
            self._set_cell(row[2], 'محسن قنبری', size=18)
            self._set_cell(row[3], meta['date'], size=18)
            self._set_cell(row[4], '', size=18)
            self._set_cell(row[5], '', size=18)
            self._set_cell(row[6], str(meta.get('pages', '')), size=18)
        # headers
        for sec in self.doc.sections[1:]:
            for hp in (sec.header, sec.even_page_header):
                try:
                    for p in [docx.text.paragraph.Paragraph(x, self.doc._body) for x in hp._element.iter(qn('w:p'))]:
                        t = p.text.strip()
                        if 'راهکار پیشنهادی' in t:
                            self._replace_para(p, meta['title'])
                        elif 'طراحی و پیاده' in t:
                            self._replace_para(p, meta['subtitle'])
                except Exception:
                    pass

    def _replace_para(self, p, text):
        runs = list(p._p.iter(qn('w:r')))
        if not runs:
            return
        first = runs[0]
        for r in runs[1:]:
            if r.getparent() is not None:
                r.getparent().remove(r)
        for t in first.findall(qn('w:t')):
            first.remove(t)
        t = el('w:t'); t.text = text
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        first.append(t)

    def _set_cell(self, cell, text, size=22, bold=False, align='center'):
        for p in cell._tc.findall(qn('w:p')):
            cell._tc.remove(p)
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(el('w:pStyle', val='Normal'))
        pPr.append(el('w:bidi', val='1'))
        pPr.append(el('w:spacing', lineRule='auto', line='240', before='20', after='20'))
        pPr.append(el('w:ind', start='0', end='0'))
        pPr.append(el('w:jc', val=align))
        pPr.append(rpr(bold, size))
        p.append(pPr)
        if text:
            p.append(run(text, bold=bold, size=size))
        cell._tc.append(p)

    # ---------------------------------------------------------------- body
    def _latin_refs(self, s):
        def rep(m):
            return m.group(1) + ' ' + str(int(m.group(2).translate(str.maketrans(FA, '0123456789'))))
        s = re.sub(r'(شکل|جدول)\s+([۰-۹]+)', rep, s)
        s = re.sub(r'(?<![\u200e])([۰-۹]+)(?=\s+[A-Za-z])', '\u200e\\1', s)
        return s

    def h(self, level, text):
        style = {1: 'Heading1', 2: 'Heading2', 3: 'Heading3'}[level]
        stack = getattr(self, '_stack', {1: 0, 2: 0, 3: 0})
        stack[level] += 1
        for k in range(level + 1, 4):
            stack[k] = 0
        self._stack = stack
        num = '.'.join(str(stack[i]) for i in range(1, level + 1))
        self._numbered.append((level, fa(num).replace('.', '-') if level > 1 else fa(num), text))
        size = {1: 28, 2: 24, 3: 22}[level]
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(el('w:pStyle', val=style))
        pPr.append(el('w:spacing', before='240' if level == 1 else '180', after='60'))
        pPr.append(rpr(True, size))
        p.append(pPr)
        p.append(run(text, bold=True, size=size))
        self.append(p)

    def p(self, text, **kw):
        kw.setdefault('after', '120')
        kw.setdefault('line', '312')
        self.append(_p(self._latin_refs(text), **kw))

    def bullets(self, items):
        for it in items:
            p = el('w:p')
            pPr = el('w:pPr')
            pPr.append(el('w:pStyle', val='ListParagraph'))
            pPr.append(el('w:bidi', val='1'))
            pPr.append(el('w:spacing', lineRule='auto', line='276', before='0', after='60'))
            pPr.append(el('w:ind', start='720', hanging='380'))
            pPr.append(el('w:jc', val='both'))
            pPr.append(rpr(False, BODY_SZ))
            p.append(pPr)
            p.append(run('•  ', size=BODY_SZ))
            p.append(run(self._latin_refs(it), size=BODY_SZ))
            self.append(p)

    def table(self, headers, rows, widths, caption=None, size=20, header_size=20,
              aligns=None, first_col_bold=False, zebra=None, note=None, keep=True,
              header_fill='F2F2F2', newpage=False, ltr_cols=None):
        frag = []
        if newpage:
            pb = _p('', after='0')
            r = el('w:r'); r.append(el('w:br', type='page')); pb.append(r)
            frag.append(pb)
        if caption:
            self.tbl_no += 1
            frag.append(_p(f'جدول {self.tbl_no}: {caption}', style='Caption', bold=False, italic=True,
                           size=20, align='center', before='100', after='40', keep=True, color='595959'))
        tbl = el('w:tbl')
        tblPr = el('w:tblPr')
        tblPr.append(el('w:bidiVisual', val='true'))
        tblPr.append(el('w:tblW', w=TEXT_W, type='dxa'))
        tblPr.append(el('w:jc', val='center'))
        tblPr.append(el('w:tblInd', w='0', type='dxa'))
        tblPr.append(el('w:tblLayout', type='fixed'))
        cm = el('w:tblCellMar')
        for side, w in (('top', 30), ('start', 70), ('bottom', 30), ('end', 70)):
            cm.append(el('w:' + side, w=w, type='dxa'))
        tblPr.append(cm)
        tbl.append(tblPr)
        grid = el('w:tblGrid')
        for w in widths:
            grid.append(el('w:gridCol', w=w))
        tbl.append(grid)
        aligns = aligns or ['center'] * len(headers)
        tr = el('w:tr')
        trPr = el('w:trPr'); trPr.append(el('w:tblHeader', val='true')); trPr.append(el('w:cantSplit', val='true'))
        tr.append(trPr)
        for i, h in enumerate(headers):
            tr.append(self._tc(widths[i], h, bold=True, size=header_size, align='center', fill=header_fill))
        tbl.append(tr)
        for ri, row in enumerate(rows):
            tr = el('w:tr')
            trPr = el('w:trPr'); trPr.append(el('w:cantSplit', val='true'))
            tr.append(trPr)
            for ci, val in enumerate(row):
                fill = zebra if (zebra and ri % 2 == 1) else None
                tr.append(self._tc(widths[ci], val, bold=(first_col_bold and ci == 0),
                                   size=size, align='center', fill=fill,
                                   ltr=bool(ltr_cols and ci in ltr_cols)))
            tbl.append(tr)
        if keep:
            self._keep_rows(tbl)
        frag.append(tbl)
        frag.append(_p('', size=8, after='80'))
        self.append(frag)

    def _keep_rows(self, tbl):
        trs = tbl.findall(qn('w:tr'))
        for tr in trs[:-1]:
            for tc in tr.findall(qn('w:tc')):
                for p in tc.findall(qn('w:p')):
                    pPr = p.find(qn('w:pPr'))
                    if pPr is not None and pPr.find(qn('w:keepNext')) is None:
                        pPr.insert(1, el('w:keepNext', val='true'))

    def _tc(self, width, value, bold=False, size=20, align='center', fill=None, ltr=False,
            vmerge=None, gspan=None):
        tc = el('w:tc')
        tcPr = el('w:tcPr')
        tcPr.append(el('w:tcW', w=width, type='dxa'))
        if gspan:
            tcPr.append(el('w:gridSpan', val=gspan))
        if vmerge == 'restart':
            tcPr.append(el('w:vMerge', val='restart'))
        elif vmerge == 'continue':
            tcPr.append(el('w:vMerge'))
        b = el('w:tcBorders')
        for side in ('top', 'start', 'bottom', 'end'):
            b.append(el('w:' + side, val='single', sz='4', space='0', color='000000'))
        tcPr.append(b)
        if fill:
            tcPr.append(el('w:shd', val='clear', color='auto', fill=fill))
        tcPr.append(el('w:vAlign', val='center'))
        tc.append(tcPr)
        if isinstance(value, str):
            value = self._latin_refs(value)
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(el('w:pStyle', val='Normal'))
        pPr.append(el('w:bidi', val='0' if ltr else '1'))
        pPr.append(el('w:spacing', lineRule='auto', line='240', before='0', after='0'))
        pPr.append(el('w:ind', start='0', end='0'))
        pPr.append(el('w:jc', val=align))
        pPr.append(rpr(bold, size, not ltr))
        p.append(pPr)
        if value:
            p.append(run(value, bold=bold, size=size, rtl=not ltr))
        tc.append(p)
        return tc

    def gantt(self, months, header, rows, caption=None, widths=None, note=None,
              newpage=False):
        n = len(months)
        if widths is None:
            left_w = 520
            label_w = 2900
            mw = (TEXT_W - label_w - left_w) // n
            widths = [left_w, label_w] + [mw] * n
        frag = []
        if newpage:
            pb = _p('', after='0')
            r = el('w:r'); r.append(el('w:br', type='page')); pb.append(r)
            frag.append(pb)
        if caption:
            self.tbl_no += 1
            frag.append(_p(f'جدول {self.tbl_no}: {caption}', style='Caption', bold=False, italic=True,
                           size=20, align='center', before='100', after='40', keep=True, color='595959'))
        tbl = el('w:tbl')
        tblPr = el('w:tblPr')
        tblPr.append(el('w:bidiVisual', val='true'))
        tblPr.append(el('w:tblW', w=sum(widths), type='dxa'))
        tblPr.append(el('w:jc', val='center'))
        tblPr.append(el('w:tblLayout', type='fixed'))
        cm = el('w:tblCellMar')
        for side, w in (('top', 20), ('start', 30), ('bottom', 20), ('end', 30)):
            cm.append(el('w:' + side, w=w, type='dxa'))
        tblPr.append(cm)
        tbl.append(tblPr)
        grid = el('w:tblGrid')
        for w in widths:
            grid.append(el('w:gridCol', w=w))
        tbl.append(grid)
        tr = el('w:tr')
        trPr = el('w:trPr'); trPr.append(el('w:tblHeader', val='true')); trPr.append(el('w:cantSplit', val='true'))
        tr.append(trPr)
        tr.append(self._tc(widths[0], 'کد', bold=True, size=16, fill='D9E2F3'))
        tr.append(self._tc(widths[1], header, bold=True, size=16, align='right', fill='D9E2F3'))
        for m in months:
            tr.append(self._tc(widths[2], m, bold=True, size=16, fill='D9E2F3'))
        tbl.append(tr)
        for row in rows:
            kind, label, start, end = row[0], row[1], row[2], row[3]
            extra = row[4] if len(row) > 4 else ''
            tr = el('w:tr')
            trPr = el('w:trPr'); trPr.append(el('w:cantSplit', val='true')); tr.append(trPr)
            if kind == 'phase':
                tr.append(self._tc(widths[0], extra, bold=True, size=16, fill='1F3864'))
                tr.append(self._tc(widths[1], label, bold=True, size=18, align='right', fill='1F3864'))
                for i in range(n):
                    tr.append(self._tc(widths[2 + i], '', size=16, fill='FFFFFF'))
            else:
                tr.append(self._tc(widths[0], extra, size=16))
                tr.append(self._tc(widths[1], label, size=18, align='right'))
                for i in range(n):
                    if kind == 'act' and start - 1 <= i < end:
                        tr.append(self._tc(widths[2 + i], '', fill='8EAADB'))
                    elif kind == 'mile' and i == start - 1:
                        tr.append(self._tc(widths[2 + i], '◆', fill='FFF2CC'))
                    else:
                        tr.append(self._tc(widths[2 + i], '', size=16))
            tbl.append(tr)
        self._keep_rows(tbl)
        frag.append(tbl)
        if note:
            frag.append(_p(note, size=18, before='40', after='120', color='595959', align='right'))
        frag.append(_p('', size=8, after='80'))
        self.append(frag)

    def fig(self, path, caption, width_cm=15.5):
        self.fig_no += 1
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(el('w:pStyle', val='Normal'))
        pPr.append(el('w:keepNext', val='true'))
        pPr.append(el('w:spacing', lineRule='auto', line='240', before='120', after='40'))
        pPr.append(el('w:ind', start='0', end='0'))
        pPr.append(el('w:jc', val='center'))
        p.append(pPr)
        self.append(p)
        par = docx.text.paragraph.Paragraph(p, self.doc._body)
        par.add_run().add_picture(path, width=Cm(width_cm))
        self.append(_p(f'شکل {self.fig_no}: {caption}', style='Caption', bold=False, italic=True,
                       size=20, align='center', before='30', after='160', color='595959'))

    def callout(self, text, title=None):
        tbl = el('w:tbl')
        tblPr = el('w:tblPr')
        tblPr.append(el('w:bidiVisual', val='true'))
        tblPr.append(el('w:tblW', w=TEXT_W, type='dxa'))
        tblPr.append(el('w:jc', val='center'))
        tblPr.append(el('w:tblLayout', type='fixed'))
        tbl.append(tblPr)
        grid = el('w:tblGrid'); grid.append(el('w:gridCol', w=TEXT_W)); tbl.append(grid)
        tr = el('w:tr'); tr.append(el('w:trPr'))
        tc = el('w:tc'); tr.append(tc)
        tcPr = el('w:tcPr')
        tcPr.append(el('w:tcW', w=TEXT_W, type='dxa'))
        tcPr.append(el('w:shd', val='clear', color='auto', fill='EEF3FA'))
        b = el('w:tcBorders')
        b.append(el('w:start', val='single', sz='24', space='0', color='1F3864'))
        for side in ('top', 'bottom', 'end'):
            b.append(el('w:' + side, val='single', sz='4', space='0', color='BFBFBF'))
        tcPr.append(b)
        tc.append(tcPr)
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(el('w:pStyle', val='Normal'))
        pPr.append(el('w:bidi', val='1'))
        pPr.append(el('w:spacing', lineRule='auto', line='276', before='80', after='80'))
        pPr.append(el('w:ind', start='120', end='120'))
        pPr.append(el('w:jc', val='both'))
        pPr.append(rpr(False, BODY_SZ))
        p.append(pPr)
        if title:
            p.append(run(title + ': ', bold=True, size=BODY_SZ, color='1F3864'))
        p.append(run(text, size=BODY_SZ))
        tc.append(p)
        tbl.append(tr)
        self.append(tbl)
        self.append(_p('', size=8, after='80'))

    # ---------------------------------------------------------------- toc
    def build_toc(self):
        sdt = self.sdt
        c = sdt.find(qn('w:sdtContent'))
        ps = c.findall(qn('w:p'))
        first = ps[0]
        proto_pPr = copy.deepcopy(ps[1].find(qn('w:pPr'))) if len(ps) > 1 else None
        for p in ps[1:]:
            c.remove(p)
        for r in list(first.findall(qn('w:r'))):
            if r.find(qn('w:fldChar')) is None and r.find(qn('w:instrText')) is None:
                first.remove(r)
        for h in first.findall(qn('w:hyperlink')):
            first.remove(h)

        def tabrun():
            r = el('w:r'); r.append(el('w:tab')); return r

        for (level, num, text) in self._numbered:
            page = self.meta.get('pages_map', {}).get(text, '')
            p = el('w:p')
            if proto_pPr is not None:
                pPr = copy.deepcopy(proto_pPr)
            else:
                pPr = el('w:pPr'); pPr.append(el('w:pStyle', val='TOC1'))
            st = pPr.find(qn('w:pStyle'))
            if st is not None:
                st.set(qn('w:val'), 'TOC1' if level == 1 else 'TOC2')
            p.append(pPr)
            size = 20 if level == 1 else 18
            p.append(run(num, bold=(level == 1), size=size))
            p.append(tabrun())
            p.append(run(text, bold=(level == 1), size=size))
            p.append(tabrun())
            p.append(run(str(page), size=size))
            c.append(p)
        endp = el('w:p')
        r = el('w:r'); r.append(el('w:fldChar', fldCharType='end'))
        endp.append(r)
        c.append(endp)

    def _spacify(self, root):
        pairs = [('تحليل', 'افزار'), ('تحلیل', 'افزار'), ('طوبي', 'تک'), ('طوبی', 'تک')]
        for p in root.iter(qn('w:p')):
            runs = []
            for r in p.iter(qn('w:r')):
                ts = r.findall(qn('w:t'))
                if ts:
                    runs.append((r, ts))
            prev_txt = ''
            for r, ts in runs:
                txt = ''.join(t.text or '' for t in ts)
                new = txt
                for a, b in (('تحليل\u200cافزار', 'تحليل افزار'), ('تحليلافزار', 'تحليل افزار'),
                             ('طوبي\u200cتک', 'طوبي تک'), ('طوبيتک', 'طوبي تک'),
                             ('تحلیل\u200cافزار', 'تحلیل افزار'), ('تحلیلافزار', 'تحلیل افزار'),
                             ('طوبی\u200cتک', 'طوبی تک'), ('طوبیتک', 'طوبی تک')):
                    new = new.replace(a, b)
                if any(prev_txt.rstrip().endswith(a) and txt.lstrip().startswith(b) for a, b in pairs):
                    new = '\u00a0' + new.lstrip()
                if new != txt:
                    ts[0].text = new
                    for t in ts[1:]:
                        t.text = ''
                if new.strip():
                    prev_txt = new

    def _portrait_sect(self, keep_pg=False):
        body = self.doc.element.body
        final = body.findall(qn('w:sectPr'))[-1]
        s = copy.deepcopy(final)
        pg = s.find(qn('w:pgNumType'))
        if pg is not None and not keep_pg:
            s.remove(pg)
        return s

    def begin_landscape(self):
        s = self._portrait_sect(keep_pg=True)
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(s)
        p.append(pPr)
        self.append(p)

    def end_landscape(self):
        s = self._portrait_sect()
        pgSz = s.find(qn('w:pgSz'))
        for k in ('w', 'h', 'orient'):
            if pgSz.get(qn('w:' + k)) is not None:
                del pgSz.attrib[qn('w:' + k)]
        pgSz.set(qn('w:w'), '16838')
        pgSz.set(qn('w:h'), '11906')
        pgSz.set(qn('w:orient'), 'landscape')
        body = self.doc.element.body
        final = body.findall(qn('w:sectPr'))[-1]
        pg = final.find(qn('w:pgNumType'))
        if pg is not None:
            final.remove(pg)
        p = el('w:p')
        pPr = el('w:pPr')
        pPr.append(s)
        p.append(pPr)
        self.append(p)

    def wbs(self, months, rows, caption=None, note=None, outputs=None, newpage=True):
        """rows: (code, title, output, start, end) in months (1-based)."""
        n = len(months)
        code_w, phase_w, out_w = 620, 3200, 4300
        mw = (13719 - code_w - phase_w - out_w) // n
        widths = [code_w, phase_w, out_w] + [mw] * n
        frag = []
        if newpage:
            pb = _p('', after='0')
            r = el('w:r'); r.append(el('w:br', type='page')); pb.append(r)
            frag.append(pb)
        if caption:
            self.tbl_no += 1
            frag.append(_p(f'جدول {self.tbl_no}: {caption}', style='Caption', bold=False, italic=True,
                           size=20, align='center', before='60', after='40', keep=True, color='595959'))
        tbl = el('w:tbl')
        tblPr = el('w:tblPr')
        tblPr.append(el('w:bidiVisual', val='true'))
        tblPr.append(el('w:tblW', w=sum(widths), type='dxa'))
        tblPr.append(el('w:jc', val='center'))
        tblPr.append(el('w:tblLayout', type='fixed'))
        cm = el('w:tblCellMar')
        for side, w in (('top', 30), ('start', 60), ('bottom', 30), ('end', 60)):
            cm.append(el('w:' + side, w=w, type='dxa'))
        tblPr.append(cm)
        tbl.append(tblPr)
        grid = el('w:tblGrid')
        for w in widths:
            grid.append(el('w:gridCol', w=w))
        tbl.append(grid)
        tr = el('w:tr')
        trPr = el('w:trPr'); trPr.append(el('w:tblHeader', val='true')); trPr.append(el('w:cantSplit', val='true'))
        tr.append(trPr)
        tr.append(self._tc(widths[0], 'کد', bold=True, size=18, fill='D9E2F3'))
        tr.append(self._tc(widths[1], 'فاز', bold=True, size=18, fill='D9E2F3'))
        tr.append(self._tc(widths[2], 'خروجی فاز', bold=True, size=18, fill='D9E2F3', align='center'))
        for m in months:
            tr.append(self._tc(widths[3], m, bold=True, size=18, fill='D9E2F3'))
        tbl.append(tr)
        for (code, title, output, start, end) in rows:
            tr = el('w:tr')
            trPr = el('w:trPr'); trPr.append(el('w:cantSplit', val='true')); tr.append(trPr)
            tr.append(self._tc(widths[0], code, bold=True, size=18))
            tr.append(self._tc(widths[1], title, bold=True, size=18, align='right', fill='F2F5FA'))
            tr.append(self._tc(widths[2], output, size=17, align='right', fill='F2F5FA'))
            for i in range(n):
                if start - 1 <= i < end:
                    tr.append(self._tc(widths[3 + i], '', fill='8EAADB'))
                else:
                    tr.append(self._tc(widths[3 + i], '', size=16))
            tbl.append(tr)
        frag.append(tbl)
        if note:
            frag.append(_p(note, size=16, before='40', after='60', color='595959', align='right'))
        self.append(frag)

    def ops(self, months, phases, caption=None, note=None):
        """Operational plan table in the company standard layout.
        phases: [(no, title, [(action, start, end, result), ...]), ...] with month indexes."""
        n = len(months)
        code_w, phase_w, act_w, cost_w, time_w = 520, 2500, 3000, 820, 650
        fixed = code_w + phase_w + act_w + cost_w + time_w + 2400
        mw = min(900, max(300, (13719 - fixed) // n))
        res_w = 13719 - (code_w + phase_w + act_w + cost_w + time_w) - n * mw
        widths = [code_w, phase_w, act_w, cost_w, time_w, res_w] + [mw] * n
        frag = []
        if caption:
            self.tbl_no += 1
            frag.append(_p(f'جدول {self.tbl_no}: {caption}', style='Caption', bold=False, italic=True,
                           size=20, align='center', before='60', after='40', keep=True, color='595959'))
        tbl = el('w:tbl')
        tblPr = el('w:tblPr')
        tblPr.append(el('w:bidiVisual', val='true'))
        tblPr.append(el('w:tblW', w=sum(widths), type='dxa'))
        tblPr.append(el('w:jc', val='center'))
        tblPr.append(el('w:tblLayout', type='fixed'))
        cm = el('w:tblCellMar')
        for side, w in (('top', 10), ('start', 35), ('bottom', 10), ('end', 35)):
            cm.append(el('w:' + side, w=w, type='dxa'))
        tblPr.append(cm)
        tbl.append(tblPr)
        grid = el('w:tblGrid')
        for w in widths:
            grid.append(el('w:gridCol', w=w))
        tbl.append(grid)
        labels = ['ردیف', 'عنوان فاز', 'اقدام', 'هزینه (م.ر)', 'زمان (ماه)', 'نتیجه']
        # header row 1
        tr = el('w:tr')
        trPr = el('w:trPr'); trPr.append(el('w:tblHeader', val='true')); trPr.append(el('w:cantSplit', val='true'))
        trPr.append(el('w:trHeight', val='330', hRule='atLeast'))
        tr.append(trPr)
        for i, lab in enumerate(labels):
            tr.append(self._tc(widths[i], lab, bold=True, size=16, fill='E8E8E8', vmerge='restart'))
        tr.append(self._tc(sum(widths[6:]), 'ماه', bold=True, size=16, fill='E8E8E8', gspan=n))
        tbl.append(tr)
        # header row 2
        tr = el('w:tr')
        trPr = el('w:trPr'); trPr.append(el('w:tblHeader', val='true')); trPr.append(el('w:cantSplit', val='true'))
        trPr.append(el('w:trHeight', val='330', hRule='atLeast'))
        tr.append(trPr)
        for i in range(6):
            tr.append(self._tc(widths[i], '', fill='E8E8E8', vmerge='continue'))
        for m in months:
            tr.append(self._tc(widths[6], str(m), bold=True, size=15, fill='E8E8E8'))
        tbl.append(tr)
        total_months = 0
        for (no, title, actions) in phases:
            k = len(actions)
            for ai, (act, start, end, result) in enumerate(actions):
                total_months = max(total_months, end)
                tr = el('w:tr')
                trPr = el('w:trPr'); trPr.append(el('w:cantSplit', val='true'))
                trPr.append(el('w:trHeight', val='300', hRule='atLeast'))
                tr.append(trPr)
                vm = 'restart' if ai == 0 else 'continue'
                tr.append(self._tc(widths[0], str(no) if ai == 0 else '', size=16, vmerge=vm))
                tr.append(self._tc(widths[1], title if ai == 0 else '', size=15, vmerge=vm))
                tr.append(self._tc(widths[2], act, size=15))
                tr.append(self._tc(widths[3], '', size=15, vmerge=vm))
                tr.append(self._tc(widths[4], str(end - start + 1), size=15))
                tr.append(self._tc(widths[5], result, size=15))
                for i in range(n):
                    if start - 1 <= i < end:
                        tr.append(self._tc(widths[6], '', fill='3A7C22'))
                    else:
                        tr.append(self._tc(widths[6], '', size=14))
                tbl.append(tr)
        # total row
        tr = el('w:tr')
        trPr = el('w:trPr'); trPr.append(el('w:cantSplit', val='true'))
        tr.append(trPr)
        tr.append(self._tc(widths[0] + widths[1], 'مجموع', bold=True, size=16, gspan=2))
        tr.append(self._tc(widths[2], '', size=16))
        tr.append(self._tc(widths[3], '', size=16))
        tr.append(self._tc(widths[4], str(total_months), bold=True, size=16))
        tr.append(self._tc(widths[5], '', size=16))
        for m in months:
            tr.append(self._tc(widths[6], '', size=14))
        tbl.append(tr)
        self._keep_rows(tbl)
        frag.append(tbl)
        if note:
            frag.append(_p(note, size=16, before='40', after='60', color='595959', align='right'))
        self.append(frag)

    def finalize(self):
        self.fill_front()
        self.build_toc()
        self._spacify(self.doc.element.body)
        for sec in self.doc.sections:
            for hf in (sec.header, sec.footer, sec.even_page_header, sec.even_page_footer,
                       sec.first_page_header, sec.first_page_footer):
                try:
                    self._spacify(hf._element)
                except Exception:
                    pass
        cp = self.doc.core_properties
        cp.subject = self.meta['title']
        cp.title = self.meta['subtitle']
        cp.author = 'محسن قنبری'
        return self.doc
