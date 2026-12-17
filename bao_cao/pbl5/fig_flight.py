#!/usr/bin/env python3
"""Hình từ log bay thật của PX4 (ulg) cho báo cáo PBL5. Chạy: ~/px4-venv/bin/python fig_flight.py"""
import os, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from pyulog import ULog

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'figs')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LOGD = os.path.expanduser('~/PX4-Autopilot/build/px4_sitl_default/rootfs/fs/log/2026-11-19/')
NAVY, ORANGE, TEAL, MUTED, RED = '#0F2433', '#F28C28', '#1B8A8F', '#5B6B78', '#C0392B'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': MUTED, 'axes.labelcolor': NAVY, 'text.color': NAVY, 'font.size': 13})
MAP = mpimg.imread(os.path.join(ROOT, 'web/assets/world_map.jpg')); HALF = 218.7
NAV = {3: 'Mission', 4: 'Hold', 5: 'RTL', 14: 'Offboard', 17: 'Cất cánh', 18: 'Hạ cánh'}
NAVC = {3: '#1B8A8F', 4: '#7A5FC9', 5: '#E07B1A', 14: '#3E9B2F', 17: '#1479B8', 18: '#C0392B'}
stats = {}


def load(name):
    u = ULog(LOGD + name); lp = u.get_dataset('vehicle_local_position').data
    t0 = lp['timestamp'][0]
    d = dict(t=(lp['timestamp'] - t0) / 1e6, n=lp['x'], e=lp['y'], alt=-lp['z'], vn=lp['vx'], ve=lp['vy'])
    st = u.get_dataset('vehicle_status').data
    d['nav'] = ((st['timestamp'] - t0) / 1e6, st['nav_state'])
    d['u'] = u; d['t0'] = t0
    return d


def phases(d, t_lo, t_hi):
    ts, ns = d['nav']; out = []
    for i in range(len(ts)):
        a = ts[i]; b = ts[i + 1] if i + 1 < len(ts) else d['t'][-1]
        if b < t_lo or a > t_hi: continue
        seg = (max(a, t_lo), min(b, t_hi), int(ns[i]))
        if out and out[-1][2] == seg[2]: out[-1] = (out[-1][0], seg[1], seg[2])    # gộp đoạn liền nhau cùng trạng thái
        else: out.append(seg)
    return out


def shade(ax, ph, ymax):
    seen = set()
    for a, b, n in ph:
        if n not in NAVC: continue
        ax.axvspan(a, b, color=NAVC[n], alpha=0.13, lw=0)
        if b - a > 4 and (n not in seen):
            ax.text((a + b) / 2, ymax * 0.97, NAV[n], ha='center', va='top', fontsize=11, color=NAVC[n], fontweight='bold'); seen.add(n)


def mpx(n, e):
    k = MAP.shape[0] / (2 * HALF); return MAP.shape[1] / 2 + np.asarray(e) * k, MAP.shape[0] / 2 - np.asarray(n) * k


def flying(d, thr=0.5):
    i = np.where(d['alt'] > thr)[0]; return i[0], i[-1]


# 1) Cất cánh lên 12 m (17_38_15)
d = load('17_38_15.ulg'); a, b = flying(d); t = d['t'] - d['t'][a]
fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
sel = (t > -2) & (t < 26)
ax.plot(t[sel], d['alt'][sel], color=TEAL, lw=3)
ax.axhline(12, color=ORANGE, ls='--', lw=2); ax.text(0.2, 12.3, 'Độ cao yêu cầu 12 m', color=ORANGE, fontsize=13, fontweight='bold')
i12 = np.where(d['alt'][a:] >= 11.4)[0][0] + a
ax.plot(t[i12], d['alt'][i12], 'o', color=NAVY, ms=9); ax.annotate(f'Tới 12 m sau {t[i12]:.0f} s', (t[i12], d['alt'][i12]), (t[i12] - 11, 8), arrowprops=dict(arrowstyle='->', color=NAVY), fontsize=13)
ax.set_xlabel('Thời gian từ lúc rời đất (s)'); ax.set_ylabel('Độ cao (m)'); ax.set_ylim(0, 14); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(OUT + '/f_takeoff.png'); plt.close(fig)
stats['takeoff'] = dict(t_to_target=round(float(t[i12]), 1), alt_max=round(float(d['alt'].max()), 2), speed_avg=round(11.4 / float(t[i12]), 2))

# 2) Hình vuông 20 m (16_51_05) trên bản đồ
d = load('16_51_05.ulg'); a, b = flying(d); sl = slice(a, b + 1)
fig, axs = plt.subplots(1, 2, figsize=(14, 6), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.1]))
ax = axs[0]; ax.imshow(MAP); x, y = mpx(d['n'][sl], d['e'][sl]); ax.plot(x, y, color=ORANGE, lw=3.5)
hx, hy = mpx(0, 0); ax.plot(hx, hy, 's', color='#2ECC71', ms=11, mec='white', mew=2)
ax.set_xlim(hx - 70, hx + 70); ax.set_ylim(hy + 70, hy - 70); ax.axis('off')
ax.set_title('Đường bay thực tế (cam) trên bản đồ world', fontsize=14, color=NAVY)
ax = axs[1]; tt = d['t'][sl] - d['t'][a]; ax.plot(tt, d['alt'][sl], color=TEAL, lw=3, label='Độ cao (m)')
ax2 = ax.twinx(); sp = np.hypot(d['vn'][sl], d['ve'][sl]); ax2.plot(tt, sp, color=ORANGE, lw=2, label='Tốc độ (m/s)'); ax2.spines['right'].set_visible(True)
ax.set_xlabel('Thời gian từ lúc rời đất (s)'); ax.set_ylabel('Độ cao (m)', color=TEAL); ax2.set_ylabel('Tốc độ (m/s)', color=ORANGE); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(OUT + '/f_mission_square.png'); plt.close(fig)
path = float(np.sum(np.hypot(np.diff(d['n'][sl]), np.diff(d['e'][sl]))))
stats['square'] = dict(flight_s=round(float(tt[-1]), 0), path_m=round(path, 0), alt_max=round(float(d['alt'].max()), 1), n_max=round(float(d['n'].max()), 1), e_max=round(float(d['e'].max()), 1))

# 3) Hết lộ trình giữ độ cao rồi hạ cánh (18_04_02)
d = load('18_04_02.ulg'); a, b = flying(d); t0 = d['t'][a] - 5; sl = slice(max(a - 40, 0), b + 40)
tt = d['t'] - t0
fig, ax = plt.subplots(figsize=(12, 5.4), dpi=150)
ax.plot(tt[sl], d['alt'][sl], color=NAVY, lw=3)
shade(ax, [(p0 - t0, p1 - t0, n) for p0, p1, n in phases(d, d['t'][sl][0], d['t'][sl][-1])], 17.5)
ax.set_ylim(-1, 18); ax.set_xlim(tt[sl][0], tt[sl][-1]); ax.set_xlabel('Thời gian (s)'); ax.set_ylabel('Độ cao (m)'); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(OUT + '/f_hold_land.png'); plt.close(fig)
ph = phases(d, d['t'][sl][0], d['t'][sl][-1]); hold = [(p1 - p0) for p0, p1, n in ph if n == 4 and p1 - p0 > 4]
stats['hold'] = dict(hold_s=[round(float(h), 0) for h in hold], alt_max=round(float(d['alt'].max()), 1), phases=[(NAV.get(n, n), round(float(p1 - p0), 0)) for p0, p1, n in ph])

# 4) Va chạm khán đài (17_42_49): lộ trình B
d = load('17_42_49.ulg'); sel = (d['t'] > 458) & (d['t'] < 500)
fig, axs = plt.subplots(1, 2, figsize=(14, 6), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.1]))
ax = axs[0]; ax.imshow(MAP)
for (n, e), c, tx in [((0, -50), '#FFD400', 'Điểm 1'), ((-40, -50), '#FF3B30', 'Điểm 2')]:
    px_, py_ = mpx(n, e); ax.plot(px_, py_, 'o', color=c, ms=13, mec='white', mew=2); ax.text(px_ + 10, py_ - 8, tx, color='white', fontsize=13, fontweight='bold', bbox=dict(fc=NAVY, ec='none', alpha=.75, pad=2))
x, y = mpx(d['n'][sel], d['e'][sel]); ax.plot(x, y, color=ORANGE, lw=3.5)
ax.plot(*mpx(-29, -42), 'X', color='#FF3B30', ms=15, mec='white', mew=2)
hx, hy = mpx(-20, -35); ax.set_xlim(hx - 90, hx + 90); ax.set_ylim(hy + 90, hy - 90); ax.axis('off')
ax.set_title('Lộ trình đi qua mái khán đài', fontsize=14, color=NAVY)
ax = axs[1]; s2 = (d['t'] > 455) & (d['t'] < 510); ax.plot(d['t'][s2] - 455, d['alt'][s2], color=NAVY, lw=3)
for tev, txt, ha, yy in [(482, 'Cảnh báo lệch\ntư thế (pitch)', 'right', 29.5), (496, 'Cảnh báo\n(roll)', 'right', 29.5), (498.3, 'Gửi RTL', 'left', 24)]:
    ax.axvline(tev - 455, color=RED, ls='--', lw=1.6); ax.text(tev - 455 + (-0.6 if ha == 'right' else 0.6), yy, txt, color=RED, ha=ha, fontsize=11, va='top')
ax.set_ylim(-4, 31); ax.set_xlabel('Thời gian (s)'); ax.set_ylabel('Độ cao (m)'); ax.grid(alpha=.25)
fig.tight_layout(); fig.savefig(OUT + '/f_collision.png'); plt.close(fig)
stats['collision'] = dict(alt_min=round(float(d['alt'][s2].min()), 1))
json.dump(stats, open(HERE + '/flight_stats.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(stats, ensure_ascii=False))

# 5) So sánh bay 15 m và 35 m cùng lộ trình (17_42_49 và 17_54_40)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.8), dpi=150, sharey=True)
res = {}
for ax, name, lo, hi, ttl in [(axs[0], '17_42_49.ulg', 455, 510, 'Đặt cao 15 m'), (axs[1], '17_54_40.ulg', None, None, 'Đặt cao 35 m')]:
    d = load(name)
    if lo is None:                          # tìm lúc độ cao đạt ~35 m rồi tụt mạnh
        i35 = np.where(d['alt'] > 33)[0][0]; lo, hi = d['t'][i35] - 20, d['t'][i35] + 45
    s = (d['t'] > lo) & (d['t'] < hi)
    ax.plot(d['t'][s] - lo, d['alt'][s], color=NAVY, lw=3); ax.set_title(ttl, fontsize=15)
    ax.axhline(0, color=MUTED, lw=1); ax.set_xlabel('Thời gian (s)'); ax.grid(alpha=.25)
    res[ttl] = dict(alt_min=round(float(d['alt'][s].min()), 1), alt_max=round(float(d['alt'][s].max()), 1))
axs[0].set_ylabel('Độ cao (m)')
fig.tight_layout(); fig.savefig(OUT + '/f_collision_35m.png'); plt.close(fig)
stats['collision_35'] = res
json.dump(stats, open(HERE + '/flight_stats.json', 'w'), ensure_ascii=False, indent=1)
print(res)
