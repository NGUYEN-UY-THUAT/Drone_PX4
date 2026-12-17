# Ảnh đã chụp xong (Claude tự chụp, 2026-11-20)

| # | File (trong `bao_cao/pbl5/shots/`) | Dùng ở slide | Ghi chú |
|---|---|---|---|
| 1 | `gz_1_drone_tren_dat.png` | 8 | Render Gazebo: drone trên đường pit, thấy tường, xe, xe máy phía sau |
| 2 | `gz_2_can_canh_drone.png` | 10 | Render cận cảnh, thấy camera dưới thân |
| 3 | `gz_3_drone_dang_bay.png` | 12, 56 | Drone lơ lửng trên đường, bên dưới có ô tô và xe máy |
| 4 | `dash_4_giam_sat_live.png` | 47, 48, 49 | ROS 2 thật: khung YOLO, 40 xe đã đếm (xe máy 12, xe tải 7, ô tô 18, xe buýt 3), q = 5,3 xe/phút, 14,9 m |
| 5 | `dash_5_ket_noi.png` | 46 | Hộp thoại kết nối, ô khóa trống |
| 6 | `dash_6_dieu_khien.png` | 50 | Bảng điều khiển ARMED · đang bay, các nút bay bật |
| 7 | `dash_7_lo_trinh_live.png` | 19, 53 | Lộ trình 4 điểm, mũi tên cam, nhãn "UAV -19,5N 81,1E · 15 m", điểm 1 đến 3 đã qua |
| 8 | `anh_8_dashboard_va_gazebo.png` | 56 | Ghép dashboard và Gazebo cùng một chuyến bay |

Ảnh Gazebo là ảnh render của camera tĩnh thả vào world (không có khung cửa sổ Gazebo).
Ảnh tự chụp khác: `dash_monitor.png`, `dash_route.png`, `dash_route_demo.png`, `dash_results.png`, `dash_project.png`.
Script: `gzshot.py` (render Gazebo), `wd.py` (điều khiển Firefox ẩn qua geckodriver).
