#!/usr/bin/env python3
"""Biểu đồ mAP50-95 theo lớp: COCO gốc vs mô hình 50 epoch (bỏ bản 30 epoch) -> figs/c_models_left_50ep.png."""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY, ORANGE, MUTED = '#0F2433', '#F28C28', '#5B6B78'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 13, 'axes.edgecolor': '#8a99a5', 'axes.labelcolor': NAVY,
                     'xtick.color': NAVY, 'ytick.color': NAVY, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#DDE4E9', 'axes.axisbelow': True,
                     'axes.titleweight': 'bold', 'axes.titlesize': 14.5, 'axes.titlecolor': NAVY})
cls = ['Người', 'Ô tô', 'Xe máy', 'Xe buýt', 'Xe tải']
# cùng số liệu với measure/fig_charts.py model_compare() (tập test 300 ảnh)
m = {'YOLOv8m gốc (COCO)': [0.046, 0.580, 0.326, 0.428, 0.237],
     'Mô hình tinh chỉnh 50 epoch': [0.648, 0.960, 0.882, 0.942, 0.948]}

fig, ax = plt.subplots(figsize=(11.6, 5.4))
x = np.arange(5); w = 0.36
for i, ((k, v), c) in enumerate(zip(m.items(), (MUTED, ORANGE))):
    b = ax.bar(x + (i - 0.5) * w, v, w, color=c, label=k)
    for r, val in zip(b, v):
        ax.text(r.get_x() + r.get_width() / 2, val + 0.015, f'{val:.3f}'.replace('.', ','),
                ha='center', fontsize=11, color=NAVY)
ax.set_xticks(x); ax.set_xticklabels(cls); ax.set_ylim(0, 1.2); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:g}'.replace('.', ',')))
ax.set_title('mAP50–95 theo lớp (tập test 300 ảnh)')
ax.legend(frameon=False, ncol=2, loc='upper left')
fig.tight_layout()
fig.savefig(f'{HERE}/figs/c_models_left_50ep.png', dpi=150)
print('ok')
