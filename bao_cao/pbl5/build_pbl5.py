#!/usr/bin/env python3
"""Dựng bản cuối báo cáo PBL5 từ noi_dung_slide_nhap.md:
   - slide_pbl5_ban_cuoi.md : văn bản gọn, dễ copy vào công cụ tạo slide
   - slides_pbl5.pptx       : 60 slide có hình, ghi chú diễn giả
Chạy bằng python3 hệ thống:  python3 build_pbl5.py
"""
import os, re, sys
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(HERE, 'noi_dung_slide_nhap.md')
SW, SH = 13.333, 7.5
NAVY, ORANGE, TEAL, MUTED = '0F2433', 'F28C28', '1B8A8F', '5B6B78'
LIGHT, WHITE, PURPLE, BLUE = 'EEF3F6', 'FFFFFF', '6A4FB8', '1479B8'
TITLE_FONT, BODY_FONT = 'Cambria', 'Calibri'
PARTS = [(5, 'MỞ ĐẦU', ORANGE), (23, 'PHẦN 1 · DRONE TỰ BAY NHỜ PX4', TEAL), (41, 'PHẦN 2 · AI NHẬN DIỆN VÀ ĐẾM XE', PURPLE),
         (56, 'PHẦN 3 · TRẠM MẶT ĐẤT TRÊN TRÌNH DUYỆT', BLUE), (60, 'KẾT LUẬN', ORANGE)]


def rgb(h): return RGBColor.from_string(h)


def part_of(n):
    for last, label, col in PARTS:
        if n <= last: return label, col


# ---------------------------------------------------------------- đọc bản nháp
def parse():
    s = open(SRC, encoding='utf-8').read()
    out = []
    for b in re.split(r'\n### Slide ', s)[1:]:
        lines = b.split('\n'); head = lines[0]
        n, title = head.split('. ', 1)
        d = dict(n=int(n), title=title.strip(), bullets=[], say='', fig='', note='', path=None, ext=None)
        for l in lines[1:]:
            if l.startswith('- '): d['bullets'].append(l[2:].strip())
            elif l.startswith('Nhận xét:'): d['say'] = l[9:].strip()
            elif l.startswith('Hình:'): d['fig'] = l[5:].strip()
            elif l.startswith('Ghi chú:'): d['note'] = l[8:].strip()
        m = re.search(r'`([^`]+\.(?:png|jpg|jpeg))`', d['fig'])
        if m and os.path.exists(os.path.join(ROOT, m.group(1))): d['path'] = os.path.join(ROOT, m.group(1))
        elif m: sys.exit(f'Thiếu file hình ở slide {n}: {m.group(1)}')
        else: d['ext'] = re.sub(r'^\[NGOÀI\]\s*', '', d['fig'])
        out.append(d)
    return out


# ---------------------------------------------------------------- bố cục (dùng chung cho pptx và ảnh mô phỏng)
def fit(iw, ih, bx, by, bw, bh):
    r = min(bw / iw, bh / ih); w, h = iw * r, ih * r
    return bx + (bw - w) / 2, by + (bh - h) / 2, w, h


def layout(d):
    """Trả về danh sách phần tử: ('rect', x,y,w,h, fill, line) | ('text', x,y,w,h, runs..., size, ...) | ('img', path, x,y,w,h)."""
    n = d['n']; label, col = part_of(n); dark = n in (1, 60)
    els = []
    bg = NAVY if dark else WHITE
    els.append(('bg', bg))
    ink = WHITE if dark else NAVY
    els.append(('rect', 0, 0, SW, 0.34, col, None))
    els.append(('text', 0.6, 0.02, 9, 0.3, label, 11, True, WHITE, BODY_FONT, 'l', 'm'))
    tsize = 38 if dark else (26 if len(d['title']) > 56 else 30)
    ty, th = (0.9, 2.2) if dark else (0.5, 0.8 if len(d['title']) <= 56 else 1.1)
    els.append(('text', 0.6, ty, 6.1 if dark else 12.1, th, d['title'], tsize, True, ink, TITLE_FONT, 'l', 't'))
    els.append(('rect', 0.65, ty + th + 0.0, 1.2, 0.06, ORANGE, None))
    iw = ih = None
    if d['path']:
        with Image.open(d['path']) as im: iw, ih = im.size
    wide = d['path'] and iw / ih >= 2.1 and not dark
    top = ty + th + 0.22
    if wide:                                              # bố cục B: ba thẻ chữ phía trên, hình rộng phía dưới
        cw = 3.9
        for i, b in enumerate(d['bullets']):
            x = 0.6 + i * (cw + 0.2)
            els.append(('rect', x, top, cw, 1.15, LIGHT, None))
            els.append(('rect', x, top, 0.08, 1.15, ORANGE, None))
            els.append(('text', x + 0.2, top + 0.03, cw - 0.3, 1.09, b, 18, False, NAVY, BODY_FONT, 'l', 'm'))
        iy = top + 1.3
        x, y, w, h = fit(iw, ih, 0.6, iy, 12.1, 6.75 - iy)
        els.append(('img', d['path'], x, y, w, h))
    else:                                                 # bố cục A: chữ bên trái, hình bên phải
        tw = 5.0 if not dark else 5.6
        els.append(('bullets', 0.6, top + 0.1, tw, 6.6 - top, d['bullets'], 22 if not dark else 24, ink))
        bx, by, bw, bh = (6.1, top, 6.7, 6.7 - top) if not dark else (6.9, 0.7, 5.9, 5.9)
        els.append(('rect', bx, by, bw, bh, LIGHT if not dark else '16384B', None))
        if d['path']:
            x, y2, w, h = fit(iw, ih, bx + 0.1, by + 0.1, bw - 0.2, bh - 0.2)
            els.append(('img', d['path'], x, y2, w, h))
        else:
            els.append(('text', bx + 0.3, by + 0.3, bw - 0.6, bh - 0.6, 'Hình cần tìm: ' + (d['ext'] or ''), 18, False, MUTED, BODY_FONT, 'c', 'm'))
    if d['say']:
        say = d['say'] if n in (1, 60) else 'Nhận xét: ' + d['say']
        els.append(('text', 0.6, 6.78, 12.1, 0.4, say, 14, False, 'AFC4D0' if dark else MUTED, BODY_FONT, 'l', 'm', True))
    els.append(('text', 0.6, 7.18, 8, 0.28, 'PBL5 · UAV nhận diện và đếm xe giao thông', 9, False, 'AFC4D0' if dark else MUTED, BODY_FONT, 'l', 'm'))
    els.append(('text', 11.7, 7.18, 1.05, 0.28, f'{n} / 60', 9, False, 'AFC4D0' if dark else MUTED, BODY_FONT, 'r', 'm'))
    return els


# ---------------------------------------------------------------- pptx
def build_pptx(slides, path):
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
    for d in slides:
        s = prs.slides.add_slide(prs.slide_layouts[6])
        for e in layout(d):
            k = e[0]
            if k == 'bg':
                f = s.background.fill; f.solid(); f.fore_color.rgb = rgb(e[1])
            elif k == 'rect':
                _, x, y, w, h, fill, line = e
                sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
                sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill); sh.line.fill.background(); sh.shadow.inherit = False
            elif k == 'text':
                _, x, y, w, h, txt, size, bold, color, font, al, anc = e[:12]
                ital = len(e) > 12 and e[12]
                tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.02)
                tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE}[anc]
                p = tf.paragraphs[0]; p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[al]
                r = p.add_run(); r.text = txt; f = r.font; f.size = Pt(size); f.bold = bold; f.italic = bool(ital)
                f.name = font; f.color.rgb = rgb(color)
            elif k == 'bullets':
                _, x, y, w, h, items, size, color = e
                tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.05); tf.vertical_anchor = MSO_ANCHOR.TOP
                for i, it in enumerate(items):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.space_after = Pt(size * 0.9); p.line_spacing = 1.08
                    pPr = p._p.get_or_add_pPr(); pPr.set('marL', str(int(Inches(0.32)))); pPr.set('indent', str(-int(Inches(0.32))))
                    for tag, attrs in (('a:buClr', None), ('a:buSzPct', {'val': '75000'}), ('a:buFont', {'typeface': 'Arial'}), ('a:buChar', {'char': '■'})):
                        el = pPr.makeelement(qn(tag), attrs or {})
                        if tag == 'a:buClr':
                            c = el.makeelement(qn('a:srgbClr'), {'val': ORANGE}); el.append(c)
                        pPr.append(el)
                    r = p.add_run(); r.text = it; f = r.font; f.size = Pt(size); f.name = BODY_FONT; f.color.rgb = rgb(color)
            elif k == 'img':
                _, p_, x, y, w, h = e
                s.shapes.add_picture(p_, Inches(x), Inches(y), Inches(w), Inches(h))
        notes = s.notes_slide.notes_text_frame
        notes.text = '\n'.join(filter(None, [d['say'], ('Ghi chú: ' + d['note']) if d['note'] else '', 'Hình: ' + (os.path.relpath(d['path'], ROOT) if d['path'] else d['ext'])]))
    prs.save(path)


# ---------------------------------------------------------------- văn bản cuối
def build_text(slides, path):
    out = ['# PBL5: Drone đếm xe giao thông. Bản cuối 60 slide', '',
           'Mỗi slide: tiêu đề, 3 dòng nội dung, một dòng nhận xét, tên hình dùng.', '']
    last = None
    for d in slides:
        label, _ = part_of(d['n'])
        if label != last: out += ['=' * 60, label, '=' * 60, '']; last = label
        out += [f'SLIDE {d["n"]}', f'Tiêu đề: {d["title"]}'] + [f'- {b}' for b in d['bullets']]
        out += [f'Nhận xét: {d["say"]}', 'Hình: ' + (os.path.basename(d['path']) if d['path'] else 'cần tìm ngoài: ' + d['ext'])]
        if d['note']: out.append(f'Lưu ý: {d["note"]}')
        out.append('')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))


if __name__ == '__main__':
    slides = parse()
    assert len(slides) == 60, len(slides)
    build_text(slides, os.path.join(HERE, 'slide_pbl5_ban_cuoi.md'))
    build_pptx(slides, os.path.join(HERE, 'slides_pbl5.pptx'))
    print('slide:', len(slides))
