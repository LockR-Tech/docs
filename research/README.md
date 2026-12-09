# Research Component

Đề tài theo hướng dẫn R3' của GVHD: *Integrating Drones, IoT Smart Lockers and a Cloud Platform: Challenges and Solutions from the DDSLMS Project*.

| File | Nội dung |
|---|---|
| [Research_Component_Report_LockR.docx](Research_Component_Report_LockR.docx) · [.pdf](Research_Component_Report_LockR.pdf) | Báo cáo tiếng Anh (bản nộp), 26 trang |
| [Research_Component_Report_LockR_VI.docx](Research_Component_Report_LockR_VI.docx) · [.pdf](Research_Component_Report_LockR_VI.pdf) | Bản tiếng Việt, cùng số liệu |
| [NHAT-KY-DOC-TAI-LIEU.md](NHAT-KY-DOC-TAI-LIEU.md) | 19 nguồn; thành viên đọc và điền ba cột cuối |
| [experiments/](experiments/README.md) | Script, dữ liệu thô, cách chạy lại; báo cáo dựng lại bằng `build_report.py`, `build_report_vi.py` |
| [figures/](figures/) | Hình (Anh, Việt) và nguồn Mermaid |
| [DDSLMS_R3_Applied_Research_Guideline.pdf](DDSLMS_R3_Applied_Research_Guideline.pdf) · [DDSLMS_Liturature Review.pdf](DDSLMS_Liturature%20Review.pdf) | Hướng dẫn R3' và hướng dẫn tổng quan tài liệu của GVHD (đề tài và các thách thức C1–C7) |
| [SEP490_Research_Guideline.docx](SEP490_Research_Guideline.docx) · [SEP490_Research_Component_Report_v2.docx](SEP490_Research_Component_Report_v2.docx) | Hướng dẫn và mẫu báo cáo Research Component của môn SEP490 |

Code thí nghiệm viết cho `iot` `9eb7098` và `backend` `5fd0c30` (bản đầu); số "sau khi sửa" đo trên sản phẩm đã sửa: `iot` `0a0893d` ([#55](https://github.com/LockR-Tech/iot/pull/55)), `backend` `cd68147` ([#159](https://github.com/LockR-Tech/backend/pull/159)) và `3bdbe24` ([#160](https://github.com/LockR-Tech/backend/pull/160)). Chạy ngày 2026-11-30.

## Việc nhóm còn phải làm trước khi nộp

1. GVHD xác nhận mục 1–4 và các tiêu chí (thí nghiệm đã chạy trước khi xác nhận; tiêu chí đổi thì chạy lại).
2. Mỗi nguồn có một thành viên mở, đọc và điền nhật ký; 6 nguồn đánh dấu † mới xem tóm tắt, không đọc được thì bỏ.
3. Xác nhận phần khai báo dùng AI (phụ lục D), chép vào Report 2 mục 8 và Report 7 mục VIII.3; thêm việc nghiên cứu vào WBS của Report 2.
4. Đo nốt N1 (k6 trên staging), N2 (cả chuỗi trên CAB-TU01), N3 (tới điện thoại), N6 (một tháng).

## Kết quả chính

| Thách thức | Kết quả | Dữ liệu |
|---|---|---|
| C1 lệnh nắp gửi lặp, trễ, thừa (T1–T4) | 0/120 lượt chạy thừa; không lớp chặn nào: 90/120 | `results/e1_runs.csv` |
| C1 khởi động lại khi mất vị trí (T6), cửa ô nhận lệnh lặp (T8) | bản đầu 30/30 mỗi loại; sau khi sửa 0/30 | `results/e1_runs*.csv` |
| C2 servo mở trước khi nắp mở hết | 0/210 lượt; chờ cố định thì 94/210 thả sớm | `results/e2_runs.csv` |
| C2 trên tủ CAB-TU01 từ 04/11 | 23/23 phiên đúng thứ tự; 8 lần servo thật | `results/field_cab_tu01.csv` |
| C2, C3 chuyến giao 04/12/2026 (đơn #251, đơn DEMO) | servo nhả 1.87 s sau khi máy chủ ghi nắp mở; tin trả lời của tủ tới trễ 41–62 s nên kiện chờ, không thả sớm; tin của drone tới máy chủ 0.24–1.43 s; không có điểm telemetry thật nào (139/139 điểm do bộ mô phỏng) | `results/field_flight.json` |
| C3 telemetry khi bình thường / mạng chập chờn / broker tắt | 298/298 · 284/297 · 50/150; 38 sự kiện mất kết nối đều phục hồi | `results/e3_*.csv` |
| C4 webhook gửi lại lần lượt | 0/100 bị ghi hai lần | `results/e4_runs.csv` |
| C4 webhook trùng đến cùng lúc (PostgreSQL 16) | bản đầu: tiền ghi hai lần 1/60, sự kiện lặp 30/60; sau khi sửa 0 và 0 | `results/e4_runs*.csv` |
| C5 token Bluetooth dùng lại | 0 lần mở trái phép / 3100; sau khởi động lại trong hạn token: bản đầu 100/100, sau khi sửa 0/100 | `results/e5a_*.csv` |
| C5 khoá PIN, trước bản sửa | 0/100 ô bị khoá sau 7 mã sai; ở kiosk mọi mã đều được tra | `results/e5c_runs.csv`, `e5d_runs.csv` |
| C5 khoá PIN, sau bản sửa ([backend #159](https://github.com/LockR-Tech/backend/pull/159)) | 100/100 ô; kiosk dừng sau 5 mã ở 300/300 lượt; production: dừng ở mã thứ 5 | `results/e5c_runs_fixed.csv`, `e5d_runs_fixed.csv`, `prod_lockout.json` |
| C5 khoá PIN, từ 09/12/2026 ([backend #184](https://github.com/LockR-Tech/backend/pull/184), F2-G15) | trong lúc chặn vẫn kiểm mã nhưng chậm lại (một mã mỗi lúc, đợi 20 giây sau mỗi mã sai), mã đúng vẫn mở; kiểm bằng unit test, E5d chưa đo lại | `backend` `IotServiceTest`, `CodeGuessGuardTest` |

Các số đo một phần N1, N2, N3, N6 nằm ở bảng 23 của báo cáo; chúng **chưa phải** kết quả của yêu cầu phi chức năng tương ứng.
