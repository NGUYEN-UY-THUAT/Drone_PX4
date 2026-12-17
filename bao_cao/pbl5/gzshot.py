#!/usr/bin/env python3
"""Chụp ảnh cảnh Gazebo bằng camera tĩnh 'shotcam' (di chuyển bằng set_pose). Chạy bằng python3 hệ thống + ROS 2.
  gzshot.py setup                      # tạo camera + (đã có sẵn bridge /shot/image)
  gzshot.py shoot OUT.png --dist 8 --height 3 --azim 150 [--fov 1.0] [--lookat dx dy dz] [--w 1280 --h 720]
  azim: hướng đặt camera so với mũi drone (độ; 180 = phía sau, 90 = bên trái)."""
import argparse, math, re, subprocess, sys, time
SDF = '''<?xml version="1.0"?><sdf version="1.9"><model name="shotcam"><static>true</static><pose>0 0 50 0 0 0</pose>
<link name="l"><sensor name="cam" type="camera"><always_on>1</always_on><update_rate>5</update_rate><topic>shot/image</topic>
<camera><horizontal_fov>%(fov)s</horizontal_fov><image><width>%(w)d</width><height>%(h)d</height></image><clip><near>0.1</near><far>1500</far></clip></camera>
</sensor></link></model></sdf>'''


def gz(*a, check=True):
    return subprocess.run(['gz'] + list(a), capture_output=True, text=True, timeout=30)


def drone_pose():
    out = gz('topic', '-e', '-t', '/world/default/pose/info', '-n', '1').stdout
    i = out.index('name: "x500_depth_0"')
    blk = out[i:i + 900]
    g = lambda k: float(re.search(r'\b%s: ([-0-9.e]+)' % k, blk).group(1))
    return g('x'), g('y'), g('z')


def quat(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r/2), math.sin(r/2), math.cos(p/2), math.sin(p/2), math.cos(y/2), math.sin(y/2)
    return (sr*cp*cy - cr*sp*sy, cr*sp*cy + sr*cp*sy, cr*cp*sy - sr*sp*cy, cr*cp*cy + sr*sp*sy)


def set_cam(c, t):
    dx, dy, dz = t[0]-c[0], t[1]-c[1], t[2]-c[2]
    yaw = math.atan2(dy, dx); pitch = math.atan2(-dz, math.hypot(dx, dy))     # pitch dương = nhìn xuống
    q = quat(0, pitch, yaw)
    gz('service', '-s', '/world/default/set_pose', '--reqtype', 'gz.msgs.Pose', '--reptype', 'gz.msgs.Boolean', '--timeout', '3000', '--req',
       'name: "shotcam" position {x: %f y: %f z: %f} orientation {x: %f y: %f z: %f w: %f}' % (*c, *q))


def grab(path, n=4):
    import numpy as np, cv2, rclpy
    from sensor_msgs.msg import Image
    rclpy.init(); node = rclpy.create_node('gzshot'); got = []
    def cb(m):
        a = np.frombuffer(m.data, np.uint8).reshape(m.height, m.step)[:, :m.width*3].reshape(m.height, m.width, 3)
        got.append(cv2.cvtColor(a, cv2.COLOR_RGB2BGR) if m.encoding == 'rgb8' else a)
    node.create_subscription(Image, '/shot/image', cb, 1); t = time.time()
    while len(got) < n and time.time() - t < 25: rclpy.spin_once(node, timeout_sec=0.5)
    if got: cv2.imwrite(path, got[-1])
    node.destroy_node(); rclpy.shutdown(); return len(got)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('out', nargs='?')
    ap.add_argument('--dist', type=float, default=8); ap.add_argument('--height', type=float, default=3); ap.add_argument('--azim', type=float, default=150)
    ap.add_argument('--fov', type=float, default=1.0); ap.add_argument('--w', type=int, default=1280); ap.add_argument('--h', type=int, default=720)
    ap.add_argument('--lookat', type=float, nargs=3, default=[0, 0, 0]); ap.add_argument('--yaw', type=float, default=-0.7)
    ap.add_argument('--abs', type=float, nargs=3, help='đặt camera ở toạ độ tuyệt đối (x y z) thay vì quanh drone')
    a = ap.parse_args()
    if a.cmd == 'setup':
        open('/tmp/_shotcam.sdf', 'w').write(SDF % dict(fov=a.fov, w=a.w, h=a.h))
        print(gz('service', '-s', '/world/default/create', '--reqtype', 'gz.msgs.EntityFactory', '--reptype', 'gz.msgs.Boolean', '--timeout', '5000', '--req', 'sdf_filename: "/tmp/_shotcam.sdf"').stdout.strip())
    elif a.cmd == 'shoot':
        d = drone_pose(); t = (d[0]+a.lookat[0], d[1]+a.lookat[1], d[2]+a.lookat[2])
        ang = a.yaw + math.radians(a.azim)
        c = tuple(a.abs) if a.abs else (d[0] + a.dist*math.cos(ang), d[1] + a.dist*math.sin(ang), d[2] + a.height)
        set_cam(c, t); time.sleep(1.5); print('khung', grab(a.out), 'drone', [round(v, 1) for v in d])
