# PBL5: Drone đếm xe giao thông. Bản cuối 60 slide

Mỗi slide: tiêu đề, 3 dòng nội dung, một dòng nhận xét, tên hình dùng.

============================================================
MỞ ĐẦU
============================================================

SLIDE 1
Tiêu đề: Hệ thống UAV nhận diện và đếm phương tiện giao thông
- Báo cáo PBL5: điều khiển UAV, nhận diện và đếm phương tiện
- Sinh viên thực hiện: Nguyễn Công Uy Thuật, Nguyễn Thái Hoàng
- Giảng viên hướng dẫn: TS. Nguyễn Văn Hiếu, Đại học Bách khoa Đà Nẵng
Nhận xét: Đề tài gồm ba phần: điều khiển UAV, mô hình nhận diện và đếm xe, trạm mặt đất.
Hình: world_map.jpg

SLIDE 2
Tiêu đề: Đặt vấn đề
- Lưu lượng là chỉ số cơ bản để đánh giá tình trạng đường
- Đếm thủ công tốn nhân lực và dễ sai sót
- Thử nghiệm mô phỏng: 173 xe đi qua trong 120 giây
Nhận xét: Cần giải pháp đếm phương tiện tự động và linh hoạt về vị trí quan sát.
Hình: c_cumulative.png

SLIDE 3
Tiêu đề: Giải pháp đề xuất
- UAV mang camera quan sát mặt đường từ trên cao
- YOLOv8 nhận diện và ByteTrack theo dõi phương tiện
- Trạm mặt đất hiển thị hình ảnh, số liệu và điều khiển UAV
Nhận xét: Hệ thống được xây dựng và kiểm chứng trong môi trường mô phỏng.
Hình: report-2.png

SLIDE 4
Tiêu đề: Kết quả chính đạt được
- Nhận diện: mAP50 đạt 0,982 (mô hình gốc: 0,402)
- Đếm xe: độ chính xác 99,3%, độ bao phủ 78,0%
- Độ trễ ảnh từ ROS 2 đến giao diện: trung bình 116 ms
Nhận xét: Số liệu đo trên tập kiểm thử 300 ảnh và 120 giây mô phỏng.
Hình: c_kpi.png

SLIDE 5
Tiêu đề: Bố cục báo cáo
- Phần 1: điều khiển UAV bằng PX4 trong mô phỏng Gazebo
- Phần 2: huấn luyện mô hình nhận diện và đếm lưu lượng
- Phần 3: dashboard trạm mặt đất
Nhận xét: Ba phần được tích hợp trong một hệ thống thống nhất.
Hình: 01_so_do_khoi_he_thong.png

============================================================
PHẦN 1 · DRONE TỰ BAY NHỜ PX4
============================================================

SLIDE 6
Tiêu đề: Tổng quan hệ thống điều khiển UAV
- PX4 thực hiện điều khiển bay và ổn định tư thế
- Camera cung cấp hình ảnh quan sát mặt đường
- Máy tính mặt đất gửi lệnh và nhận dữ liệu
Nhận xét: Ba thành phần phối hợp để UAV thực hiện nhiệm vụ quan sát tự động.
Hình: 07_dieu_khien_uav.png

SLIDE 7
Tiêu đề: PX4 Autopilot
- Phần mềm điều khiển bay mã nguồn mở
- Đọc cảm biến và điều chỉnh tốc độ từng động cơ
- Nhận lệnh vị trí, vận tốc hoặc nhiệm vụ từ máy tính
Nhận xét: Người dùng chỉ định mục tiêu bay, PX4 đảm nhiệm điều khiển mức thấp.
Hình: d_px4_brain.png

SLIDE 8
Tiêu đề: Môi trường mô phỏng PX4 SITL và Gazebo
- PX4 SITL chạy trên máy tính, không cần phần cứng thật
- Gazebo mô phỏng vật lý và thế giới ba chiều
- Giảm rủi ro và chi phí khi thử nghiệm
Nhận xét: Mọi thử nghiệm bay đều thực hiện trong mô phỏng trước.
Hình: gz_1_drone_tren_dat.png

SLIDE 9
Tiêu đề: Thế giới mô phỏng: đường đua Sonoma
- Đường nhiều làn, có khán đài và công trình
- 16 xe lưu thông trên đoạn đường dài 215 m, 4 làn
- Có người đi bộ làm đối tượng nhận diện
Nhận xét: Môi trường có nhiều loại phương tiện, phù hợp bài toán đếm xe.
Hình: world_map.jpg

SLIDE 10
Tiêu đề: Cấu hình UAV x500 và camera
- Camera độ phân giải 1920×1080, góc nhìn ngang khoảng 69°
- Gimbal hai trục điều chỉnh hướng nhìn (pitch, yaw)
- Camera hướng xuống mặt đường
Nhận xét: Gimbal cho phép đổi góc nhìn độc lập với thân UAV.
Hình: gz_2_can_canh_drone.png

SLIDE 11
Tiêu đề: Kết nối giữa máy tính và UAV
- Lệnh bay: MAVSDK qua cổng UDP 14540
- Hình ảnh: ROS 2 chuyển topic /camera về máy xử lý
- Hai luồng dữ liệu hoạt động độc lập
Nhận xét: Tách luồng lệnh và luồng ảnh để ảnh dung lượng lớn không làm chậm điều khiển.
Hình: 02_tuong_tac_giua_cac_khoi.png

SLIDE 12
Tiêu đề: Các trạng thái của một chuyến bay
- Disarmed, Armed, Cất cánh, Bay
- Giữ vị trí (Hold), Hạ cánh hoặc RTL
- Khi chạm đất, động cơ tự tắt
Nhận xét: Mỗi trạng thái tương ứng một nhóm lệnh trên giao diện điều khiển.
Hình: d_flight_states.png

SLIDE 13
Tiêu đề: Kết quả thử nghiệm cất cánh
- Độ cao yêu cầu: 12 m
- Đạt 11,4 m sau 9,3 giây
- Dừng ổn định ở 11,6 m, không vọt lố
Nhận xét: Đường cong độ cao trơn, sai số cuối so với yêu cầu khoảng 0,4 m.
Hình: f_takeoff.png

SLIDE 14
Tiêu đề: Điều khiển thủ công (Offboard)
- Mỗi lệnh gửi một vận tốc, tần số 20 Hz
- Tiến, lùi 2 m/s; xoay 30°/s
- Hết thời lượng lệnh, vận tốc trở về 0
Nhận xét: UAV đứng yên ngay khi không còn lệnh di chuyển.
Hình: 07_dieu_khien_uav.png

SLIDE 15
Tiêu đề: So sánh hai chế độ: Offboard và Mission
- Offboard: lệnh tức thời, phù hợp điều khiển thủ công
- Mission: tải trọn lộ trình, PX4 tự thực hiện
- Mission vẫn chạy khi máy tính gặp sự cố
Nhận xét: Hệ thống dùng Offboard để lái tay và Mission để chạy lộ trình đã lập.
Hình: d_modes.png

SLIDE 16
Tiêu đề: Lập lộ trình trên bản đồ
- Chọn điểm đến trực tiếp trên ảnh bản đồ
- Tọa độ mỗi điểm tính bằng mét (bắc, đông) so với điểm home
- Tải lên PX4 rồi bắt đầu thực hiện
Nhận xét: Phương pháp không cần tọa độ GPS của thế giới mô phỏng.
Hình: dash_route_card.png

SLIDE 17
Tiêu đề: Thử nghiệm bay lộ trình hình vuông
- 4 waypoint, cạnh khoảng 15 m, độ cao 12 m
- Thời gian bay 46 giây, quãng đường 56 m
- UAV tự hạ cánh sau khi hoàn thành
Nhận xét: Quỹ đạo thực tế bám sát hình vuông đã lập.
Hình: f_mission_square.png

SLIDE 18
Tiêu đề: Giữ nguyên vị trí sau khi kết thúc lộ trình
- Mission kéo dài 27 giây, sau đó chuyển sang Hold
- Độ cao được giữ ở 15,0 m trong 22 giây
- UAV chỉ hạ cánh khi có lệnh Hạ cánh
Nhận xét: UAV tiếp tục quan sát tại chỗ cho đến khi người dùng ra lệnh kết thúc.
Hình: f_hold_land.png

SLIDE 19
Tiêu đề: Thay đổi lộ trình trong khi bay
- Tải lộ trình mới, UAV tự tạm dừng
- Lệnh Bắt đầu thực hiện lộ trình mới từ điểm 1
- Đã kiểm thử: đổi từ lộ trình A sang lộ trình B
Nhận xét: Người dùng điều chỉnh kế hoạch mà không cần hạ cánh.
Hình: dash_7_map.png

SLIDE 20
Tiêu đề: Các lớp bảo vệ lệnh bay
- Giao diện: giới hạn điểm cách home tối đa 200 m
- Backend: kiểm tra độ cao 4–35 m, tốc độ 0,5–8 m/s
- PX4: từ chối arm khi có lỗi, tự disarm nếu không cất cánh
Nhận xét: Dữ liệu không hợp lệ bị chặn ở lớp đầu tiên mà nó đi qua.
Hình: d_safety.png

SLIDE 21
Tiêu đề: Sự cố: UAV mất ổn định khi bay qua khán đài
- Lộ trình đi ngang khán đài
- PX4 cảnh báo lệch tư thế rồi UAV rơi
- Độ cao giảm từ 15 m xuống −2,1 m so với điểm home
Nhận xét: Nghi ngờ va chạm; chưa đo chiều cao công trình nên chưa kết luận chắc chắn.
Hình: f_collision.png
Lưu ý: chưa đo chiều cao tòa nhà; nguyên nhân khả dĩ nhất là va chạm.

SLIDE 22
Tiêu đề: Thử lại ở độ cao 35 m
- Độ cao 15 m: UAV mất ổn định, xuống −2,1 m
- Độ cao 35 m: sự cố lặp lại, xuống −6,3 m
- Cần bổ sung vùng cấm bay trên bản đồ
Nhận xét: Tăng độ cao không khắc phục được; cần cơ chế tránh khu vực nguy hiểm.
Hình: f_collision_35m.png

SLIDE 23
Tiêu đề: Ảnh hưởng của cách chạy xe đến tốc độ mô phỏng
- Gọi lệnh gz 20 lần/giây làm tốc độ có lúc còn 0,04
- Dùng thư viện gz trực tiếp giữ tốc độ ổn định 1,00
- Tốc độ trung bình tăng từ 0,68 lên 1,00
Nhận xét: Số mẫu đo nhỏ (6–10 lần), chỉ mang tính minh họa.
Hình: c_rtf.png
Lưu ý: mẫu đo nhỏ (6 đến 10 lần), chỉ để minh họa.

============================================================
PHẦN 2 · AI NHẬN DIỆN VÀ ĐẾM XE
============================================================

SLIDE 24
Tiêu đề: Hạn chế của mô hình YOLOv8m gốc
- mAP50 chỉ đạt 0,402 trên tập kiểm thử
- Độ nhạy (recall) với xe máy chỉ 0,243
- Cảnh quan sát từ UAV khác dữ liệu COCO
Nhận xét: Cần tinh chỉnh mô hình trên dữ liệu quan sát từ UAV.
Hình: sim_compare.png
Lưu ý: 24% là recall xe máy 0,243 của bản gốc (đo trên tập test).

SLIDE 25
Tiêu đề: Năm lớp đối tượng nhận diện
- Người, ô tô, xe máy
- Xe buýt, xe tải
- Mỗi lớp hiển thị bằng khung màu riêng
Nhận xét: Năm lớp đủ mô tả các thành phần giao thông trong cảnh mô phỏng.
Hình: report-11.png

SLIDE 26
Tiêu đề: Tạo dữ liệu huấn luyện từ Gazebo
- Bố trí ngẫu nhiên xe và người trên đường
- Đặt camera ở độ cao, góc nghiêng và hướng ngẫu nhiên
- Gazebo xuất khung nhãn tự động cho từng ảnh
Nhận xét: Dữ liệu được gắn nhãn tự động, không cần gắn tay.
Hình: wf_train_top.png

SLIDE 27
Tiêu đề: Quy mô và phân bố tập dữ liệu
- 7.834 ảnh: train 6.371, val 1.163, test 300
- Hơn 34 nghìn đối tượng được gắn nhãn
- Xe máy và người nhiều nhất, xe buýt ít nhất
Nhận xét: Phân bố thiên về xe máy, gần với giao thông đô thị Việt Nam.
Hình: c_dataset.png

SLIDE 28
Tiêu đề: Chia tập dữ liệu
- Train: huấn luyện mô hình
- Val: theo dõi và chọn mô hình tốt nhất
- Test: đánh giá cuối cùng, chỉ dùng một lần
Nhận xét: Việc tách ba tập tránh đánh giá thiên lệch do mô hình học thuộc dữ liệu.
Hình: wf_training.png

SLIDE 29
Tiêu đề: Lựa chọn mô hình YOLOv8m
- 25,9 triệu tham số, 78,9 GFLOPs
- 31,9 ms mỗi ảnh trên GTX 1650
- Tương đương khoảng 31 khung hình/giây khi chạy độc lập
Nhận xét: YOLOv8m cân bằng giữa độ chính xác và khả năng chạy trên GPU của nhóm.
Hình: c_latency.png

SLIDE 30
Tiêu đề: Tinh chỉnh (fine-tune) từ trọng số COCO
- Khởi tạo từ mô hình đã huấn luyện trên COCO
- Huấn luyện thêm trên 6.371 ảnh quan sát từ UAV
- Rút ngắn thời gian và giảm yêu cầu dữ liệu
Nhận xét: Đây là kỹ thuật chuyển giao tri thức (transfer learning).
Hình: d_finetune.png

SLIDE 31
Tiêu đề: Thời gian huấn luyện 50 epoch
- GTX 1650: khoảng 19 phút mỗi epoch (ước tính 15,8 giờ)
- Google Colab T4: 1,9 giờ
- Epoch tốt nhất: 49
Nhận xét: Colab được dùng để rút ngắn thời gian thử nghiệm.
Hình: c_train_time.png

SLIDE 32
Tiêu đề: Quá trình huấn luyện
- Hàm mất mát giảm đều qua các epoch
- mAP trên tập val tăng rồi ổn định
- Không thấy dấu hiệu quá khớp rõ rệt
Nhận xét: Đường train và val bám sát nhau.
Hình: c_training.png

SLIDE 33
Tiêu đề: Kết quả đánh giá tổng thể
- mAP50: từ 0,402 (mô hình gốc) lên 0,982
- mAP50-95: từ 0,323 lên 0,876
- Precision 0,981; recall 0,947
Nhận xét: Đánh giá trên tập test 300 ảnh, mô hình 50 epoch.
Hình: c_models_right.png

SLIDE 34
Tiêu đề: Kết quả theo từng lớp
- Xe máy: mAP50-95 từ 0,326 lên 0,839 (bản 30 epoch)
- Người: 0,542 (30 epoch) và 0,648 (50 epoch)
- Người là lớp khó nhất do kích thước nhỏ trong ảnh
Nhận xét: Đối tượng nhỏ trong ảnh nhìn từ trên cao khó nhận diện hơn.
Hình: c_models_left.png

SLIDE 35
Tiêu đề: Phân tích nhầm lẫn
- 8 lần nhầm giữa các loại phương tiện
- 13 đối tượng bị bỏ sót
- 27 lần nền bị nhận nhầm thành đối tượng
Nhận xét: Ngưỡng tin cậy 0,25; lỗi chủ yếu là bỏ sót và báo nhầm, ít nhầm tên loại xe.
Hình: 04b_ma_tran_nham_lan_50_epoch.png

SLIDE 36
Tiêu đề: So sánh trực quan ba mô hình
- Trái: nhãn thật
- Giữa: YOLOv8m gốc, bỏ sót nhiều đối tượng
- Phải: mô hình 50 epoch, khớp với nhãn thật
Nhận xét: Mô hình tinh chỉnh nhận diện gần đầy đủ phương tiện trong cảnh.
Hình: sim_compare.png

SLIDE 37
Tiêu đề: Từ nhận diện đến đếm: theo dõi bằng ByteTrack
- YOLO phát hiện phương tiện trong từng ảnh
- ByteTrack gán mã định danh cho mỗi phương tiện
- Mã định danh giúp tránh đếm trùng
Nhận xét: Theo dõi đối tượng là điều kiện cần để đếm mỗi phương tiện một lần.
Hình: wf_counter.png

SLIDE 38
Tiêu đề: Nguyên tắc đếm theo vùng
- Thiết lập vùng đếm trên ảnh
- Phương tiện đi từ ngoài vào vùng đếm được tính một lần
- Phải được theo dõi tối thiểu 3 khung hình
Nhận xét: Điều kiện 3 khung hình giảm đếm nhầm do nhiễu nhận diện.
Hình: sim_counting_demo.png

SLIDE 39
Tiêu đề: Công thức tính lưu lượng
- q = N / T
- N: số phương tiện đã đếm
- T: thời gian đếm; q tính bằng xe/phút
Nhận xét: Hệ thống đồng thời tính lưu lượng trong cửa sổ 60 giây gần nhất.
Hình: c_flow.png

SLIDE 40
Tiêu đề: Đối chiếu số đếm với thực tế
- Hệ thống đếm 136 xe; thực tế 173 xe
- Độ chính xác 99,3%; độ bao phủ 78,0%
- Lưu lượng: 68,0 so với 86,4 xe/phút
Nhận xét: Hệ thống ít đếm sai nhưng còn bỏ sót phương tiện.
Hình: c_cumulative.png

SLIDE 41
Tiêu đề: Phân tích sai số theo loại phương tiện
- Xe máy: đếm đúng 47/80
- Ô tô 57/60; xe buýt 10/10; xe tải 21/23
- Chưa xác định nguyên nhân sót do nhận diện hay theo dõi
Nhận xét: Cần thí nghiệm riêng để tách nguyên nhân bỏ sót xe máy.
Hình: c_counting.png
Lưu ý: nguyên nhân sót xe máy chưa được tách riêng (nhận diện hay tracking).

============================================================
PHẦN 3 · TRẠM MẶT ĐẤT TRÊN TRÌNH DUYỆT
============================================================

SLIDE 42
Tiêu đề: Tổng quan dashboard trạm mặt đất
- Ứng dụng web chạy trên trình duyệt
- Hiển thị camera, số liệu giao thông và điều khiển UAV
- Không yêu cầu cài đặt phần mềm bổ sung
Nhận xét: Giao diện tập trung toàn bộ chức năng giám sát và điều khiển.
Hình: dash_monitor.png

SLIDE 43
Tiêu đề: Lý do xây dựng dashboard riêng
- Tích hợp hình ảnh, nhận diện và điều khiển trong một giao diện
- Bản đồ dùng ảnh của thế giới mô phỏng
- Chủ động tùy biến chức năng
Nhận xét: Phần mềm trạm mặt đất có sẵn không hỗ trợ đếm phương tiện.
Hình: 01_so_do_khoi_he_thong.png

SLIDE 44
Tiêu đề: Luồng dữ liệu hệ thống
- Gazebo gửi ảnh qua ROS 2
- Backend chạy YOLO và đóng gói dữ liệu
- WebSocket chuyển dữ liệu đến trình duyệt
Nhận xét: Dữ liệu đi qua bốn chặng từ camera đến màn hình.
Hình: wf_runtime.png

SLIDE 45
Tiêu đề: Giao thức WebSocket
- Chiều xuống: ảnh, khung nhận diện, độ cao, trạng thái
- Chiều lên: lệnh bay, lệnh lộ trình
- Một kết nối duy trì cho cả hai chiều
Nhận xét: Giao thức hai chiều giúp giao diện cập nhật gần như tức thời.
Hình: 05_web_backend_api.png

SLIDE 46
Tiêu đề: Xác thực kết nối
- Khóa truy cập tối thiểu 16 ký tự
- Sai khóa thì kết nối bị đóng ngay
- Backend mặc định chỉ nhận kết nối từ máy cục bộ
Nhận xét: Ngăn truy cập trái phép vào điều khiển UAV.
Hình: dash_5_dialog.png

SLIDE 47
Tiêu đề: Giao diện giám sát trực tiếp
- Khung camera UAV ở trung tâm
- Thẻ số liệu: xe đã đếm, lưu lượng, độ cao
- Danh sách đối tượng nhận diện bên cạnh
Nhận xét: Các thông tin chính được bố trí trong một màn hình.
Hình: dash_4_giam_sat_live.png

SLIDE 48
Tiêu đề: Hiển thị kết quả nhận diện
- Khung màu riêng cho từng loại đối tượng
- Hiển thị độ tin cậy của mỗi khung
- Lọc theo loại và điều chỉnh ngưỡng tin cậy
Nhận xét: Người dùng nắm được kết quả nhận diện theo thời gian thực.
Hình: dash_4_camera.png

SLIDE 49
Tiêu đề: Hiển thị số xe và lưu lượng
- Thẻ Xe đã đếm chia theo loại phương tiện
- Thẻ Lưu lượng q kèm giá trị 60 giây gần nhất
- Gắn cờ chưa ổn định khi mới bắt đầu đếm
Nhận xét: Số liệu giao thông được cập nhật mỗi giây.
Hình: dash_4_the_so_lieu.png

SLIDE 50
Tiêu đề: Bảng điều khiển bay
- Arm, Cất cánh, Hạ cánh
- Điều hướng bốn hướng, lên xuống, xoay
- Nút Giữ vị trí để dừng ngay
Nhận xét: Bảng điều khiển có thể kéo thả đến vị trí thuận tiện.
Hình: dash_6_dieu_khien.png

SLIDE 51
Tiêu đề: Quy trình điều khiển sau khi Arm
- Các nút di chuyển được bật ngay sau khi Arm
- PX4 tự disarm nếu không cất cánh trong khoảng 10 giây
- Nút Cất cánh tự Arm lại khi cần
Nhận xét: Quy trình tương đương điều khiển bằng bàn phím.
Hình: d_flight_states.png

SLIDE 52
Tiêu đề: Lập lộ trình trên giao diện
- Ảnh nền là ảnh nhìn từ trên xuống của thế giới mô phỏng
- Vòng tròn đỏ thể hiện giới hạn 200 m
- Tối đa 30 điểm cho mỗi lộ trình
Nhận xét: Giao diện cho biết ngay điểm nào hợp lệ.
Hình: dash_route_map.png

SLIDE 53
Tiêu đề: Theo dõi UAV trên bản đồ
- Mũi tên quay theo hướng mũi của UAV
- Vệt cam thể hiện đường đã bay
- Điểm đã qua được đổi sang màu nhạt
Nhận xét: Người điều khiển so sánh được đường bay thực tế với kế hoạch.
Hình: dash_7_map.png

SLIDE 54
Tiêu đề: Độ trễ từ ảnh đến giao diện
- Trung bình 116 ms; 95% dưới 146 ms
- Suy luận YOLO chiếm phần lớn thời gian
- Tốc độ nhận khoảng 4,3 gói mỗi giây
Nhận xét: Độ trễ dưới nửa giây; chưa đo thời gian giải mã trên trình duyệt.
Hình: c_e2e.png
Lưu ý: chưa đo độ trễ giải mã trên trình duyệt.

SLIDE 55
Tiêu đề: Trang kết quả mô hình
- Biểu đồ huấn luyện và ma trận nhầm lẫn
- So sánh các lần huấn luyện
- Xem lại kết quả mà không cần mở mã nguồn
Nhận xét: Trang hiện hiển thị số liệu bản 30 epoch, cần cập nhật theo bản 50 epoch.
Hình: dash_results.png
Lưu ý: trang này còn hiển thị số liệu bản 30 epoch, cần cập nhật số bản 50 epoch trước khi chụp lại.

SLIDE 56
Tiêu đề: Thử nghiệm tích hợp toàn hệ thống
- Lập lộ trình, tải lên và bắt đầu
- UAV bay, camera nhận diện và đếm xe
- Hạ cánh bằng nút trên giao diện
Nhận xét: Toàn bộ hệ thống vận hành đồng thời trong mô phỏng.
Hình: anh_8_dashboard_va_gazebo.png

============================================================
KẾT LUẬN
============================================================

SLIDE 57
Tiêu đề: Tổng kết
- UAV: cất cánh, bay lộ trình, giữ vị trí, hạ cánh
- AI: mAP50 0,982; độ chính xác đếm 99,3%
- Dashboard: giám sát và điều khiển trên một giao diện
Nhận xét: Ba phần hoạt động và tích hợp với nhau trong môi trường mô phỏng.
Hình: c_kpi.png

SLIDE 58
Tiêu đề: Hạn chế
- Chưa chặn được lộ trình cắt qua công trình
- Còn bỏ sót khoảng 22% phương tiện, chủ yếu là xe máy
- Mới thử nghiệm trong mô phỏng, chưa bay thật
Nhận xét: Các hạn chế đã được xác định và có hướng khắc phục.
Hình: 06_han_che_huong_cai_thien.png

SLIDE 59
Tiêu đề: Hướng phát triển
- Vùng cấm bay vẽ trên bản đồ
- Tự sinh đường bay quét khu vực
- Đếm phương tiện khi UAV đang di chuyển
Nhận xét: Các hướng này đưa hệ thống từ điều khiển thủ công tiến tới tự động hoàn toàn.
Hình: 06_han_che_huong_cai_thien.png

SLIDE 60
Tiêu đề: Xin chân thành cảm ơn
- Kính mong nhận được góp ý của thầy cô
- Mã nguồn và dashboard nằm trong repo dự án
- Liên hệ: nhóm PBL5
Nhận xét: Nhóm xin cảm ơn thầy đã hướng dẫn và xem xét báo cáo.
Hình: world_map.jpg
