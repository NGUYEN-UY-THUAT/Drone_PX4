#!/usr/bin/env python3
"""Sơ đồ + biểu đồ bổ sung cho báo cáo PBL5 (số liệu đo thật). Chạy: python3 fig_misc.py"""
import os, sys, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'figs')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'measure'))
from figlib import *
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 13})

# ---- sơ đồ trạng thái bay ----
fig, ax = canvas(16, 5.4)
steps = [('Disarmed', 'Động cơ tắt\nnằm trên đất', 'blue'), ('Armed', 'Động cơ quay\nvẫn trên đất', 'orange'),
         ('Cất cánh', 'Lên độ cao\nđã chọn', 'green'), ('Bay', 'Tay: Offboard\nTự động: Mission', 'purple'),
         ('Giữ vị trí', 'Hold: đứng yên\nđúng độ cao', 'purple'), ('Hạ cánh / RTL', 'Xuống tại chỗ\nhoặc về home', 'orange')]
X = [1.7 + i * 2.52 for i in range(6)]
for x, (t, s_, k) in zip(X, steps):
    node(ax, x, 2.5, 2.15, 1.5, t, 'hero' if t == 'Bay' else 'plain', fs=15, kind=k)
    ax.text(x, 3.5, s_, ha='center', va='top', fontsize=11.5, color=MUTED)
for a_, b_ in zip(X[:-1], X[1:]):
    arrow(ax, [(a_ + 1.1, 2.5), (b_ - 1.1, 2.5)])
for (a_, b_), lb in zip(zip(X[:-1], X[1:]), ['Arm', 'Takeoff', 'Lên tới', 'Hết lộ trình', 'Land']):
    ax.text((a_ + b_) / 2, 1.2, lb, ha='center', fontsize=12, color='white', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.35', fc=TEAL, ec='none'))
arrow(ax, [(X[5], 4.4), (X[5], 4.85), (X[0], 4.85), (X[0], 4.4)], dash=True, color=MUTED)
ax.text(8.5, 4.6, 'Chạm đất → tự Disarmed', ha='center', va='bottom', fontsize=12, color=MUTED)
save(fig, OUT + '/d_flight_states.png')

# ---- Offboard vs Mission ----
fig, ax = canvas(16, 6.4)
for cx, kind, title, rows in [
    (4.1, 'green', 'Offboard (điều khiển tay)', ['Gửi vận tốc 20 lần/giây', 'Phản ứng ngay khi bấm nút', 'Mất tín hiệu thì PX4 dừng', 'Dùng cho: các nút Tiến Lùi Trái Phải']),
    (11.9, 'purple', 'Mission (tự hành)', ['Tải cả lộ trình lên PX4 một lần', 'PX4 tự bay từng waypoint', 'Backend lỗi vẫn bay tiếp', 'Dùng cho: lộ trình vẽ trên bản đồ'])]:
    band(ax, cx - 3.6, 0.3, 7.2, 5.6, kind, title)
    for i, r in enumerate(rows):
        node(ax, cx, 2.0 + i * 1.1, 6.2, 0.82, r, fs=13.5, kind=kind)
save(fig, OUT + '/d_modes.png')

# ---- các lớp an toàn ----
fig, ax = canvas(16, 6.4)
cols = [('1. Giao diện', 'blue', ['Chặn điểm xa home > 200 m', 'Tối đa 30 waypoint', 'Nút chỉ bật khi hợp lệ']),
        ('2. Backend', 'purple', ['Kiểm tra lại mọi số liệu', 'Độ cao 4–35 m', 'Tốc độ 0,5–8 m/s']),
        ('3. PX4', 'orange', ['Từ chối arm khi lỗi', 'Tự disarm sau 10 s trên đất', 'Failsafe theo cấu hình PX4'])]
for i, (t, k, rows) in enumerate(cols):
    cx = 2.9 + i * 5.1
    band(ax, cx - 2.45, 0.3, 4.9, 5.6, k, t)
    for j, r in enumerate(rows):
        node(ax, cx, 2.1 + j * 1.2, 4.2, 0.9, r, fs=13, kind=k)
for i in range(2):
    arrow(ax, [(2.9 + i * 5.1 + 2.5, 3.1), (2.9 + (i + 1) * 5.1 - 2.5, 3.1)])
save(fig, OUT + '/d_safety.png')

# ---- tốc độ mô phỏng (RTF) ----
cases = ['traffic.py gọi\nlệnh CLI', 'Không chạy\ntraffic.py', 'traffic.py dùng\nbinding gz']
samples = [[1.00, 1.00, 0.04, 1.00, 0.04, 1.00], [1.00, 1.00, 1.00, 0.87, 1.00, 1.00, 1.00, 1.00], [1.00] * 10]
fig, ax = plt.subplots(figsize=(10, 5.4), dpi=150)
m = [np.mean(s) for s in samples]; mn = [min(s) for s in samples]
bars = ax.bar(cases, m, color=['#C0392B', '#5B6B78', TEAL], width=.55)
ax.scatter(range(3), mn, color=NAVY, zorder=3, s=70, label='Giá trị thấp nhất')
for i, v in enumerate(m): ax.text(i, v + .03, f'{v:.2f}', ha='center', fontsize=15, fontweight='bold', color=NAVY)
ax.set_ylim(0, 1.18); ax.set_ylabel('Tốc độ mô phỏng (1,0 = thời gian thực)'); ax.legend(frameon=False, loc='lower right'); ax.grid(axis='y', alpha=.25)
fig.tight_layout(); fig.savefig(OUT + '/c_rtf.png'); plt.close(fig)

# ---- phân bố dữ liệu huấn luyện ----
names = {0: 'Người', 2: 'Ô tô', 3: 'Xe máy', 5: 'Xe buýt', 7: 'Xe tải'}
cnt = {}
for sp in ('train', 'val', 'test'):
    c = collections.Counter()
    for f in glob.glob(f'{ROOT}/finetune/data/labels/{sp}/*.txt'):
        for l in open(f):
            p = l.split()
            if p: c[int(p[0])] += 1
    cnt[sp] = [c[k] for k in names]
fig, axs = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150, gridspec_kw=dict(width_ratios=[1.6, 1]))
ax = axs[0]; ax.bar(list(names.values()), cnt['train'], color=TEAL, width=.6)
for i, v in enumerate(cnt['train']): ax.text(i, v + 150, f'{v:,}'.replace(',', '.'), ha='center', fontsize=13, fontweight='bold')
ax.set_ylabel('Số đối tượng gắn nhãn (tập train)'); ax.set_ylim(0, max(cnt['train']) * 1.15); ax.grid(axis='y', alpha=.25)
ax = axs[1]; sizes = [6371, 1163, 300]; ax.pie(sizes, labels=['Train\n6.371', 'Val\n1.163', 'Test\n300'], colors=[TEAL, ORANGE, NAVY], startangle=90, wedgeprops=dict(width=.42, edgecolor='white'), textprops=dict(fontsize=13))
ax.set_title('Số ảnh mỗi tập', fontsize=14)
fig.tight_layout(); fig.savefig(OUT + '/c_dataset.png'); plt.close(fig)
print('xong', cnt)
