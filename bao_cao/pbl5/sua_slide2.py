"""Rewrite slide 2 (Đặt vấn đề) of the submitted deck in place: drop the chart,
add fixed-camera limitations vs UAV, fix typos."""
import copy, sys
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

path = sys.argv[1]
prs = Presentation(path)
s = prs.slides[1]
sh = {x.name: x for x in s.shapes}
assert sh['TextBox 3'].text_frame.text == 'Đặt vấn đề'

NAVY, ORANGE, TEAL, CARD = '0F2433', 'F28C28', '1B8A8F', 'EEF3F6'
L, W = 548640, 11063880          # content left / width used by the deck

# remove chart and its background card
for n in ('Picture 7', 'Rectangle 6'):
    el = sh[n]._element; el.getparent().remove(el)

# intro line: reuse the bullet box, keep its first paragraph style
tb = sh['TextBox 5']
paras = tb.text_frame.paragraphs
for p in paras[1:]:
    p._p.getparent().remove(p._p)
tb.left, tb.top, tb.width = L - 60840, 1371600, W
paras[0].runs[0].text = ('Lưu lượng xe là chỉ số cơ bản của giao thông, '
                         'hiện chủ yếu được đo bằng camera cố định')
for r in paras[0].runs: r.font.size = Pt(20)
proto_p = copy.deepcopy(paras[0]._p)          # bullet paragraph template
proto_p.find(qn('a:pPr')).find(qn('a:spcAft'))[0].set('val', '1000')


def rect(x, y, w, h, color, shadow=True):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(color)
    r.line.fill.background()
    if not shadow:
        r.shadow.inherit = False
    return r


def text(x, y, w, h, lines, size, bold=False, color=NAVY, bullets=False):
    t = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = t.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(45720)
    body = tf._txBody
    for p in list(body.findall(qn('a:p'))):
        body.remove(p)
    for line in lines:
        if bullets:
            p = copy.deepcopy(proto_p)
            body.append(p)
            r = p.find(qn('a:r'))
            r.find(qn('a:t')).text = line
            r.find(qn('a:rPr')).set('sz', str(int(size * 100)))
        else:
            p = body.makeelement(qn('a:p'), {}); body.append(p)
            r = p.makeelement(qn('a:r'), {}); p.append(r)
            rp = r.makeelement(qn('a:rPr'), {'lang': 'vi-VN', 'sz': str(int(size * 100)),
                                             'b': '1' if bold else '0'})
            r.append(rp)
            fill = rp.makeelement(qn('a:solidFill'), {}); rp.append(fill)
            fill.append(fill.makeelement(qn('a:srgbClr'), {'val': color}))
            rp.append(rp.makeelement(qn('a:latin'), {'typeface': 'Calibri'}))
            tt = r.makeelement(qn('a:t'), {}); tt.text = line; r.append(tt)
    return t


GAP = 274320
CW = (W - GAP) // 2
Y0, H = 2148840, 3931920              # cards end at ~6.08M, above the Nhận xét line
HEAD = 502920

cards = [
    ('Hạn chế của camera giao thông cố định', ORANGE, [
        'Vị trí và góc nhìn cố định, chỉ bao quát một đoạn đường hoặc một nút giao',
        'Cần cột, nguồn điện và đường truyền; chi phí lắp đặt cao, khó di dời',
        'Đặt ở độ cao thấp nên xe lớn dễ che khuất các xe phía sau',
        'Không phục vụ kịp các điểm phát sinh: sự cố, sự kiện, đoạn đường thi công',
    ]),
    ('Hướng mở rộng: camera gắn trên UAV', TEAL, [
        'Bay đến vị trí cần quan sát, dễ đổi khu vực giám sát',
        'Không cần hạ tầng lắp đặt cố định',
        'Quan sát từ trên cao, giảm che khuất giữa các phương tiện',
        'Phù hợp giám sát tạm thời và khảo sát lưu lượng ngắn hạn',
    ]),
]
for i, (title, accent, items) in enumerate(cards):
    x = L + i * (CW + GAP)
    rect(x, Y0, CW, H, CARD)
    rect(x, Y0, CW, HEAD, accent, shadow=False)
    text(x + 137160, Y0 + 82296, CW - 274320, HEAD - 120000, [title], 19, bold=True, color='FFFFFF')
    text(x + 137160, Y0 + HEAD + 164592, CW - 274320, H - HEAD - 250000, items, 17, bullets=True)

# Nhận xét line + notes
cmt = sh['TextBox 8']
cmt.text_frame.paragraphs[0].runs[0].text = (
    'Nhận xét: UAV bổ sung cho camera cố định ở những vị trí và thời điểm cần quan sát linh hoạt; '
    'thời gian bay bị giới hạn bởi pin.')
for r in cmt.text_frame.paragraphs[0].runs[1:]:
    r.text = ''
if s.has_notes_slide:
    s.notes_slide.notes_text_frame.text = cmt.text_frame.text[len('Nhận xét: '):]

prs.save(path)
print('ok')
