#!/usr/bin/env python3
"""Bản trình bày 59 slide = 57 slide của slides_pbl5.pptx (giữ nguyên) + 2 slide mới (Onboard/Offboard) sau slide 15.
- đánh lại số trang 'N / 59'
- notes: giữ nguyên, thêm dấu ★ SLIDE CHÍNH ở các slide cần nói
Dùng: python3 tao_ban_trinh_bay.py [vào.pptx] [ra.pptx]"""
import copy, os, re, sys
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else f'{HERE}/slides_pbl5.pptx'
dst = sys.argv[2] if len(sys.argv) > 2 else f'{HERE}/slides_pbl5_trinh_bay.pptx'

NAVY, ORANGE, TEAL, CARD, MUTED = '0F2433', 'F28C28', '1B8A8F', 'EEF3F6', '5B6B78'
L, W = 548640, 11063880

# thứ tự slide (số theo bản 57 slide đã nộp); 'A', 'B' = slide mới
ORDER = list(range(1, 16)) + ['A', 'B'] + list(range(16, 58))   # giữ cả 57 slide, chèn 2 slide mới sau slide 15
KEY = {2, 4, 'A', 'B', 18, 21, 23, 29, 31, 36, 38, 45, 53, 55}

NOTES = {
    1: 'Kính chào thầy, nhóm em xin trình bày đề tài hệ thống UAV nhận diện và đếm phương tiện giao thông, gồm ba phần: điều khiển UAV, mô hình nhận diện và đếm xe, trạm mặt đất.',
    2: 'Hiện nay lưu lượng xe chủ yếu được đo bằng camera cố định. Camera này chỉ nhìn được một đoạn đường, lắp đặt tốn kém, dễ bị xe lớn che khuất và không kịp phục vụ các điểm phát sinh như sự cố hay công trình. Vì vậy nhóm mở rộng sang camera gắn trên UAV: bay đến nơi cần quan sát và nhìn từ trên cao. UAV bổ sung chứ không thay thế camera cố định, vì thời gian bay bị giới hạn bởi pin.',
    3: 'Giải pháp gồm UAV mang camera, YOLOv8 nhận diện, ByteTrack theo dõi để đếm, và dashboard trên trình duyệt để giám sát và điều khiển. Toàn bộ được kiểm chứng trong mô phỏng.',
    4: 'Kết quả chính: mAP50 tăng từ 0,402 lên 0,982; trong các xe hệ thống đếm thì 99,3% là đúng, nhưng mới bao phủ 78% số xe thật; độ trễ từ ảnh đến giao diện trung bình 116 ms.',
    7: 'PX4 là phần mềm điều khiển bay mã nguồn mở: nhóm chỉ đưa ra mục tiêu bay, PX4 lo phần điều khiển động cơ.',
    8: 'PX4 SITL và Gazebo cho phép thử nghiệm bay hoàn toàn trên máy tính, không cần phần cứng thật.',
    9: 'Thế giới mô phỏng là đoạn đường nhiều làn có khán đài, 16 xe lưu thông và người đi bộ.',
    11: 'Có hai luồng dữ liệu: lệnh bay đi qua MAVSDK, hình ảnh đi qua ROS 2. Tách riêng để ảnh dung lượng lớn không làm chậm lệnh điều khiển.',
    13: 'Thử cất cánh lên 12 m: UAV đạt 11,4 m sau 9,3 giây và dừng ổn định ở 11,6 m, không vọt lố.',
    'A': 'Hệ thống có hai mức điều khiển. Onboard là các thuật toán chạy trên PX4: bộ lọc EKF2 ước lượng vị trí, các vòng PID nhiều tầng điều khiển từ vị trí xuống tốc độ góc, cùng bộ thực thi mission và chế độ giữ vị trí. Offboard là lệnh từ máy tính mặt đất: gửi vận tốc theo hướng mũi UAV 20 lần mỗi giây. Thuật toán onboard nhóm dùng sẵn của PX4; phần nhóm xây dựng là lớp lệnh phía máy tính.',
    'B': 'Mỗi bước của nhiệm vụ đếm xe dùng một chế độ phù hợp. Bay đến điểm quan sát bằng Mission. Căn khung hình theo đoạn đường bằng Offboard. Khi đếm, UAV chuyển sang Hold để đứng yên, vì vùng đếm cố định trên ảnh; thử nghiệm giữ đúng 15,0 m trong 22 giây. Hạn chế hiện tại là chưa đếm được khi UAV đang bay.',
    17: 'Bay lộ trình hình vuông 4 điểm trong 46 giây, quỹ đạo thực tế bám sát kế hoạch.',
    18: 'Sau khi hết lộ trình, UAV không tự hạ cánh mà giữ vị trí ở 15 m để tiếp tục quan sát, chỉ hạ cánh khi có lệnh. Đây là điều kiện để đếm xe ổn định.',
    21: 'Nhóm cũng gặp sự cố: khi lộ trình cắt qua khán đài, UAV mất ổn định và rơi. Thử lại ở độ cao 35 m sự cố vẫn lặp lại. Nhóm chưa đo chiều cao công trình nên chưa kết luận chắc chắn nguyên nhân; hướng khắc phục là thêm vùng cấm bay.',
    23: 'Mô hình YOLOv8 gốc chỉ đạt mAP50 0,402, xe máy gần như bị bỏ sót, vì ảnh nhìn từ trên cao khác dữ liệu COCO.',
    25: 'Nhóm tự tạo dữ liệu trong Gazebo: đặt xe, người và camera ngẫu nhiên, nhãn được xuất tự động.',
    26: 'Tổng cộng 7.834 ảnh với hơn 34 nghìn đối tượng được gắn nhãn.',
    28: 'Chọn YOLOv8m vì cân bằng giữa độ chính xác và tốc độ, khoảng 32 ms mỗi ảnh trên GTX 1650.',
    29: 'Nhóm dùng transfer learning: khởi tạo từ trọng số COCO rồi huấn luyện thêm 50 epoch trên ảnh UAV. Nhờ vậy mAP50 tăng từ 0,402 lên 0,982.',
    31: 'Trên tập test 300 ảnh: mAP50 0,982, mAP50-95 0,876, precision 0,981, recall 0,947.',
    32: 'Theo từng lớp, xe máy tăng từ 0,326 lên 0,882; người vẫn là lớp khó nhất vì kích thước nhỏ trong ảnh.',
    34: 'So sánh trực quan: mô hình gốc bỏ sót nhiều, mô hình tinh chỉnh gần khớp với nhãn thật.',
    35: 'Để đếm, ByteTrack gán mã định danh cho từng xe qua các khung hình, tránh đếm trùng.',
    36: 'Một xe được đếm khi đi từ ngoài vào vùng đếm và được theo dõi ít nhất 3 khung hình. Lưu lượng tính bằng q = N / T, đồng thời có giá trị trong 60 giây gần nhất.',
    38: 'Đối chiếu với thực tế trong 120 giây: hệ thống đếm 136 xe trên 173 xe thật. Gần như không đếm sai, nhưng còn sót khoảng 22%.',
    39: 'Phần bị sót chủ yếu là xe máy, đếm được 47 trên 80; nhóm chưa tách được nguyên nhân do nhận diện hay do theo dõi.',
    40: 'Phần 3 là dashboard trên trình duyệt, gom camera, số liệu và điều khiển vào một giao diện.',
    42: 'Dữ liệu đi từ Gazebo qua ROS 2, backend chạy YOLO, rồi WebSocket đẩy lên trình duyệt.',
    45: 'Màn hình giám sát: camera có khung nhận diện ở giữa, các thẻ số liệu xe đã đếm, lưu lượng, độ cao, và danh sách đối tượng bên cạnh.',
    47: 'Thẻ số xe chia theo loại phương tiện, thẻ lưu lượng cập nhật mỗi giây.',
    48: 'Bảng điều khiển gồm Arm, cất cánh, hạ cánh, các nút di chuyển và nút giữ vị trí.',
    50: 'Lộ trình được lập trực tiếp trên ảnh bản đồ, giới hạn trong 200 m quanh điểm home.',
    52: 'Độ trễ từ ảnh đến giao diện trung bình 116 ms, phần lớn là thời gian suy luận YOLO.',
    53: 'Thử nghiệm tích hợp: lập lộ trình trên giao diện, UAV bay, camera nhận diện và đếm xe, rồi hạ cánh bằng nút trên giao diện. Ba phần chạy đồng thời.',
    54: 'Tóm lại, ba phần đều hoạt động và tích hợp được với nhau trong môi trường mô phỏng.',
    55: 'Hạn chế: chưa chặn được lộ trình cắt qua công trình, còn sót khoảng 22% số xe, và chưa thử nghiệm bay thật.',
    56: 'Hướng phát triển: vùng cấm bay trên bản đồ, tự sinh đường bay quét khu vực, và đếm xe khi UAV đang di chuyển.',
    57: 'Nhóm em xin cảm ơn thầy đã lắng nghe, kính mong thầy góp ý.',
}

# lời nói cho các slide chính (số theo bản 57 slide), ~30 giây mỗi slide
NOTES.update({
    2: 'Thưa thầy, lưu lượng xe là chỉ số cơ bản để đánh giá giao thông, và hiện nay chủ yếu được đo bằng camera cố định. Loại camera này có bốn hạn chế: chỉ nhìn được một đoạn đường hoặc một nút giao; lắp đặt cần cột, điện, đường truyền nên tốn kém và khó di dời; đặt thấp nên xe lớn dễ che khuất xe phía sau; và không kịp phục vụ những điểm phát sinh như sự cố hay công trình. Vì vậy nhóm em mở rộng sang camera gắn trên UAV, có thể bay đến nơi cần quan sát và nhìn từ trên cao. UAV bổ sung chứ không thay thế camera cố định, vì thời gian bay bị giới hạn bởi pin.',
    4: 'Đây là ba kết quả chính của đề tài. Về nhận diện, sau khi tinh chỉnh, mAP50 tăng từ 0,402 lên 0,982. Về đếm xe, trong số xe hệ thống đếm thì 99,3% là đúng, nhưng mới đếm được 78% số xe thực tế, tức là còn bỏ sót. Về giao diện, độ trễ từ lúc có ảnh đến lúc hiển thị trung bình 116 mili giây. Các số liệu này đo trên tập test 300 ảnh và 120 giây mô phỏng.',
    'A': 'Theo góp ý của thầy, nhóm làm rõ hai mức điều khiển. Mức onboard là các thuật toán chạy ngay trên bộ điều khiển PX4: bộ lọc EKF2 kết hợp IMU, GPS và khí áp để ước lượng vị trí và tư thế; các vòng PID nhiều tầng điều khiển từ vị trí, vận tốc, tư thế xuống tốc độ góc và động cơ; cùng bộ thực thi mission và chế độ giữ vị trí. Mức offboard là lệnh từ máy tính mặt đất: backend gửi vận tốc theo hướng mũi UAV, 20 lần mỗi giây. Thuật toán onboard nhóm dùng sẵn của PX4; phần nhóm xây dựng là lớp lệnh phía máy tính, như sơ đồ bên dưới.',
    'B': 'Hai mức này hỗ trợ bài toán giao thông như sau. Để bay đến điểm quan sát, nhóm dùng Mission, PX4 tự bay theo lộ trình, không phụ thuộc mạng. Để căn khung hình theo đoạn đường, người vận hành dùng Offboard: xoay cho thẳng hướng đường rồi tiến, lùi. Khi đếm xe, UAV chuyển sang Hold để đứng yên, vì vùng đếm cố định trên ảnh; thử nghiệm giữ đúng 15,0 m trong 22 giây. Khi cần đổi khu vực, chỉ cần tải lộ trình mới, không phải hạ cánh. Hạn chế hiện tại là chưa đếm được khi UAV đang bay.',
    18: 'Đây là kết quả quan trọng cho bài toán đếm xe. Sau khi bay hết lộ trình trong 27 giây, UAV không tự hạ cánh mà chuyển sang chế độ Hold, giữ độ cao 15,0 m trong 22 giây, và chỉ hạ cánh khi người vận hành ra lệnh. Vì vùng đếm cố định trên ảnh, UAV phải đứng yên như vậy thì việc đếm mới chính xác.',
    21: 'Nhóm em cũng gặp một sự cố. Khi lộ trình đi ngang qua khán đài, PX4 cảnh báo lệch tư thế và UAV rơi, độ cao giảm từ 15 m xuống dưới điểm xuất phát. Nhóm thử lại ở độ cao 35 m nhưng sự cố vẫn lặp lại. Nhóm nghi do va chạm với công trình, nhưng chưa đo chiều cao khán đài nên chưa kết luận chắc chắn. Hướng khắc phục là cho phép vẽ vùng cấm bay trên bản đồ.',
    23: 'Chuyển sang phần mô hình nhận diện. Khi dùng YOLOv8m gốc huấn luyện trên COCO, mAP50 chỉ đạt 0,402, và độ nhạy với xe máy chỉ 0,243, nghĩa là khoảng ba phần tư số xe máy bị bỏ sót. Nguyên nhân là ảnh COCO chủ yếu chụp ngang tầm mắt, còn ảnh từ UAV nhìn từ trên cao. Vì vậy nhóm cần tinh chỉnh mô hình trên dữ liệu nhìn từ UAV.',
    29: 'Nhóm dùng kỹ thuật transfer learning: thay vì huấn luyện từ đầu, nhóm khởi tạo từ trọng số đã học trên COCO, rồi huấn luyện thêm 50 epoch trên 6.371 ảnh nhìn từ UAV do nhóm tự tạo trong Gazebo. Mô hình giữ được các đặc trưng chung đã học, chỉ cần học thêm góc nhìn mới, nên cần ít dữ liệu và thời gian hơn.',
    31: 'Kết quả trên tập test 300 ảnh mà mô hình chưa từng thấy khi huấn luyện: mAP50 tăng từ 0,402 lên 0,982, mAP50-95 từ 0,323 lên 0,876. Precision đạt 0,981 và recall 0,947, tức là mô hình vừa ít báo nhầm vừa ít bỏ sót. Biểu đồ radar bên phải cho thấy cả bốn chỉ số đều cải thiện rõ rệt.',
    36: 'Để đếm, nhóm đặt một vùng đếm trên ảnh. Một xe chỉ được đếm khi nó đi từ ngoài vào trong vùng, và đã được ByteTrack theo dõi ít nhất 3 khung hình. Điều kiện 3 khung hình giúp loại bỏ những khung nhận diện nhiễu chỉ xuất hiện thoáng qua. Từ số xe đếm được, hệ thống tính lưu lượng q bằng N chia T.',
    38: 'Nhóm đối chiếu với số liệu thực tế từ mô phỏng trong 120 giây. Thực tế có 173 xe đi qua, hệ thống đếm được 136 xe. Độ chính xác 99,3% nghĩa là gần như không đếm sai, nhưng độ bao phủ 78% nghĩa là còn khoảng 22% số xe bị bỏ sót. Lưu lượng đo được là 68 xe mỗi phút, so với 86,4 xe mỗi phút trên thực tế.',
    45: 'Đây là màn hình giám sát chính của dashboard. Ở trung tâm là hình ảnh từ camera UAV, có khung nhận diện cho từng phương tiện. Các thẻ số liệu cho biết số xe đã đếm, lưu lượng và độ cao. Bên cạnh là danh sách các đối tượng đang được nhận diện. Người vận hành nắm được toàn bộ tình hình trên một màn hình.',
    53: 'Cuối cùng là thử nghiệm tích hợp toàn hệ thống. Người vận hành lập lộ trình trên giao diện, tải lên và bắt đầu. UAV tự bay, camera đồng thời nhận diện và đếm xe, kết quả hiển thị trực tiếp trên dashboard. Khi xong, UAV hạ cánh bằng nút trên giao diện. Bên trái là dashboard, bên phải là UAV trong Gazebo, hai bên chạy cùng lúc.',
    55: 'Hệ thống còn ba hạn chế chính. Thứ nhất, chưa chặn được lộ trình cắt qua công trình, như sự cố ở khán đài. Thứ hai, còn bỏ sót khoảng 22% phương tiện, chủ yếu là xe máy. Thứ ba, toàn bộ mới thử nghiệm trong mô phỏng, chưa bay thật. Đây cũng chính là các hướng nhóm sẽ phát triển tiếp theo.',
})

prs = Presentation(src)
assert len(prs.slides) == 57, len(prs.slides)
slides = list(prs.slides)
by_num = {i + 1: s for i, s in enumerate(slides)}
assert by_num[13].shapes.title is None or True
title_of = lambda s: next((sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.name == 'TextBox 3'), '')
assert title_of(by_num[13]) == 'Kết quả thử nghiệm cất cánh', title_of(by_num[13])
assert title_of(by_num[57]) == 'Xin chân thành cảm ơn'

# ---------- helpers for new slides ----------
proto_p = None
for sh in by_num[2].shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith('Vị trí và góc nhìn'):
        proto_p = copy.deepcopy(sh.text_frame.paragraphs[0]._p)
assert proto_p is not None


def new_slide_like(tpl, title, comment):
    s = prs.slides.add_slide(tpl.slide_layout)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    tree = s.shapes._spTree
    for sh in tpl.shapes:
        if sh.shape_type != 13 and (sh.top < 1300000 or sh.top > 6200000):   # header, title, underline, nhận xét, footer
            tree.append(copy.deepcopy(sh._element))
    for sh in s.shapes:
        if sh.has_text_frame and sh.name == 'TextBox 3':
            sh.text_frame.paragraphs[0].runs[0].text = title
        elif sh.has_text_frame and sh.text_frame.text.startswith('Nhận xét'):
            p = sh.text_frame.paragraphs[0]; p.runs[0].text = 'Nhận xét: ' + comment
            for r in p.runs[1:]: r.text = ''
    return s


def rect(s, x, y, w, h, color, shadow=True):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(x), Emu(y), Emu(w), Emu(h))
    r.fill.solid(); r.fill.fore_color.rgb = RGBColor.from_string(color)
    r.line.fill.background()
    if not shadow:
        r.shadow.inherit = False
    return r


def text(s, x, y, w, h, lines, size, bold=False, color=NAVY, bullets=False, middle=False):
    t = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = t.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(45720)
    if middle:
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    body = tf._txBody
    for p in list(body.findall(qn('a:p'))):
        body.remove(p)
    for line in lines:
        if bullets:
            p = copy.deepcopy(proto_p); body.append(p)
            r = p.find(qn('a:r')); r.find(qn('a:t')).text = line
            r.find(qn('a:rPr')).set('sz', str(int(size * 100)))
        else:
            p = body.makeelement(qn('a:p'), {}); body.append(p)
            r = p.makeelement(qn('a:r'), {}); p.append(r)
            rp = r.makeelement(qn('a:rPr'), {'lang': 'vi-VN', 'sz': str(int(size * 100)), 'b': '1' if bold else '0'})
            r.append(rp)
            f = rp.makeelement(qn('a:solidFill'), {}); rp.append(f)
            f.append(f.makeelement(qn('a:srgbClr'), {'val': color}))
            rp.append(rp.makeelement(qn('a:latin'), {'typeface': 'Calibri'}))
            tt = r.makeelement(qn('a:t'), {}); tt.text = line; r.append(tt)
    return t


tpl = by_num[13]

# ---------- slide A: hai mức điều khiển ----------
sA = new_slide_like(tpl, 'Hai mức điều khiển: Onboard và Offboard',
                    'Thuật toán onboard là của PX4; nhóm xây dựng lớp lệnh Offboard và Mission phía máy tính.')
GAP = 274320; CW = (W - GAP) // 2; Y0 = 1417320; H = 3154680; HEAD = 685800
cards = [
    ('Onboard: thuật toán chạy trên PX4', 'Bộ điều khiển bay, không phụ thuộc mạng', TEAL, [
        'EKF2 ước lượng vị trí, tư thế từ IMU, GPS, khí áp',
        'PID nhiều tầng: vị trí → vận tốc → tư thế → tốc độ góc → động cơ',
        'Thực thi Mission, giữ vị trí (Hold), hạ cánh',
        'Tự disarm nếu không cất cánh sau khi Arm',
    ]),
    ('Offboard: lệnh từ máy tính mặt đất', 'Backend gửi qua MAVSDK, cổng UDP 14540', ORANGE, [
        'Gửi vận tốc theo hướng mũi UAV: tiến, sang ngang, lên xuống, xoay',
        'Gửi liên tục 20 lần mỗi giây',
        'Tiến, lùi 2 m/s; xoay 30°/s',
        'Hết thời lượng lệnh, vận tốc về 0: UAV đứng yên',
    ]),
]
for i, (title, sub, accent, items) in enumerate(cards):
    x = L + i * (CW + GAP)
    rect(sA, x, Y0, CW, H, CARD)
    rect(sA, x, Y0, CW, HEAD, accent, shadow=False)
    text(sA, x + 137160, Y0 + 45720, CW - 274320, 380000, [title], 19, bold=True, color='FFFFFF')
    text(sA, x + 137160, Y0 + 370000, CW - 274320, 300000, [sub], 13, color='FFFFFF')
    text(sA, x + 137160, Y0 + HEAD + 137160, CW - 274320, H - HEAD - 200000, items, 16, bullets=True)

# dải luồng lệnh bên dưới hai thẻ
FY, FH = Y0 + H + 320040, 1005840
flow = [('Người vận hành', 'nút bấm, lộ trình trên dashboard', CARD, NAVY),
        ('Máy tính mặt đất', 'Offboard: vận tốc 20 lần/s\nMission: tải lộ trình', ORANGE, 'FFFFFF'),
        ('PX4 (onboard)', 'EKF2 + PID nhiều tầng\nMission, Hold', TEAL, 'FFFFFF'),
        ('4 động cơ', 'UAV bay và giữ vị trí', CARD, NAVY)]
AW = 365760
BW = (W - 3 * AW) // 4
for i, (head, sub, fill, fg) in enumerate(flow):
    x = L + i * (BW + AW)
    rect(sA, x, FY, BW, FH, fill)
    tb = text(sA, x + 45720, FY, BW - 91440, FH, [head] + sub.split('\n'), 13, color=fg, middle=True)
    for j, p in enumerate(tb.text_frame.paragraphs):
        p.alignment = 2
        if j == 0:
            p.runs[0].font.bold = True; p.runs[0].font.size = Pt(16)
    if i < 3:
        a = sA.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Emu(x + BW + 64008), Emu(FY + FH // 2 - 137160),
                                Emu(AW - 128016), Emu(274320))
        a.fill.solid(); a.fill.fore_color.rgb = RGBColor.from_string(MUTED); a.line.fill.background()
        a.shadow.inherit = False

# ---------- slide B: vai trò trong giám sát giao thông ----------
sB = new_slide_like(tpl, 'Vai trò của từng chế độ trong giám sát giao thông',
                    'Onboard giữ UAV bay ổn định, Offboard để chọn góc quan sát; chưa đếm được khi UAV đang bay.')
rows = [
    ('Bay đến điểm quan sát', 'Mission · onboard', TEAL,
     'PX4 tự bay theo lộ trình đã tải lên', 'Đo được: lộ trình vuông 46 s, 56 m'),
    ('Căn khung hình theo đoạn đường', 'Offboard', ORANGE,
     'Xoay cho thẳng hướng đường rồi tiến, lùi theo mũi UAV', 'Tiến, lùi 2 m/s; xoay 30°/s'),
    ('Đứng quan sát và đếm xe', 'Hold · onboard', TEAL,
     'Vùng đếm cố định trên ảnh nên camera phải đứng yên', 'Đo được: giữ 15,0 m trong 22 s'),
    ('Đổi khu vực giám sát', 'Mission · onboard', TEAL,
     'Tạm dừng, tải lộ trình mới rồi bay tiếp', 'Không cần hạ cánh'),
]
Y0 = 1417320; RH = 1078992; RG = 118872
C1, C2 = 3200400, 2286000
for i, (step, mode, col, why, num) in enumerate(rows):
    y = Y0 + i * (RH + RG)
    rect(sB, L, y, W, RH, CARD)
    rect(sB, L, y, 72720, RH, col, shadow=False)
    text(sB, L + 182880, y, C1 - 182880, RH, [step], 18, bold=True, middle=True)
    chip = rect(sB, L + C1, y + (RH - 457200) // 2, C2 - 182880, 457200, col, shadow=False)
    text(sB, L + C1, y + (RH - 457200) // 2, C2 - 182880, 457200, [mode], 15, bold=True, color='FFFFFF', middle=True)
    sB.shapes[-1].text_frame.paragraphs[0].alignment = 2   # center
    text(sB, L + C1 + C2, y, W - C1 - C2 - 137160, RH, [why, num], 16, middle=True)
    tb = sB.shapes[-1]; r2 = tb.text_frame.paragraphs[1].runs[0]
    r2.font.size = Pt(14); r2.font.color.rgb = RGBColor.from_string(MUTED)

new = {'A': sA, 'B': sB}

# ---------- reorder / delete ----------
sldIdLst = prs.slides._sldIdLst
id_of = {}
for el, s in zip(list(sldIdLst), list(prs.slides)):
    id_of[id(s._element)] = el
def el_for(k):
    s = new[k] if k in new else by_num[k]
    return next(e for e, sl in zip(list(sldIdLst), list(prs.slides)) if sl._element is s._element)
keep_els = [el_for(k) for k in ORDER]
for el in list(sldIdLst):
    if el not in keep_els:
        prs.part.drop_rel(el.rId); sldIdLst.remove(el)
for el in keep_els:
    sldIdLst.remove(el); sldIdLst.append(el)

# ---------- page numbers + notes ----------
N = len(ORDER)
assert N == 59 and len(prs.slides) == N
for i, (k, s) in enumerate(zip(ORDER, prs.slides), 1):
    for sh in s.shapes:
        if sh.has_text_frame and re.fullmatch(r'\d+ / \d+', sh.text_frame.text.strip()):
            p = sh.text_frame.paragraphs[0]; p.runs[0].text = f'{i} / {N}'
            for r in p.runs[1:]: r.text = ''
    nt = s.notes_slide.notes_text_frame
    if k in new:
        nt.text = f'★ SLIDE CHÍNH\n\n{NOTES[k]}'
    elif k in KEY:
        nt.text = f'★ SLIDE CHÍNH\n\n{NOTES[k]}'

prs.save(dst)
print('saved', dst, N)
