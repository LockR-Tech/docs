# Research Component — phần đã công khai

Đề tài theo hướng dẫn R3' của GVHD: *Integrating Drones, IoT Smart Lockers and a Cloud Platform: Challenges and Solutions from the DDSLMS Project*.

Thư mục này có **bằng chứng của hai thách thức C2 và C3**, số đo trên hệ thống đang chạy, hình và nhật ký đọc tài liệu. Báo cáo hoàn chỉnh
(tiếng Anh, tiếng Việt) và các thí nghiệm còn lại chưa công khai. Code thí nghiệm viết cho `iot` ở commit `9eb7098`; chạy ngày 2026-11-30.

## Việc của thành viên

Mở, đọc từng nguồn và điền ba cột cuối của [NHAT-KY-DOC-TAI-LIEU.md](NHAT-KY-DOC-TAI-LIEU.md). Nguồn không đọc được thì bỏ khỏi báo cáo.

## Kết quả

| Nội dung | Kết quả | Dữ liệu |
|---|---|---|
| C2 trong phòng thí nghiệm: servo mở trước khi nắp mở hết | 0/210 lượt | `results/e2_runs.csv` |
| C2 nếu chỉ chờ một khoảng thời gian cố định | 94/210 lượt thả sớm | cột `timer_premature` |
| C2 trên tủ CAB-TU01, từ 04/11 | 23/23 phiên đúng thứ tự, có xác nhận đếm bước; 8 phiên có servo thật | `results/field_cab_tu01.csv` |
| C3 bản tin nhận được khi không mất mạng | 298/298 | `results/e3_summary.csv` |
| C3 bản tin nhận được khi mạng chập chờn (kết nối bị cắt nhiều lần) | 284/297 (95,6 %) | `results/e3_summary.csv` |
| C3 bản tin nhận được khi broker liên tục tắt | 50/150 (telemetry QoS 0, không lưu đệm khi mất broker) | `results/e3_summary.csv` |
| C3 sự kiện mất kết nối, khởi động lại, mất autopilot | 38 sự kiện, đều phát hiện được hoặc phục hồi | `results/e3_recovery.csv` |
| Một phần N3: đổi trạng thái đơn → ghi thông báo (phía máy chủ) | trung vị 5 ms, P95 39 ms (n = 417) | `results/field_latency.json` |
| Một phần N2: rơ-le đóng → máy chủ ghi kết quả | trung vị 0,20 s, P95 0,47 s (n = 81) | `results/field_latency.json` |
| Một phần N1: API, một máy khách gọi tuần tự | trung vị 53 ms, P95 101 ms (n = 300) | `results/api_latency.json` |
| Một phần N6: thăm dò mỗi phút | 38/38 lần trả lời | `results/availability.csv` |

Bốn dòng "một phần" **chưa phải** kết quả của yêu cầu phi chức năng tương ứng: N1 cần 100 phiên đồng thời (k6 trên staging), N2 cần cả chuỗi
trên tủ, N3 cần đo tới điện thoại, N6 cần một tháng.

## Chạy lại

Python 3.12, `pip install -r experiments/requirements.txt`, repo `iot` nằm cạnh `docs` (hoặc đặt `LOCKR_ROOT`).

```bash
cd experiments
python e2_release_sync.py 30     # C2, khoảng 22 phút
python e3_telemetry.py           # C3, khoảng 15 phút
```

Chân GPIO, autopilot (MAVLink tổng hợp), broker MQTT (`mini_broker.py`) và backend (`Relay` trong E2) là mô phỏng; code tủ và code drone là code
sản phẩm. Hai script trên không chạm tủ thật, drone hay production. `field_query*.sql` chỉ đọc, do nhóm tự chạy; `api_latency.py` và
`availability_probe.py` gọi GET tới API đang chạy.
