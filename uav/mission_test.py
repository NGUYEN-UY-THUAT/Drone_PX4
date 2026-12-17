"""Kiểm tra bay tự hành bằng PX4 Mission mode (MAVSDK), chưa qua dashboard.

Waypoint khai báo theo mét so với điểm home (bắc, đông), nên không cần biết lat/lon của world.
Chạy khi PX4 SITL + Gazebo đã chạy:
  python3 mission_test.py                       # bay hình vuông 20 m ở độ cao 15 m
  python3 mission_test.py --side 30 --alt 20 --speed 4
  python3 mission_test.py --dry-run             # chỉ in waypoint, không kết nối
Cài: pip install mavsdk
"""
import argparse
import asyncio
import math

from mavsdk import System
from mavsdk.mission import MissionItem, MissionPlan

EARTH_R = 6378137.0
MAX_ALT, MAX_RANGE = 50.0, 200.0   # giới hạn an toàn: độ cao (m), khoảng cách tối đa từ home (m)


def offset_to_latlon(lat0, lon0, north_m, east_m):
    """Quy đổi độ lệch (m) sang lat/lon, đủ chính xác cho vài trăm mét."""
    lat = lat0 + math.degrees(north_m / EARTH_R)
    lon = lon0 + math.degrees(east_m / (EARTH_R * math.cos(math.radians(lat0))))
    return lat, lon


def square_route(side):
    """Hình vuông cạnh `side` m: (bắc, đông) so với home."""
    return [(side, 0), (side, side), (0, side), (0, 0)]


def validate(route, alt, speed):
    if not 2 <= alt <= MAX_ALT:
        raise ValueError(f"alt phải trong 2..{MAX_ALT} m")
    if not 0.5 <= speed <= 8:
        raise ValueError("speed phải trong 0.5..8 m/s")
    for n, e in route:
        if math.hypot(n, e) > MAX_RANGE:
            raise ValueError(f"waypoint ({n}, {e}) xa home quá {MAX_RANGE} m")


def build_plan(lat0, lon0, route, alt, speed):
    items = []
    for n, e in route:
        lat, lon = offset_to_latlon(lat0, lon0, n, e)
        items.append(MissionItem(
            lat, lon, alt, speed, True,              # is_fly_through=True: không dừng ở mỗi điểm
            float("nan"), float("nan"),              # gimbal pitch/yaw: giữ nguyên
            MissionItem.CameraAction.NONE,
            float("nan"), float("nan"), float("nan"),
            float("nan"), float("nan"),
            MissionItem.VehicleAction.NONE))
    return MissionPlan(items)


async def run(a):
    route = square_route(a.side)
    validate(route, a.alt, a.speed)
    if a.dry_run:
        for i, (n, e) in enumerate(route, 1):
            print(f"WP{i}: bắc {n:+.1f} m, đông {e:+.1f} m, cao {a.alt} m")
        return

    drone = System()
    await drone.connect(system_address=a.address)
    print("Đợi kết nối...")
    async for s in drone.core.connection_state():
        if s.is_connected:
            break
    print("Đợi GPS/home...")
    async for h in drone.telemetry.health():
        if h.is_global_position_ok and h.is_home_position_ok:
            break
    async for p in drone.telemetry.position():
        lat0, lon0 = p.latitude_deg, p.longitude_deg
        break
    print(f"Home: {lat0:.6f}, {lon0:.6f}")

    plan = build_plan(lat0, lon0, route, a.alt, a.speed)
    await drone.mission.set_return_to_launch_after_mission(True)
    await drone.mission.upload_mission(plan)
    print(f"Đã upload {len(plan.mission_items)} waypoint")

    await drone.action.arm()
    await drone.mission.start_mission()

    async def progress():
        async for m in drone.mission.mission_progress():
            print(f"Tiến độ: {m.current}/{m.total}")
            if m.total and m.current == m.total:
                return

    try:
        await asyncio.wait_for(progress(), timeout=a.timeout)
    except asyncio.TimeoutError:
        print("Quá thời gian, gửi RTL")
        await drone.mission.pause_mission()
        await drone.action.return_to_launch()
        return
    print("Xong waypoint cuối, PX4 tự RTL và hạ cánh.")
    async for in_air in drone.telemetry.in_air():
        if not in_air:
            break
    print("Đã hạ cánh.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--address", default="udp://:14540")
    ap.add_argument("--side", type=float, default=20.0, help="cạnh hình vuông (m)")
    ap.add_argument("--alt", type=float, default=15.0, help="độ cao tương đối (m)")
    ap.add_argument("--speed", type=float, default=3.0, help="tốc độ bay (m/s)")
    ap.add_argument("--timeout", type=float, default=240.0, help="giới hạn thời gian (s)")
    ap.add_argument("--dry-run", action="store_true")
    asyncio.run(run(ap.parse_args()))
