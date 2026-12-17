#!/usr/bin/env python3
"""Hình bổ sung riêng cho từng slide PBL5. Chạy: python3 fig_extra.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'figs'); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'measure'))
from figlib import *
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 13})

# --- PX4 là bộ não ---
fig, ax = canvas(16, 5.2)
node(ax, 2.5, 1.5, 3.4, 0.9, 'IMU: nghiêng, xoay', fs=14, kind='blue'); node(ax, 2.5, 2.6, 3.4, 0.9, 'GPS: vị trí', fs=14, kind='blue')
node(ax, 2.5, 3.7, 3.4, 0.9, 'Khí áp: độ cao', fs=14, kind='blue')
node(ax, 8.0, 2.6, 3.6, 2.4, 'PX4\nbộ não', 'hero', fs=24)
node(ax, 13.4, 1.5, 3.4, 0.9, 'Động cơ 1 và 2', fs=14, kind='orange'); node(ax, 13.4, 2.6, 3.4, 0.9, 'Động cơ 3 và 4', fs=14, kind='orange')
node(ax, 8.0, 4.6, 5.4, 0.7, 'Lệnh từ máy tính: bay tới đâu, cao bao nhiêu', fs=13, kind='green')
for y in (1.5, 2.6, 3.7): arrow(ax, [(4.25, y), (6.2, 2.6)])
for y in (1.5, 2.6): arrow(ax, [(9.8, 2.6), (11.65, y)])
arrow(ax, [(8.0, 4.25), (8.0, 3.85)])
ax.text(8.0, 0.55, 'Đọc cảm biến, tính, rồi chỉnh tốc độ từng cánh quạt', ha='center', fontsize=15, color=MUTED)
save(fig, OUT + '/d_px4_brain.png')

# --- fine-tune ---
fig, ax = canvas(16, 5.0)
node(ax, 2.6, 2.3, 4.2, 1.6, 'YOLOv8m gốc (COCO)\n80 loại, ảnh ngang tầm mắt', fs=14, kind='blue')
node(ax, 8.0, 2.3, 4.2, 1.6, 'Dạy thêm\n6.371 ảnh drone, 5 loại', 'hero', fs=15)
node(ax, 13.4, 2.3, 4.2, 1.6, 'Mô hình tinh chỉnh\n50 epoch', fs=14, kind='green')
arrow(ax, [(4.75, 2.3), (5.85, 2.3)]); arrow(ax, [(10.15, 2.3), (11.25, 2.3)])
ax.text(2.6, 3.7, 'mAP50 = 0,402', ha='center', fontsize=20, fontweight='bold', color='#C0392B')
ax.text(13.4, 3.7, 'mAP50 = 0,982', ha='center', fontsize=20, fontweight='bold', color=TEAL)
save(fig, OUT + '/d_finetune.png')

# --- thời gian huấn luyện ---
fig, ax = plt.subplots(figsize=(9, 5), dpi=150)
v = [19 * 50 / 60, 6949 / 3600]; bars = ax.bar(['GTX 1650 (máy cá nhân)\nước tính', 'Colab T4\nđo thực tế'], v, color=['#5B6B78', TEAL], width=.5)
for i, x in enumerate(v): ax.text(i, x + .3, f'{x:.1f} giờ'.replace('.', ','), ha='center', fontsize=17, fontweight='bold', color=NAVY)
ax.set_ylabel('Thời gian huấn luyện 50 epoch (giờ)'); ax.set_ylim(0, 19); ax.grid(axis='y', alpha=.25)
fig.tight_layout(); fig.savefig(OUT + '/c_train_time.png'); plt.close(fig)

# --- cắt hình ghép ---
def crop(src, dst, x0, x1, y0=0.0, y1=1.0):
    im = Image.open(src); w, h = im.size; im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1))).save(dst)
F = os.path.join(ROOT, 'measure/figs')
crop(F + '/wf_training.png', OUT + '/wf_train_top.png', 0, 1, 0.0, 0.34)
crop(F + '/c_models.png', OUT + '/c_models_left.png', 0, 0.68); crop(F + '/c_models.png', OUT + '/c_models_right.png', 0.68, 1)
print('ok')
