#!/usr/bin/env python3
"""Slide 'Kết quả theo từng lớp': thay số 30 epoch bằng 50 epoch và thay biểu đồ. Dùng: python3 sua_slide_50ep.py file.pptx"""
import os, sys
from pptx import Presentation
from pptx.util import Emu

HERE = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1]
prs = Presentation(path)
slide = next(s for s in prs.slides
             if any(sh.has_text_frame and sh.text_frame.text == 'Kết quả theo từng lớp' for sh in s.shapes))

new_text = {
    'Xe máy: mAP50-95 từ 0,326 lên 0,839 (bản 30 epoch)': 'Xe máy: mAP50-95 từ 0,326 lên 0,882',
    'Người: 0,542 (30 epoch) và 0,648 (50 epoch)': 'Người: mAP50-95 từ 0,046 lên 0,648',
}
for sh in slide.shapes:
    if sh.has_text_frame and sh.text_frame.text in new_text:
        p = sh.text_frame.paragraphs[0]
        p.runs[0].text = new_text[sh.text_frame.text]
        for r in p.runs[1:]:
            r.text = ''

# thay biểu đồ, căn giữa trong vùng ảnh cũ, giữ tỉ lệ
pic = next(sh for sh in slide.shapes if sh.shape_type == 13)
L, T, W, H = pic.left, pic.top, pic.width, pic.height
pic._element.getparent().remove(pic._element)
img = f'{HERE}/figs/c_models_left_50ep.png'
from PIL import Image
iw, ih = Image.open(img).size
scale = min(W / iw, H / ih)
w, h = int(iw * scale), int(ih * scale)
slide.shapes.add_picture(img, Emu(L + (W - w) // 2), Emu(T + (H - h) // 2), Emu(w), Emu(h))

prs.save(path)
print('ok')
