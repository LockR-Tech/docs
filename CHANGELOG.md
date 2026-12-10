# Changelog

Mỗi thay đổi ở repo docs thêm **một dòng** vào ngày tương ứng (mới nhất ở trên). Ghi mã gap/SEC/ADR nếu có.

## 2026-12-10

- flow-2 F2-G16: kiosk gửi hàng bỏ mã bỏ hàng ở màn "Ô đã mở", nhắc chỉ khi bấm "Đã bỏ hàng xong" mới gửi mã cho người nhận, màn hoàn tất chỉ cách gửi lại thư; tom-tat-luong-nghiep-vu § 2; STATUS § 3. Nhánh `fix/f2-g16-an-ma-bo-hang` (iot, frontend, backend), chưa PR.
- flow-2 F2-G16 (mới), chay-he-thong-cuc-bo (§ Kiosk › Bảng thử kiosk ảo: thêm tình huống `gui-tai-kiosk`, 10 tình huống), tom-tat-luong-nghiep-vu § 2 (thêm đường tạo đơn gửi tại kiosk; bước 4 sửa theo F2-G14 — người gửi không thấy mã lấy hàng), STATUS § 5: kiosk tạo đơn gửi hàng cho người khác ngay tại tủ — công tắc *Thuê ô cất đồ / Gửi hàng cho người khác* ở màn thông tin đơn, người nhận (SĐT + email bắt buộc), thời gian giữ hàng theo `app.order.send-*`, chặn gửi cho chính mình, chỉ ô tiêu chuẩn, trả VietQR rồi bỏ hàng; người gửi không thấy mã lấy hàng. Đã merge: iot #68, frontend #168, backend #198, docs #195.
- flow-1 F1-G25 → đã merge (iot #65, backend #197, frontend #165, docs #191), thêm mốc "Drone đã về trạm" ở *Nhật ký vị trí bay* với người xác nhận (KTV drone / KTV tủ ở trạm / admin kèm tên, hoặc hệ thống), CSV thêm `confirmed_by`; STATUS § 3.
- flow-3 F3-G26, STATUS § 5: kiosk — màn "Ô đã mở" (bỏ hàng xong / kết thúc hay tiếp tục thuê) nhắc đóng cửa và tự về màn chính (20 giây sau khi cửa đóng, 60 giây không chạm), đơn giữ nguyên ([iot #67](https://github.com/LockR-Tech/iot/pull/67), [frontend #166](https://github.com/LockR-Tech/frontend/pull/166)).
- chay-he-thong-cuc-bo (§ Kiosk › Bảng thử kiosk ảo): tình huống quên đóng trúng ô drone ⇒ bảng thử báo ngay lượt này không có phiếu (máy chủ bỏ qua ô drone, F3-G27).
- flow-1 F1-G25 (mới), drone-telemetry-contract § 2.1 (`battery.percentSource`), § 4 (vị trí / tốc độ lưu ở `drone_devices`, bán kính đáp 3 m), STATUS § 3: Pi ước tính % pin theo điện áp khi Pixhawk không báo (`BATTERY_CELLS`, 4S 16,8 → 14,0 V), lưu vị trí cuối / tốc độ / nguồn % pin của drone cả lúc đứng yên (không lưu độ cao), bảng *Nhật ký vị trí bay* bỏ cột độ cao và tốc độ (chỉ giữ pin, đơn DEMO ghi pin lúc cất cánh), bản đồ theo dõi trên web có nút xem toàn màn hình.
- flow-1 F1-G24 (mới), § 3.5 (15a, đơn DEMO), § 3.6 (nhật ký thao tác, KTV drone), STATUS § 3: đơn DEMO không còn tự xác nhận drone đã về trạm — KTV / KTV tủ ở trạm / admin phải bấm, quá 30 phút báo sự cố như đơn thật; nhật ký và thẻ app KTV ghi rõ người xác nhận; nhật ký thao tác web có nhãn cho chặng bay về, cân kiện, duyệt chênh cân, trạng thái chặng về không còn hiện "Đã trả kiện"; bán kính "Drone đáp đúng tủ" (tủ nhận + trạm về) thành số thập phân 0,3–3 m, mặc định 3 m (drone-telemetry-contract § chặng).
- architecture § 3 (dòng Trạm thử kiosk ảo): backend phải nhận origin `https://api.locker-drone.tech` trong `APP_CORS_ALLOWED_ORIGINS` — thiếu thì kiosk của trạm thử bị 403 khi nhập mã / gửi OTP (đã thêm vào .env VM 10/12, F3-G27).
- research (EN + VI docx/pdf, `report_refs.py`, `build_report*.py`, `NHAT-KY-DOC-TAI-LIEU.md`, `README.md`): bỏ nguồn `Zou et al. (2024)` lỗi HTTP 403 còn 18 tài liệu; cập nhật mục 3, Bảng 7 (thêm đối chứng C2 hẹn giờ và C5 token Ed25519), chú thích Bảng 11/20/22 và giải thích cửa sổ 150 s; làm rõ nắp trượt CAB-TU01 trượt được và drone S550 bay được; cập nhật `Record of Changes` (Trần Kim Nhã 09/12, Trương Nguyễn Thái Bình 10/12) và bổ sung 3 ảnh thực tế (kiosk, thanh trượt nắp, drone `DRONE-S550-07`) vào Phụ lục C.
- chay-he-thong-cuc-bo (§ Bảng tra nhanh, § Kiosk › Bảng thử kiosk ảo), architecture § 3, STATUS § 3: trạm thử kiosk ảo trên VM (F3-G27, nhánh `test/f3-g27-kiosk-ao-gon`) — link công khai `/thu-kiosk/` không mật khẩu, container `lockr-thu-kiosk` chạy sẵn mọi tủ ảo trừ CAB-TU01 (mỗi tủ một `main.py` thật, phần cứng giả), kiosk + bảng thử một trang, nhiều người mỗi người một tủ; tủ demo dùng MAC demo đã gán ⇒ thay container `lockr-demo-sim`; cài / gỡ bằng `iot/tests/kiosk-thu/vm/cai-tren-vm.sh`; `Chay-thu-kiosk.cmd` mở link, `cuc-bo` = chạy trên máy mình. Đã cài lên VM 10/12: 20/21 tủ Hoạt động (tủ 8 chưa gán), container ~820 MB.
- chay-he-thong-cuc-bo (§ Kiosk › Bảng thử kiosk ảo), STATUS § 3: bảng thử kiosk ảo bản gọn (F3-G27, nhánh `test/f3-g27-kiosk-ao-gon`) — công cụ chỉ còn tủ ảo + tình huống, không đăng nhập / tạo đơn / lưu mật khẩu; chọn tủ ở thanh trên; Chuẩn bị → Bắt đầu ⇒ ô mở đầu tiên được đóng ngay hay giữ mở; tự chấm theo cửa và trạng thái ô, đơn / phiếu / thông báo người thử tự xem; tủ có bộ điều khiển khác ⇒ "Tủ đang bận" (bỏ chế độ gắn vào).
- chay-he-thong-cuc-bo (§ Bảng tra nhanh, § Kiosk › Bảng thử kiosk ảo), STATUS § 5: bảng thử kiosk ảo `iot/tests/kiosk-thu` (F3-G27, [iot #63](https://github.com/LockR-Tech/iot/pull/63)) — bấm `Chay-thu-kiosk.cmd` ⇒ kiosk + bảng chọn 9 tình huống lấy / gửi / thuê, đóng cửa ngay hay quên đóng, mã sai, tự chấm; chỉ giả lập phần cứng: tủ ảo chạy `main.py` thật của Pi với khoá / cảm biến cửa giả, MAC ảo cố định `02:4C:4B…` admin gán vào tủ một lần (đã gán mọi tủ ảo trừ tủ 8); mỗi tủ một người thử (tin "có mặt" trên broker); đơn mặc định tự đặt trên app, giữ công cụ tạo giúp; nhận tài khoản demo hoặc tài khoản thật. Đã chạy thật trên tủ ảo 4: mọi mục tự kiểm đạt.
- controller-wiring-guide § 4.7: màn hình kiosk từ xa — chuột của người xem luôn hiện khi rê lên màn tủ để chỉ trỏ khi chia sẻ trong buổi họp (trang noVNC trên Pi chèn CSS, vì wayvnc không gửi hình con trỏ nên noVNC gốc giấu chuột); màn hình tủ thật không đổi. Refs: F3-G28.
- STATUS § 5, flow-3 F3-G28, controller-wiring-guide § 4.7: màn hình kiosk từ xa đã kiểm trên CAB-TU01 — Pi tự cài sau merge iot #61 (link lên khoảng 9 phút sau), bắt tay VNC không mật khẩu, thấy đúng màn kiosk; bỏ hai rủi ro chưa kiểm (wayvnc `--disable-input`, SSH ra cổng 22). Refs: F3-G28.
- 03-hardware/controller-wiring-guide § 4.7 (mới), 01-overview/architecture § 3, flow-3 F3-G28 (mới), STATUS § 5: xem màn hình kiosk của tủ thật từ xa — link công khai `https://api.locker-drone.tech/man-hinh-tu01/` (chỉ xem, không mật khẩu): Pi chạy wayvnc riêng `--disable-input` → noVNC → SSH ngược ra VM (user `tu-man-hinh` chỉ mở được `127.0.0.1:16080`), Nginx `/man-hinh-tu01/`; Pi tự cài qua `pi-auto-update.sh` (không cần ở cạnh tủ), nối ra máy chủ bằng khoá máy của Pi; iot `scripts/pi-vnc-chi-xem.sh`, `scripts/pi-auto-update.sh`, `scripts/may-chu-man-hinh-tu.sh`, `tools/xem-man-hinh-tu`. VM đã cài 10/12 (thử cả chặng VM bằng khoá tạm: link, websocket, giới hạn user đều đúng), [iot #61](https://github.com/LockR-Tech/iot/pull/61); Pi tự cài khi bật lại — chưa kiểm trên tủ.
- flow-1 F1-G23 (mới, đã lên production: [backend #195](https://github.com/LockR-Tech/backend/pull/195), [frontend #164](https://github.com/LockR-Tech/frontend/pull/164), [mobile #183](https://github.com/LockR-Tech/mobile/pull/183)), § 3.5 (15a, 17), § 3.6, F1-G22 → đã lên production, STATUS § 3 → § 5 (F1-G22, F1-G23): đơn drone hết hạn chuyển về quầy làm như đơn gửi tủ (thẻ *Đồ đã chuyển về quầy* ở màn theo dõi, người đặt mở *Nhận đồ tại quầy*), KTV tủ phụ trách trạm về xác nhận được drone đã về (tab *Kiểm tra tủ*, `/api/locker-technician/drone-orders/returning`, `…/{id}/return-confirmation`, thông báo `DRONE_RETURN_STATION`)
- flow-1 F1-G22 (mới), F1-G21 → đã lên production, § 3.6, STATUS § 3 / § 5: rà soát luồng đơn drone — người gửi cho người khác không bị mời ra tủ ở màn theo dõi và chi tiết đơn quá hạn, bản đồ app mở từ lúc khởi phóng tới hết chặng bay về (drone hiện ngay, đậu ở trạm), web admin bỏ bản tin vị trí cũ / sai chặng, nhật ký hành trình có icon drone (cả *Đơn hàng › Lịch sử trạng thái*), người nhận có tài khoản nhận bản tin `/user/queue/orders`, thông báo chặng về loại `DRONE_RETURN_FLIGHT` cho KTV drone, đơn đã hoàn tất vẫn ở tab Điều phối tới khi drone về, đơn DEMO có Pi tắt không còn quá hạn giả. Code + test xong trên nhánh `fix/f1-g22-ra-soat-luong-drone`, chưa PR.

## 2026-12-09

- flow-1 F1-G21 (mới), § 3.5 (15a), § 3.6, STATUS § 3: drone bay về trạm hiện trên mọi bản đồ đơn drone (vị trí trực tiếp hoặc ước theo thời gian, đậu ở trạm khi đã xác nhận về), người gửi cho người khác không thấy sheet / thông báo "vui lòng ra nhận" (thông báo trung tính `audience = SENDER`), nhật ký hành trình admin lấy ghi chú làm tiêu đề, mốc chặng về ghi `DRONE_RETURN` (V46 sửa dòng cũ), "Chi tiết đơn nhận" và "Hàng chờ nhận" tự cập nhật. Code + test xong trên nhánh `fix/f1-g21-drone-bay-ve-va-thong-bao`, chưa PR.
- rp1–rp6, F1-G19, F1-G20, F2-G14, F2-G15, F3-G24–G27: đồng bộ các luồng mới vào report. rp1 FE-06 bỏ Delegate Pickup (thay "Remind To Close Box Door"), FE-07 thêm xác nhận drone về trạm, FE-11 thêm phiếu tự động cửa quên đóng, LI-10, vẽ lại Figure 6.1. rp2 sửa WBS 4.3.1, 4.3.2, 4.5.2, 5.3. rp3 bỏ ủy quyền lấy hàng (3.2.14, 3.2.16, BR-24, bảng màn hình), thêm UC37–UC38, mục 3.6.12 Process Guides, các bước mới ở 3.2.7, 3.2.17, 3.2.28, 3.3.4, 3.3.7, 3.4.1, 3.5.1, 3.5.2, 3.6.6, 3.6.7, 3.6.10, BR-101–BR-106, MSG53–MSG58 (MSG21/23/24 thay câu cũ của khoá mã và QR kiosk), trạng thái RETURNING / DOOR_LEFT_OPEN; vẽ lại use case, context, 4 screen flow; Project Tracking hủy dòng Kiosk QR Login và Delegated Pickup, thêm 5 dòng WBS. rp4 thêm 3.14 Pickup Address Lookup, 3.18 Drone Return to Station, 3.21 Door Left Open Alert and Ticket, sửa Send Parcel / kiosk, ERD iot_db, order_db.
- rp3, rp6: ảnh màn hình mới chụp từ production bằng tài khoản demo (không mock): phiếu cửa quên đóng RPT-97 do hệ thống tự mở rồi KTV hoàn tất, drone LR-DRN-05 bay về trạm và KTV xác nhận pin 78 %, lỗi gửi cho chính mình, kiosk nhắc đóng cửa và kiểm mã chậm lại (kiosk chạy cục bộ trỏ API production, tủ demo HCM-Q10-01 giả lập bộ điều khiển), trang Quy trình xử lý. Chụp lại 3 ảnh rp3 lỗi: Finished orders (lọc "Hoàn tất" — app hiện mã lý do huỷ dạng số "4"), Locker detail (tủ demo HCM-Q1-02, dời ô drone #1 khỏi vị trí màn kiosk), Knowledge documents (51/51 sẵn sàng).
- rp6 Report 6: bỏ context diagram và các workflow/activity diagram; thêm Process Guides (3.1), WF1 phần G drone về trạm, WF2 nhắc đóng cửa, kiểm mã chậm lại, từ chối gửi cho chính mình, WF3 phần G phiếu cửa quên đóng; tên hệ thống ghi DDSLMS.
- rp5 Report 5: chạy thật 12 lớp unit test của luồng mới (174 test, pass hết, backend 9407b1a); thêm F041–F046 vào dữ liệu Unit Test, module 54–57 vào dữ liệu Test Report (13 case đã chạy trên production 09/12, 7 case Pending "Not run yet"), BleOrderAccessServiceTest đổi theo tên test mới. Chưa ghi vào file Excel vì Excel trên máy đang kẹt Activation Wizard.
- rp1–rp6: tiêu đề Table of Contents / List of Figures / List of Tables không còn vào mục lục; List of Figures / List of Tables chia theo Heading 1 + Heading 2 (trường TC ẩn ở heading có hình/bảng, `TOC  F|T 	 "<caption>,3"`).
- rp2 Report 2: gộp bản trên nhánh (đánh số lại hình/bảng, Record of Changes rút gọn, FE-19, bỏ SMS, Pi 4/Pi 5, WBS lưu kho) với phần Research của main: WBS 9 Research Component (R3), dòng Research Component ở bảng phân công, mục 7 Use of AI Tools và dòng Record of Changes ngày 08/12/2026 (Lê Thị Yến Vi).
- rp4 Report 4 (bản chính; xoá bản v2, v3): thêm mục 1.2 IoT Hardware Wiring Design, vẽ theo phong cách bản "Sơ đồ tổng quan tủ CAB-TU01" (`sdd-assets/_generator/gen_iot_svg.py`, chữ tiếng Anh, Pi tủ = Pi 4): sơ đồ khối có màn kiosk nối Pi qua HDMI + USB, bố trí ô có màn kiosk ở ô không khoá, header 40 chân, khoá + relay, mạch kích C1815, breadboard mạch transistor, driver TB6600 + NEMA 17, nối dây Pi 5 trên drone (Pixhawk, camera, servo MG996R), mỗi hình kèm một bảng; Package Diagram đổi số 1.2 → 1.3; PDF 133 trang.
- rp4 Report 4: 27 class diagram dàn lại theo tầng cố định (`sdd-assets/_generator/cls_grid.py`): Controller/Scheduler → Service → Service phụ → Repository/Client/Interface → Entity, hai microservice đặt thành hai cụm; mỗi mũi tên thẳng hoặc gấp đúng 1 lần, không chồng, không chạm (assistant còn 1 chỗ cắt bắt buộc); PDF 127 trang.
- rp4 Report 4: Logical ERD → Physical ERD, sinh lại 10 ERD từ Flyway migration thật (PGlite, `sdd-assets/_generator/erd/gen_erd.py`): thêm bảng/cột ràng buộc bảo trì (start/end date, KTV thay thế, nghiệm thu admin) và lưu kho (`storage_handovers`, giai đoạn lưu kho, OTP phiếu), các bảng mới của hệ thống, sửa ảnh locker_db bị cắt; bảng mô tả sinh lại khoá từ schema. Class diagram vẽ lại theo tầng (`cls_layout.py`): ký hiệu UML (association / dependency / realization), mũi tên giữa ô, không chồng, chữ ký dài xuống dòng; PDF 128 trang.
- rp4 Report 4: sơ đồ kiến trúc 1.1 về lại màu logo như bản cũ (giữ bố cục); sơ đồ package mobile + Table 1.2.3 bỏ `delegations`, thêm `onboarding`; bỏ Conceptual ERD (đánh lại số 2.1); Detailed Design sinh lại theo code hiện tại — bỏ Kiosk Login by QR, thay "Delegate Pickup" (đã gỡ ở F3-G15) bằng "Reset PIN and Send Pickup Code to Receiver", viết lại Periodic Inspection (ràng buộc lập lịch, admin nghiệm thu / leo thang, KTV thay thế kỳ quá hạn), Locker Incident Ticket chặn khách báo ô đang bảo trì (F3-G25), thêm 3.27 Overdue Parcel Retrieval, Storage and Handover (F2.09); chú thích hình/bảng nghiêng xám như rp1–3, đoạn căn trái → căn đều (trừ cột Method và cột người phụ trách), "Lock.R" → DDSLMS; dựng lại docx + PDF 115 trang.
- flow-2 F2-G14, STATUS § 5: lỗi đơn gửi hàng lấy ở tủ (kiosk, app, Bluetooth, tem QR) kẹt "Đang trong tủ" vì iot-service chốt đơn bằng tài khoản người gửi, bị chặn từ F2-G14 — sửa bằng đường nội bộ `POST /internal/orders/{id}/picked-up`; đơn đã kẹt admin chốt tay. Đã lên production (backend #191).
- flow-3 F3-G27 (mới), F3.10, STATUS § 5: cửa ô mở quá mốc "Báo cửa ô quên đóng sau" ⇒ tự mở phiếu sự cố "Cửa ô quên đóng" (`DOOR_LEFT_OPEN`) giao KTV phụ trách tủ, báo KTV + admin; ô trống chờ kiểm tra tới khi KTV hoàn tất (ảnh không bắt buộc, chặn hoàn tất khi cảm biến còn báo mở); ô có đồ khách vẫn lấy, trả ô thì chờ kiểm tra. Đã lên production (backend #189, frontend #158, mobile #177).
- F1-G19 sửa sau review (không đổi tài liệu luồng): app KTV để trống ô % pin khi bấm "Drone đã về trạm" (trước điền sẵn pin đang lưu, thường là pin lúc phóng ⇒ drone pin yếu vẫn về Sẵn sàng); nhật ký tủ không ghi drone tự chuyển "Đang bay về trạm" / về trạm như thao tác người (quá hạn ⇒ Lỗi vẫn ghi). Sơ đồ quy trình "Drone bay về trạm" lên v2, tri thức KTV drone sửa câu "điền sẵn" — đã lên production (backend #190, frontend #159, mobile #178).
- flow-1 F1-G19, F1-G20 (mới), § 3.1, § 3.5, § 3.6, F1.07, STATUS § 3, sơ đồ `drone-status.mmd` (RETURNING đã có code, bỏ LANDED): drone bay về trạm nhà sau khi thả hàng — KTV đã phóng chuyến / admin / telemetry / giả lập DEMO xác nhận đã về kèm pin, quá `drone-return-timeout-minutes` (30 phút) ⇒ drone lỗi + phiếu sự cố; tra địa chỉ điểm lấy hàng qua máy chủ, nút "Thử lại". Code + test xong trên nhánh `feat/f1-g19-drone-quay-ve-tram`, chưa PR. Đã render lại `drone-status.pdf`.
- flow-3 F3-G26 (mới), STATUS § 5, architecture (RabbitMQ, Feign iot → locker), controller-wiring-guide § việc còn lại: cửa ô quên đóng — kiosk nhắc đóng cửa tới khi cảm biến báo đóng, iot-service báo sau mốc `app.iot.door-left-open-alert-seconds` (migration V11), locker-service gửi `locker.door.left-open` cho KTV phụ trách tủ và người có đơn giữ ô, không giao ô trống đang mở cửa (`BOX_DOOR_OPEN`), cảnh báo KTV gồm cả ô có đồ mở quá lâu. đã lên production (backend #186, iot #60, frontend #155, mobile #174).
- rp5 (Test Report xlsx, Test Documentation docx/pdf) và research (báo cáo Research EN/VI docx/pdf, README): mô tả khoá mã theo F2-G15 — Report 5 sửa yêu cầu mô-đun 15 "Pick Up Parcel at Kiosk", kết quả mong đợi TC15-04, bảng 1.1 và Record of Changes; báo cáo Research sửa đoạn C5 (§4.4, bảng giải pháp, giới hạn phân tích, bảng quyết định): từ 09/12 trong lúc chặn mã vẫn được kiểm chậm lại và mã đúng vẫn mở, E5d chưa đo lại. Test Documentation dựng lại nên dòng TC51-13 bảng 5.3 khớp ghi chú đã sửa ở #161.
- flow-2 F2-G15 (mới), bước F2.07, STATUS § 2 SEC-10 và § 5: kiosk / ô đang tạm khoá vì nhập sai 5 lần — mã vẫn được kiểm nhưng chậm lại (một mã mỗi lúc, đợi 20 giây sau mỗi lần sai), mã đúng vẫn mở; trước đây từ chối cả mã đúng tới hết thời gian khoá — đã lên production (backend #184).
- flow-2 F2-G14 (mới), STATUS § 5: gửi hàng — bỏ hàng xong chỉ người nhận xem được mã lấy hàng và mở ô (người gửi không nhận mã qua API, "Đổi mã PIN", thông báo; không chốt "đã lấy" thay người nhận); không cho tạo đơn gửi cho chính mình (`SEND_TO_SELF`) — đã lên production (backend #183, frontend #154, mobile #173).

## 2026-12-08

- rp5: TC15-03, TC15-04 và yêu cầu module 15 "Pick Up Parcel at Kiosk" theo bản sửa khoá PIN ngày 30/11/2026 — sai 5 mã thì chặn nơi nhập (kiosk, theo địa chỉ gọi) 15 phút, kể cả mã đúng, không khoá ô; cột Note ghi lý do sửa và lần kiểm trên hệ thống thật ngày 30/11. Sửa ở Excel, Test Documentation (Bảng 1.1, Record of Changes, PDF), generator và `r5data.json`; kết quả, ngày, người test giữ nguyên.
- research, rp2: báo cáo Research Component (EN + VI) gộp RQ2 và RQ3 thành một câu hỏi theo hướng dẫn (1–2 RQ); bỏ các ô "To be measured" ở Bảng 23, phần chưa đo nêu ở mục 6.3; Bảng 24 dẫn tới test case có sẵn của Report 5 (TC11-04, TC15-03/04, TC26-07, TC44-03/04, TC45-03/04, TC47-06) cùng thí nghiệm E1–E5; backend ghi là 10 dịch vụ nghiệp vụ sau gateway và discovery. Report 2 thêm WBS 9 Research Component, dòng Research Component ở bảng phân công và mục 7 Use of AI Tools; Phụ lục D và Bảng 5 của báo cáo trỏ về đó.
- flow-3 F3-G24: kho tri thức trợ lý xếp nhóm hướng dẫn "Quy trình xử lý" (`admin-processes`) vào tài liệu màn hình quản trị chung — trước đó bước kiểm tra chặn việc nạp lại kho trên prod ([backend #182](https://github.com/LockR-Tech/backend/pull/182)).
- flow-2 F2-G13 (mới), STATUS § 5: app hiện hình drone cho đơn "Gửi hàng" ở tủ thường — chỉ đơn `DRONE_DELIVERY` dùng hình drone. Đã lên production ([mobile #172](https://github.com/LockR-Tech/mobile/pull/172), [APK build 150](https://github.com/LockR-Tech/mobile/releases/tag/apk-1.0.0-150)).
- flow-3 F3-G25, STATUS § 3 → § 5: màn "Báo ô tủ hư" ở kiosk hiện đúng trạng thái từng ô, ô đang bảo trì không chọn được; backend từ chối phiếu của khách cho ô đang ngưng dùng / vệ sinh (`BOX_UNDER_MAINTENANCE`) — đã lên production ([backend #181](https://github.com/LockR-Tech/backend/pull/181), [iot #59](https://github.com/LockR-Tech/iot/pull/59), [frontend #153](https://github.com/LockR-Tech/frontend/pull/153), [mobile #172](https://github.com/LockR-Tech/mobile/pull/172)).
- research: báo cáo Research Component (EN + VI, bản M 08/12/2026) thêm chuyến giao drone ngày 04/12/2026 (đơn #251) vào hồ sơ thực địa mục 5.2.2 (Bảng 15: nắp mở → servo, tin trả lời của tủ tới trễ) và 5.2.3 (tin của drone; đơn DEMO nên không có telemetry thật); sửa 5.4, 6.3, 6.5 cho khớp; số liệu từ `field_query_flight.sql` (chỉ đọc, không lấy toạ độ) qua `field_flight.py`.

## 2026-12-07

- flow-3 F3-G23, STATUS § 5: ô chọn "Trạm Kiosk" trong biểu mẫu tạo kế hoạch kiểm tra (web admin › Bảo trì & sự cố tủ Kiosk) có ô tìm theo tên, mã tủ hoặc địa chỉ, gõ không dấu; hộp thoại "Chi tiết & Lịch sử" có nút "Ghi nhận kiểm tra" ở lượt kiểm tra mới nhất đang chờ ghi nhận — đã lên production ([frontend #150](https://github.com/LockR-Tech/frontend/pull/150)).
- flow-3 F3-G22, STATUS § 5: khách xem lại câu trả lời của Lock.R cho đánh giá ngay trong trang đơn (khung "Phản hồi từ Lock.R"; API đánh giá của khách trả thêm `adminReply`, `repliedAt`); web admin › Phản hồi › Báo cáo sự cố có nút "Chi tiết" mở hồ sơ xử lý của phiếu — đã lên production ([backend #178](https://github.com/LockR-Tech/backend/pull/178), [frontend #149](https://github.com/LockR-Tech/frontend/pull/149), [mobile #169](https://github.com/LockR-Tech/mobile/pull/169)).
- flow-3 F3-G24 (mới), STATUS § 5, huong-dan-giao-dien § Sơ đồ quy trình xử lý: trang "Quy trình xử lý" theo vai trò trên web admin và app (`processes.json`, 34 quy trình), nút "Xem quy trình" tại màn hình có tình huống; luật cập nhật sơ đồ khi đổi luồng / nút / route. Đã lên production ([frontend #152](https://github.com/LockR-Tech/frontend/pull/152), [mobile #171](https://github.com/LockR-Tech/mobile/pull/171), [APK build 145](https://github.com/LockR-Tech/mobile/releases/tag/apk-1.0.0-145)).
- rp5 Report 5: căn chỉnh `Report5_Test Documentation_LockR` (docx/pdf), `Report5_Test Report_LockR.xlsx` (v1.2, 53 mô-đun) và `Report5_Unit Test_LockR.xls` theo template, xuất lại biểu đồ thống kê (Trương Nguyễn Thái Bình).
- flow-3 F3-G21, STATUS § 5: sửa 4 lỗi từ đợt kiểm thử Report 5 (sao đánh giá KTV, phiếu bị từ chối ở chi tiết KTV, giờ nhật ký IoT, ô ảnh xem trước trên web) — đã lên production ([backend #177](https://github.com/LockR-Tech/backend/pull/177), [frontend #148](https://github.com/LockR-Tech/frontend/pull/148), [mobile #168](https://github.com/LockR-Tech/mobile/pull/168)); rp5: ghi chú lỗi sao nói rõ app Android dùng chung widget.
- rp6 Report 6: chụp lại ảnh WF-01 → WF-04 trên production bằng tài khoản demo theo giao diện hiện tại (ẩn nút giả lập thanh toán khi chụp), viết lại các bước WF-03/WF-04 (ảnh bắt buộc khi báo sự cố, điều khiển & nhật ký tủ, KTV theo thiết bị, admin ghi nhận kiểm tra, KTV thay thế kỳ quá hạn, báo cáo sự cố drone từ admin), dựng lại docx + PDF 128 trang. rp5 Report 5: chạy lại unit test backend 06/12 (1.803 test), module đăng nhập kiosk đổi sang OTP, bỏ ca ủy quyền lấy hộ, thêm 7 module hồi quy chạy thật 06–07/12 (359 ca: 341 đạt, 9 lỗi, 9 chờ) (F3-G13, F3-G15, F3-G19, F3-G20).

## 2026-12-05

- STATUS § 5: menu trái web admin trên điện thoại là ngăn kéo trượt ra, không còn đè lên trang; mở bằng nút ☰ trên thanh đầu trang (F3-G15) ([frontend #146](https://github.com/LockR-Tech/frontend/pull/146)).
- flow-4 F4-G11, F4-G12, F4.05; STATUS § 1 L4, § 3 → § 5: trợ lý theo vai trò + đọc dữ liệu hệ thống và kho tri thức hỏi nhanh đã lên production ([backend #174](https://github.com/LockR-Tech/backend/pull/174), [mobile #165](https://github.com/LockR-Tech/mobile/pull/165), [frontend #145](https://github.com/LockR-Tech/frontend/pull/145)).
- flow-4 F4-G12 (mới), F4-G11, § 3 luồng chạy, § 4, F4.05; STATUS § 1 L4 + § 3: trợ lý trả lời theo vai trò đang dùng, tra dữ liệu hệ thống bằng công cụ chỉ-đọc theo vai trò, tab Hỏi trợ lý trên web admin; kho tri thức thêm 4 tài liệu hỏi nhanh theo vai trò (51 tài liệu, 165 câu đánh giá). Code ở local, chưa merge.

## 2026-12-04

- flow-3 F3-G20 (mới, đã làm), § 4 phân quyền + kiểm tra định kỳ, STATUS § 5, architecture: lịch kiểm tra theo KTV thiết bị, giao KTV thay thế cho 1 kỳ quá hạn, sửa dữ liệu production ([backend `013e402`](https://github.com/LockR-Tech/backend/commit/013e402), [frontend `fb445d4`](https://github.com/LockR-Tech/frontend/commit/fb445d4), [mobile `559c5c1`](https://github.com/LockR-Tech/mobile/commit/559c5c1)).
- Merge `origin/main` vào nhánh `docs/f3-g12-lap-dat-tu-trong-report` (xung đột CHANGELOG ngày 30/11: giữ cả hai).
- STATUS § 5: thẻ phiếu sự cố Kiosk / Drone — nhóm ảnh trống có ô giữ chỗ "Chưa có ảnh" cao bằng ảnh (F3-G17) ([frontend #143](https://github.com/LockR-Tech/frontend/pull/143)).
- STATUS § 5, tóm tắt luồng § 4: kiosk tự đồng bộ trạng thái ô, kết thúc thuê được đơn chưa xác nhận cất đồ; thẻ phiếu sự cố kiểu mới và dòng nhắc kế hoạch bảo trì mới hiện đúng số (F3-G17) ([iot #58](https://github.com/LockR-Tech/iot/pull/58), [frontend #140](https://github.com/LockR-Tech/frontend/pull/140), [#141](https://github.com/LockR-Tech/frontend/pull/141), [#142](https://github.com/LockR-Tech/frontend/pull/142)).

## 2026-12-03

- flow-3 F3-G19, STATUS § 5: nút "Tạm dừng bay ở trạm này" và dòng trạm đang dừng nằm trong khung thời tiết của chính trạm ([mobile #163](https://github.com/LockR-Tech/mobile/pull/163), [frontend #139](https://github.com/LockR-Tech/frontend/pull/139)).

## 2026-12-02

- flow-3 F3-G19, STATUS § 5: sửa sau khi lên — không mở thử ô bị báo sự cố mà còn hàng (`preFaultStatus` trong sơ đồ ô), nhật ký drone – tủ trên app chỉ tô đỏ dòng lỗi thật ([backend #172](https://github.com/LockR-Tech/backend/pull/172), [mobile #162](https://github.com/LockR-Tech/mobile/pull/162)).
- flow-3 F3-G19, STATUS § 5: đã lên production ([backend #170](https://github.com/LockR-Tech/backend/pull/170), [mobile #159](https://github.com/LockR-Tech/mobile/pull/159), [frontend #137](https://github.com/LockR-Tech/frontend/pull/137); ảnh HDSD [frontend #138](https://github.com/LockR-Tech/frontend/pull/138), [mobile #160](https://github.com/LockR-Tech/mobile/pull/160)).
- flow-3 F3-G19 (mới), STATUS § 3, architecture: quyền thêm cho KTV tủ (lý do huỷ lắp đặt, lệnh an toàn + nhật ký tủ khi giữ phiếu) và KTV drone (lịch sử chuyến bay, nhật ký drone ↔ tủ, đơn đã xong, tạm dừng bay ở trạm — chỉ admin mở lại); chạy nắp N vòng / chỉnh thông số nắp chỉ còn ADMIN. Không đổi checklist.

## 2026-12-01

- flow-1 F1-G18 (mới), STATUS § 5: nhật ký giao tiếp IoT chia bốn tab theo mục đích, gom theo đơn / lượt thử; API `drone-locker-logs/groups`. Không đổi checklist.
- flow-3 F3-G18 (mới), STATUS § 3: kiosk nhắc xem mục Nội dung cập nhật hoặc Spam khi nhập mã gửi qua email ([iot #57](https://github.com/LockR-Tech/iot/pull/57), [frontend #132](https://github.com/LockR-Tech/frontend/pull/132)); app chờ PR. Không đổi checklist.
- flow-3 F3-G17 (mới), STATUS § 5, admin-reporting-api: con số trên web admin bấm ra đúng danh sách, liên kết phiếu sự cố nhảy tới phiếu kể cả khi bấm lại; `from`/`to`/`orderType` cho danh sách phản hồi, `hours` cho lịch sử chặn bay. Không đổi checklist.

## 2026-11-30

- flow-1 gap F1-G16, STATUS § 3: camera drone qua Cloudflare Tunnel + link ký có hạn — code xong, còn cấu hình tunnel và khoá trên Pi / VM.
- flow-1 § 3.2 bước 8, § 3.3 bước 11, gap F1-G15 / F1-G16 / F1-G17 (mới), STATUS § 3: checklist lấy hàng tại nhà (cân + ảnh, phụ phí trả bằng QR, bớt hàng cân lại, không đồng ý ⇒ đóng đơn hoàn đủ, chữ ký, điểm bất thường), kiểm hàng ở trạm (ảnh nạp, lưu ý vận hành, cân lệch chặn phóng tới khi admin duyệt), nhật ký hiện mã đơn, kế hoạch camera drone qua Cloudflare Tunnel.
- rp3, rp4, rp5 (F3-G12, bổ sung): vẽ lại logical ERD locker_db (thêm locker_installations, locker_installation_checks, locker_installation_photos; dời technician_presences ra cột ngoài) ở SRS Figure 3.1.5.5 và SDD Figure 2.2.4; Unit Test thêm F039 LockerInstallationService (21 test) và F040 CabinetCommissioningService (8 test), tất cả pass khi chạy JUnit 30/11; Test Documentation cập nhật Figure 4.1, 4.2; sửa ô Notes của sheet Test Statistics. Không đổi checklist.
- rp1, rp3, rp4, rp5, rp6 (F3-G12): bổ sung chức năng lắp đặt & nghiệm thu tủ vào các report — Report 1 thêm "Install & Commission Locker" vào FE-05 + vẽ lại Figure 6.1; SRS thêm UC36–UC37, mục 3.3.12 (KTV tủ), 3.5.3 (màn gán bộ điều khiển trên kiosk), tab Lắp đặt ở 3.6.4, bảng màn hình / phân quyền, BR-28, BR-29, MSG44–MSG48, trạng thái tủ / hồ sơ, vẽ lại use case + screen flow KTV tủ và admin web (ảnh app chụp bằng widget test, dữ liệu giả); Project Tracking thêm WBS #78–#79; SDD thêm mục 3.22 (class, 2 sequence, đặc tả lớp) + 3 bảng locker_db, đánh số lại 3.22–3.26 thành 3.23–3.27; Test Report thêm module 46 (12 test case), Test Documentation thêm phạm vi kiểm thử; User Guide thêm Workflow 4 phần I. Không đổi checklist.
- STATUS § 2 SEC-11 (mới, đã vá), § 5, mqtt-contract § 2.2, ble-open-contract § 3, research/: webhook trùng cùng lúc chỉ ghi nhận một lần ([backend #160](https://github.com/LockR-Tech/backend/pull/160)); lệnh nắp / cửa và mã Bluetooth nhớ qua khởi động lại ([iot #55](https://github.com/LockR-Tech/iot/pull/55)); báo cáo Research cập nhật theo code đã sửa, sửa câu cũ trong bản tiếng Việt. Không đổi checklist.
- flow-3 F3-G15 (bổ sung), STATUS § 5: trang gửi hàng bằng drone cùng kiểu Thuê tủ, icon drone thay icon máy bay ở app / web / kiosk, hướng dẫn trang Bảo trì khớp kế hoạch định kỳ mới ([mobile #152](https://github.com/LockR-Tech/mobile/pull/152), [frontend #127](https://github.com/LockR-Tech/frontend/pull/127), [iot #54](https://github.com/LockR-Tech/iot/pull/54)).
- research/: thêm hướng dẫn R3' và hướng dẫn tổng quan tài liệu của GVHD, hướng dẫn và mẫu báo cáo Research Component của SEP490.
- STATUS § 2 SEC-10 (mới, đã vá), § 5, flow-2 F2.07, research/: khoá ô chống dò mã chạy lại và giới hạn theo nơi gọi ([backend #159](https://github.com/LockR-Tech/backend/pull/159)); báo cáo Research Component Anh + Việt và các thí nghiệm C1, C4, C5. Không đổi checklist.
- research/ (mới), STATUS § 5: Research Component — bằng chứng thách thức C2, C3 (script + dữ liệu thô), số đo một phần N1/N2/N3/N6, hình và nhật ký đọc tài liệu. Báo cáo hoàn chỉnh chưa công khai. Không đổi checklist.
- flow-4 § 4 + F4-G11, cau-hinh-dich-vu-ngoai § 11b, STATUS § 1/§ 5: bộ tài liệu chuẩn 47 tài liệu, công cụ nạp `sync_knowledge.py`, lọc vai trò trước khi so khoảng cách ([backend #158](https://github.com/LockR-Tech/backend/pull/158), [frontend #125](https://github.com/LockR-Tech/frontend/pull/125)).
- flow-3 F3-G16, STATUS § 5: mọi chỉ đường / bản đồ mở ngay trong app và web admin, không nhảy sang Google Maps ([mobile #151](https://github.com/LockR-Tech/mobile/pull/151), [frontend #124](https://github.com/LockR-Tech/frontend/pull/124)).
- business-settings § 3, STATUS § 5: trang Cấu hình nghiệp vụ lọc nhanh theo mục ([frontend #123](https://github.com/LockR-Tech/frontend/pull/123), F3-G14).
- ble-open-contract § 7, STATUS § 5: quét tem QR dán trên ô bằng nút quét ở trang chủ để mở ô của đơn ([mobile #150](https://github.com/LockR-Tech/mobile/pull/150), [frontend #122](https://github.com/LockR-Tech/frontend/pull/122), F3-G11).
- STATUS § 5, cau-hinh-dich-vu-ngoai § 10: nội dung chuyển khoản gửi sang app ngân hàng bỏ ký tự đặc biệt, danh sách app tự điền và điều khoản `dl.vietqr.io` ([mobile #148](https://github.com/LockR-Tech/mobile/pull/148), F2-G04).
- STATUS § 5, cau-hinh-dich-vu-ngoai § 11c, controller-wiring-guide § 4.5, pi-lockr-tu01: OTP số điện thoại trên kiosk lỗi vì mở ở `localhost`, chuyển sang `127.0.0.1` ([iot #53](https://github.com/LockR-Tech/iot/pull/53), F2-G09).

## 2026-11-28

- handoff (WF-04): báo cáo kết quả test lần 1 luồng bảo trì drone và tủ trên thiết bị thật OPPO CPH2473 + production (41/44 Passed, 3 Failed: `WF04-026`, `WF04-027`, `WF04-041`; 8 lỗi `BUG-WF04-01`..`08` gồm 2 blocker nhánh Drone FAIL & phân quyền chéo `locker-technician/reports`).

## 2026-11-27

- flow-3 F3-G15 (bổ sung), bảng vai trò: tài khoản admin kiêm vai trò khác đăng nhập app / kiosk được — phiên một lớp bỏ `ADMIN`, giữ các vai trò còn lại; làm mới phiên giữ mức quyền lúc đăng nhập; tài khoản chỉ `ADMIN` vẫn chỉ đăng nhập web + OTP.
- flow-3 F3-G15 (mới), STATUS § 5, tóm tắt luồng § 5, product, receiver-pickup-code, architecture: đổi vai trò, ngôn ngữ theo tài khoản, kiosk song ngữ, trợ lý tiếng Anh, mở app ngân hàng tự điền, gỡ ủy quyền lấy hộ, sửa lỗi ô / hết phiên / nút VI-EN.
- flow-3 F3-G16 (mới), STATUS § 3, architecture: tủ phải có KTV phụ trách mới nhận đơn mới (`acceptingOrders`/`orderPauseReason`, lỗi `LOCKER_NO_TECHNICIAN`), nhật ký thao tác (`admin.action.logged` → user-service `action_logs` V10, `/api/admin/audit-logs`), bản đồ app/web cùng nền Esri giữ 30 ngày, KTV drone vào ca = nhận việc lấy hàng, chỉ đường drone trong app, thông báo người nhận có tài khoản

## 2026-11-26

- flow-3 F3-G14 (mới), STATUS § 3, ADR-0010, architecture: dọn sạch web admin — gỡ ví khỏi giao diện và backend (DB giữ nguyên), trang Cài đặt dịch tiếng Anh phần nhãn/mô tả (`@KeepServerText`), API thông báo admin phân trang + thống kê + xoá hàng loạt, xoá mềm phiếu sự cố / lịch kiểm tra / tài liệu trợ lý. Không đổi checklist.
- flow-3 F3-G14 (mới), STATUS § 5, business-settings, architecture, release-deploy: cụm "Giả lập & demo" tắt/bật hàng loạt cho vận hành chính thức (cờ mới ẩn tủ/điểm gửi demo, tắt thử Bluetooth), web admin gửi `X-App-Language`, bảng dịch server phủ nhãn quy tắc nghiệp vụ, test khoá chữ web.

## 2026-11-21

- 04-engineering/huong-dan-giao-dien.md (mới), AGENTS.md, documentation-rules: luật "đổi giao diện ⇒ cập nhật hướng dẫn trên màn hình + HDSD" cho mọi người và AI agent — nhắc bằng hook Claude Code (mở phiên, sửa file giao diện, cuối lượt), git hook pre-commit, mẫu PR; check CI "Hướng dẫn trên màn hình" chặn merge ở frontend và mobile.
- flow-3 F3-G13, STATUS § 3, architecture, ADR-0011: hướng dẫn trên màn hình phủ đủ mọi màn hình và tính năng — 288 nhóm (web admin 152, app 110, kiosk 26); thêm `via`, `manualOnly`/`signedOut`, nền tảng kiosk, cờ `intro` (chỉ 15 nhóm tổng quan tự chạy lần đầu), cờ `noImage` (5 nhóm cần đơn thật: HDSD chỉ có chữ), test bắt buộc "route nào cũng có hướng dẫn"; mobile #138 sửa hộp chào KTV hiện "Chào !" khi chưa có tên. Không đổi checklist.
- flow-3 F3-G13, STATUS § 3, architecture, ADR-0011: hướng dẫn lần đầu trên màn hình đủ đợt 2–5 — web admin (frontend #107), app (mobile #137), trang HDSD web `/admin/huong-dan` + màn hình HDSD trong app, script chụp ảnh `npm run hdsd:capture` (web dữ liệu giả, app tài khoản demo), 15 nhóm cho 4 vai trò. Chưa merge.
- flow-3 F3-G13 (mới), ADR-0011, architecture, STATUS § 3: hướng dẫn lần đầu trên màn hình cho web + mobile — đợt 1 backend: bảng `user_onboarding_state` (user-service V9) và `GET /api/user/onboarding`, `PUT …/auto-show`, `POST …/seen`. Tính năng mới nên không thêm hạng mục checklist, % giữ nguyên.

## 2026-11-19

- Hạ tầng: production chuyển sang VM Azure `85.211.194.202` (Malaysia West, `Standard_B2as_v2`) ở một subscription Azure for Students khác, vì subscription trước bị vô hiệu từ 16/11 (`SpendingLimitReached`, gói tín dụng gia hạn bị thu hồi) làm API ngừng 3 ngày. Chép nguyên đĩa OS (9 DB, `assistant-db`, RabbitMQ, `.env`, nginx/Let's Encrypt) qua link đọc tạm của đĩa và bản chép trong storage account, nên không mất dữ liệu; NSG giữ 22/80/443; secret `AZURE_VM_HOST` trỏ IP mới; DNS `api.locker-drone.tech` đổi trên Cloudflare.

## 2026-11-15

- rp6/ (mới): Report 6 – Software User Guides theo form chương "Software User Guides" của report mẫu: tài liệu Word + PDF (114 trang, 147 hình) gồm Installation Guides (yêu cầu phần cứng/phần mềm, cài app, admin web, back-end, kiosk/Pi) và 4 luồng WF-01 giao drone, WF-02 thuê ô/gửi hàng, WF-03 xử lý sự cố ô, WF-04 bảo trì; toàn bộ ảnh mobile, kiosk, admin chụp lại ngày 15/11 trên production bằng tài khoản và tủ demo, đã che số tài khoản VietQR và quét OCR không còn dữ liệu cá nhân thật; script dựng lại trong `rp6/guide-assets/_generator`.

## 2026-11-11

- flow-3 § 8, STATUS § 3 (F3-G12): cập nhật kết quả chạy thử E2E luồng lắp đặt & nghiệm thu tủ trên production (`HN-001`, 8 ô, Pi giả + máy ảo Android) và 3 PR sửa 7 lỗi + làm gọn UI thẻ checklist ([backend #142](https://github.com/LockR-Tech/backend/pull/142), [mobile #136](https://github.com/LockR-Tech/mobile/pull/136), [iot #49](https://github.com/LockR-Tech/iot/pull/49)).

## 2026-11-10

- diagrams: rút gọn chú thích `order-status` và `drone-mission` — CI (Linux) render `order-status` ở scale 0,35 < 0,40 sau PR #127; local nay ~0,60 cả hai.
- flow-1, tóm tắt nghiệp vụ § 6–7, product, architecture, sơ đồ `drone-mission` + `order-status`, STATUS: tài liệu luồng drone khớp code trên `main` — **lấy hàng tận nhà** (khách chọn điểm lấy hàng, hệ thống tự chọn tủ gửi, mời KTV drone rảnh gần nhất, mã lấy hàng 6 số, chỉ KTV đã cầm kiện mới gán drone), thả hàng bằng ArUco → nắp trượt → servo, kiosk mở bằng PIN tự hoàn tất đơn, đơn bị chặn khi tài sản có sự cố. Chấm lại checklist L1 70 % → 90 % (không thêm/bớt hạng mục): F1.02 → DONE (chỉ SePay, tự huỷ đơn chưa trả, `nextAction` khớp guard), F1.07 → DONE (PIN cấp ở mọi nguồn, không còn chỉ DEMO; gửi app/email/SMS), F1.08 → DONE (`IotService.completeIfPickup`, mở Bluetooth theo đơn), F1.09 → DONE (huỷ, giao không hoàn tất, chặn đơn, thất bại sau phóng, hoàn tiền, rơi kiện); F1.05, F1.06 giữ PARTIAL vì chưa bay thật có telemetry trên production. Tổng dự án 71,3 % → 76,3 %. Gap mới F1-G14 (phí theo quãng đường, tải theo model drone); STATUS § 3 chuyển 9 dòng drone đã có code trên `main` sang § 5. Sơ đồ `order-status` sửa ghi chú `paymentStatus` (có `REFUND_PENDING` → `REFUNDED`).

## 2026-11-09

- review-2: BM01, BM02, BM04 ghi thành viên bằng họ tên đầy đủ (Lê Thị Yến Vi – leader, Trương Nguyễn Thái Bình, Nguyễn Quốc Bảo Huy, Trần Kim Nhã; nguồn chung `formfill.py`), BM01 giữ mục 0–8 trong 4 trang; BM04 điền cột "Automated in CI" (107/127 test cam kết đã chạy trong CI backend ở tag `review-2`, đối chiếu từng test trong `ci_test_map.py` mới), hạn giao "Before Defense 1.1", mục 11 đủ 4 thành viên ký, bỏ dòng RF-25 chờ biên bản (điền vào `MINUTES` khi có).
- flow-3 § 8 + gap F3-G12 (mới): lắp đặt & nghiệm thu tủ — vòng đời tủ PLANNED → INSTALLING → COMMISSIONING → ACTIVE, checklist 8 bước (bước máy kiểm được do hệ thống tự xác nhận, ảnh bắt buộc cho bước làm tay), gán Pi bằng QR kiosk; tính năng mới nên không thêm hạng mục checklist, % giữ nguyên. architecture: endpoint + bảng + sự kiện mới; media-storage: purpose `INSTALLATION_PHOTO`; STATUS § 3: thêm dòng việc đang làm.
- rp3/srs-assets/drawio: thêm activity diagram luồng bảo trì của KTV tủ (L3): `06f` xử lý phiếu sự cố (khách báo hỏng → định tuyến cho KTV phụ trách tủ → nhận phiếu, gia hạn SLA, từ chối hoặc dời hàng rồi sửa / khoá ô → RESOLVED, khách đánh giá) và `06g` kiểm tra định kỳ (nhắc khi tới hạn → checklist Đạt / Không đạt → mục không đạt mở phiếu cho chính KTV, xử lý xong mới dời hạn), sinh bằng `gen_activity.py`.
- rp3 + rp4: bỏ toàn bộ phần ví (nạp ví, rút tiền, thanh toán bằng ví, điều chỉnh ví) vì khách, admin và các bên không dùng nữa (app khách đã gỡ ở mobile [#109](https://github.com/LockR-Tech/mobile/pull/109)). SRS: bỏ UC Manage Wallet, mục Top Up / Withdraw, BR-16, MSG15, 3 bảng ví; 3.2.24 thành Transaction History; đánh số lại UC, BR, MSG và mục 3.2.25–3.2.32. SDD: bỏ mục 3.12 Wallet, bảng ví của payment_db, class ví; đánh số lại 3.12–3.27. Vẽ lại use case, screen flow, ERD, class/sequence/package liên quan; Project Tracking bỏ 2 dòng WBS ví; rp5 đánh số lại BR/MSG theo SRS mới.
- rp5/ (mới): Report 5 – Software Test Documentation theo form chương "Software Testing Documentation" của report mẫu: tài liệu Word + PDF, Unit Test (38 function, 428 unit test, kết quả chạy JUnit thật trên backend `main` 408d1fd: 414 pass, 14 untested vì không có Docker) và Test Report (45 module, 282 test case hệ thống, round 1); bỏ phần ví vì không còn dùng; script dựng lại trong `rp5/test-assets/_generator`.

## 2026-11-08

- review-2/ (mới): hướng dẫn và 4 biểu mẫu Review 2 của môn (BM01–BM04) gom vào `review-2/bieu-mau/`; Design Brief Lock.R bản nháp v1.0 điền trên BM01 kèm script dựng lại (`build_brief.py`, `to_pdf.ps1`) — còn chờ mã đề tài, thay đổi phiếu đăng ký và kết quả BM02.

## 2026-11-07

- STATUS § 5: màn "Đơn tủ" và màn thử Bluetooth của app khách dùng toast chung `AppToast` thay SnackBar đen (mobile [#132](https://github.com/LockR-Tech/mobile/pull/132), ADR-0010).
- STATUS § 5: "Thanh toán bằng app ngân hàng" lưu mã VietQR vào Thư viện ảnh để app ngân hàng quét và tự điền — link `dl.vietqr.io` trên Android không mang dữ liệu (mobile [#131](https://github.com/LockR-Tech/mobile/pull/131), F2-G04).
- STATUS § 5, ble-open-contract 1.1 (§ 7 mở ô theo đơn, một nút "Mở ô" Bluetooth trước rồi QR/OTP), mqtt-contract § 2.2 (`BOX_OPEN_BLE` kèm `nonce`/`userId`/`boxNumber`/`errorCode`): backend [#137](https://github.com/LockR-Tech/backend/pull/137), iot [#47](https://github.com/LockR-Tech/iot/pull/47), mobile [#130](https://github.com/LockR-Tech/mobile/pull/130) (F3-G11).
- STATUS § 5: kiosk tự mở khi nhập đủ 6 số OTP (iot [#46](https://github.com/LockR-Tech/iot/pull/46), F2-G09).
- STATUS § 5 + 03-hardware/pi-lockr-tu01 (việc còn mở): kiosk ẩn ô chọn tủ, chỉ hiện khi chạy thử `?chonTu=1` (iot [#45](https://github.com/LockR-Tech/iot/pull/45), F2-G09).
- STATUS § 5: kiosk vẽ sơ đồ ô như tủ thật — thân tủ, cửa ô có đèn báo trạng thái, tấm màn hình, dải bãi đáp drone (iot [#44](https://github.com/LockR-Tech/iot/pull/44), F2-G09).
- STATUS § 3, flow-2 F2.09, admin-reporting-api § 1.4–1.5, diagrams/order-status O11–O12: đơn EXPIRED (đồ ở kho) chỉ đóng bằng trao trả tại quầy — khách `complete`/`pickup-storage` và admin `PUT /status` bị chặn; app khách chỉ trả phí rồi được báo tới quầy nhận.
- STATUS § 3, flow-2 F2.09, admin-reporting-api § 1.5, media-storage: trao đồ lưu kho tại quầy bắt buộc đối chiếu 4 số cuối SĐT người nhận, ảnh xác minh (`STORAGE_HANDOVER`) và khai đã thu khi khách còn nợ — `POST /api/admin/orders/{id}/storage-handover`, biên bản `storage_handovers`.
- STATUS § 3, flow-2 F2.09, admin-reporting-api: trang admin "Đồ lưu kho" (`/admin/storage`) cho đơn quá hạn đã dời vào kho; `AdminOrderResponse.storage` (lúc vào kho, ai chuyển) và sắp xếp theo `pickupDeadline`.
- STATUS § 5: sửa lỗi kiosk gửi lại OTP SĐT báo "reCAPTCHA has already been rendered in this element" (iot [#43](https://github.com/LockR-Tech/iot/pull/43), F2-G09).
- STATUS § 5 + 04-engineering/cau-hinh-dich-vu-ngoai § 11c: SMS OTP Firebase bằng tiếng Việt (`languageCode = 'vi'`, iot [#42](https://github.com/LockR-Tech/iot/pull/42), mobile [#128](https://github.com/LockR-Tech/mobile/pull/128), F2-G09); câu chữ SMS không sửa được, tên trong tin lấy từ Public-facing name của project.
- STATUS § 5 + 03-hardware/pi-lockr-tu01 (Cập nhật code): kiosk gửi lại OTP, reCAPTCHA tách khỏi nút, Pi tự cập nhật code qua timer `lockr-auto-update` (iot [#41](https://github.com/LockR-Tech/iot/pull/41), F2-G09); ghi lỗi OTP SMS web `INVALID_APP_CREDENTIAL` còn mở.

## 2026-11-09

- rp3 SRS khớp rp4 SDD: bỏ ví (nạp, rút, điều chỉnh ví, gói dịch vụ), đăng nhập khuôn mặt, SMS, khởi động lại bộ điều khiển, mobile web, landing page khỏi chữ, bảng màn hình, use case (UC12 cũ bỏ, đánh số lại), BR-16 / MSG15 (đánh số lại), mục 3.2.25–3.2.26 và hình 3.2.24.1, 3.6.8.5 (mục 3.2.27–3.2.34 thành 3.2.25–3.2.32); tủ dùng Raspberry Pi 4; sinh lại `01`, `02`, `03a`–`03d` (`gen_context.py`, `gen_usecase.py`, `gen_screens_bus.py`); ERD 3.1.5 thay bằng ERD khái niệm + 10 ERD logic theo database của rp4, bảng thực thể theo database (thêm `system_settings` / `system_setting_audits`, bỏ `wallets`, `wallet_transactions`, `withdrawal_requests`, `ble_test_grants`, `ble_signing_keys`, `drone_delivery_requests`); thêm dòng Record of Changes 09/11.

## 2026-11-06

- rp3/srs-assets/drawio: thêm activity diagram `06f-activity-report-incident` (khách báo sự cố ô → KTV tủ nhận, kiểm tra, xác nhận/từ chối, xử lý đồ trong ô, nghiệm thu → khách đánh giá) và `06g-activity-periodic-maintenance` (admin lập lịch → nhắc 07:00 → KTV kiểm tra → đạt / không đạt mở phiếu tủ / drone FAULT) theo luồng trong `locker-service` (`LockerService.report`, `rejectReport`, `completeSchedule`); mỗi sơ đồ 1 điểm kết thúc; `06f` một hàng (bậc thang chéo giữa các làn cho ngắn), `06g` 2 giai đoạn xếp chồng cho slide ngang.

## 2026-11-05

- rp3/srs-assets/drawio/06b-activity-rent-locker: nút gộp trước bước "Open box again" nhận luồng chính từ bên trái, vòng lặp [continue rental] từ trên (trước đó mũi tên đâm vào đáy hình thoi).
- rp3/srs-assets/logical-erd-microservices `05`, `06`, `07`, `08`, `10`: bản gọn để chiếu slide ngang (sinh bằng `_generator/gen_slide.py`): tên bảng chỉ snake_case, bảng xếp sát, màu như user-service; thực thể tham chiếu ghi `(database gốc)` + kiểu thật của cột, mỗi bảng chỉ một hộp; riêng `orders` chỉ giữ 25 cột chính, các bảng khác giữ đủ cột.
- flow-1 § cập nhật 2026-11-05 + STATUS § 3: app KTV drone tách "Vào ca" (online + toạ độ) khỏi công tắc nhận việc lấy hàng (chỉ bật mới thấy lời mời), sửa xác nhận nạp xong vẫn hiện nút "Xác nhận nạp".

## 2026-11-05

- rp3/srs-assets/drawio: vẽ lại activity diagram theo UML 2.5, swimlane nằm ngang, không khung ngoài (`06a`–`06e`, sinh bằng `_generator/gen_activity.py`): Send Parcel, Rent Locker, Book Drone Delivery (tách làn Sender / Receiver), Ask AI Assistant, Manage Knowledge Base; dùng đúng thuật ngữ hệ thống (drop-off PIN, pickup PIN, box), các service gộp thành System, bỏ làn SePay và nhánh quét QR khi không có tài khoản.

## 2026-11-04

- 03-hardware/tu01-cau-hinh-o-va-nap-truot.md (mới): bảng cấu hình từng ô tủ CAB-TU01 và 2 nắp trượt (chân, tốc độ, chiều mở/đóng, vị trí, cách sửa) theo cấu hình đang chạy trên Pi; tu01-so-do-tong-quan và AGENTS.md trỏ tới
- tu01-so-do-tong-quan § 7, § 9: luồng ArUco nắp thật (nắp drone chạy như "Mở hết/Đóng hết", Pi drone giả lập nhả hàng theo cấu hình rồi báo), vị trí bàn trượt theo đếm bước `lid_position.json`, trục 2 = 36 vòng và đảo chiều (F1-G03).
- tu01-so-do-tong-quan § 7, § 9: sửa chiều trục 1 (ô 3) về `open_dir_high = true` sau khi thử chế độ nắp ArUco thấy chạy ngược; trục 2 đổi `open_dir_high = false`, thử hạ tốc còn 0,5 vòng/s rồi đặt lại 1,79 như trục 1, ghi hiện tượng chạy chập chờn
- STATUS § 5: ảnh màu hoàn thiện White Smoke, Dark Matte trên landing to và rõ hơn (frontend [#92](https://github.com/LockR-Tech/frontend/pull/92)).
- STATUS § 5: băng chuyền sản phẩm "SEE MORE DETAILS" trên landing vuốt được (frontend [#91](https://github.com/LockR-Tech/frontend/pull/91)).
- STATUS § 5: trang landing hiển thị tốt ở mọi cỡ màn hình (frontend [#89](https://github.com/LockR-Tech/frontend/pull/89)).

## 2026-11-03

- STATUS § 5: favicon Lock.R và tiêu đề tab cho landing, web admin (frontend [#88](https://github.com/LockR-Tech/frontend/pull/88)).
- STATUS § 3: điều khoản + chính sách đồng bộ app/legal/landing (mobile [#121](https://github.com/LockR-Tech/mobile/pull/121), legal [#2](https://github.com/LockR-Tech/legal/pull/2), frontend [#87](https://github.com/LockR-Tech/frontend/pull/87)), toast chồng nhau + hiệu ứng trang chủ (mobile [#122](https://github.com/LockR-Tech/mobile/pull/122)); F4-G10 ghi phần chính sách đã viết; architecture § 1, release-deploy: trang `terms-of-service.html`.
- F2-G09: [03-hardware/tu01-so-do-tong-quan](03-hardware/tu01-so-do-tong-quan.md) — sơ đồ tổng quan tủ `CAB-TU01` theo bản nối dây 03/11 (mặt trước tủ, sơ đồ khối, header 40 chân, mạch C1815, breadboard, driver + motor, khoá + relay; hình SVG sinh bằng `scripts/ve-so-do-tu01.py`), cấu hình phần mềm đang chạy, quãng ray đo được và việc còn lại; đánh dấu bản đồ chân cũ ở cabinet-wiring-spec § 6.1, tu01-wiring-photos, pi-lockr-tu01, controller-wiring-guide; AGENTS trỏ tới tài liệu mới.
- STATUS § 3: tiếng Anh cho màn KTV drone (mobile, backend `feat/i18n-ktv-drone`) — 690 khoá `dt…`, bảng chữ server thêm câu rơi kiện/ghi chú KTV drone.
- STATUS § 3: header trang khách kiểu mới (mobile `feat/header-trang-khach-minh-hoa`), mở app nhanh (mobile `perf/khoi-dong-app-nhanh`).
- release-deploy § 7, § 8: khoá ký Android release (SHA-1/SHA-256, nơi giữ, khai Firebase), APK gửi người thử phải là bản release.

## 2026-11-02

- F3-G11 (mobile, iot `fix/f3-g11-mo-o-ble-dien-thoai-that`): ble-open-contract § 4.1 (app quét/chọn tủ, kết nối lại, MTU, mã lỗi mới) và § 6 (tủ giả `simulate_ble_cabinet.py` để thử bằng điện thoại thật); STATUS § 3.
- Ảnh SRS app KTV drone chụp lại (110 ảnh), handoff `2026-11-02-srs-anh-ktv-drone-va-loi`, STATUS § 3 (backend [#128](https://github.com/LockR-Tech/backend/pull/128), mobile [#116](https://github.com/LockR-Tech/mobile/pull/116)).
- ADR-0010 bổ sung thư/SMS theo ngôn ngữ khách (user V8, `PUT /api/user/language`), chuyển Accepted; architecture § 9; STATUS § 3, đợt chữ server tiếng Anh (#126/#114) sang § 5.
- ADR-0010 (backend [#126](https://github.com/LockR-Tech/backend/pull/126), mobile [#114](https://github.com/LockR-Tech/mobile/pull/114)): chữ server tự soạn có tiếng Anh qua `X-App-Language`, toast mới; architecture § 9; STATUS § 3, chuyển dòng tiếng Anh app khách (#112 đã merge) sang § 5.
- Tiếng Anh cho màn KTV tủ (mobile [#113](https://github.com/LockR-Tech/mobile/pull/113)) và hoàn thiện tiếng Anh web admin (frontend [#85](https://github.com/LockR-Tech/frontend/pull/85)): STATUS § 5.
- App khách có tiếng Anh (mobile [#112](https://github.com/LockR-Tech/mobile/pull/112), docs `docs/mobile-i18n-khach-hang`): STATUS § 3.

## 2026-11-01

- ADR-0009 (backend, frontend [#83](https://github.com/LockR-Tech/frontend/pull/83), docs `feat/admin-xoa-mem-co-ly-do`): xoá mềm có lý do; admin-reporting-api thêm § 3.10, § 7, § 8 và tham số lọc mới; architecture ghi loyalty gọi order; flow-3 § 7; tom-tat-luong-nghiep-vu; STATUS § 3.
- F1.07 (backend, mobile `feat/f1-thoi-han-luu-tru-drone`): tom-tat-luong-nghiep-vu ghi thông báo thời hạn lưu trữ đơn drone.

## 2026-10-31

- F1-G07 · F1-G10 (backend [#124](https://github.com/LockR-Tech/backend/pull/124), frontend [#82](https://github.com/LockR-Tech/frontend/pull/82), mobile [#110](https://github.com/LockR-Tech/mobile/pull/110)): STATUS § 5; flow-1 F1-G07 ghi toạ độ từng mốc hành trình drone (`order_status_history` thêm `latitude`, `longitude`, `location_source` — order-service `V37`) và chi tiết đơn web admin khớp app khách.
- Gỡ ví khỏi app khách (mobile, docs `refactor/go-vi-khoi-app`): tom-tat-luong-nghiep-vu § 14 ghi ví đã gỡ, business-settings (app không còn đọc cấu hình nạp/rút), STATUS § 3.
- F2-G03 (backend, mobile, docs `feat/f2-g03-thu-nguoi-nhan-gui-hang`): receiver-pickup-code § 7a — bảng các lần gửi email cho người nhận đơn gửi hàng (thanh toán xong, bỏ hàng, đổi PIN, huỷ đơn đã trả tiền trước bỏ hàng, gửi lại thủ công); § 8 email người nhận bắt buộc; flow-2 F2-G03 và STATUS § 3.
- F2-G03 · F2-G06 (backend [#122](https://github.com/LockR-Tech/backend/pull/122), mobile [#107](https://github.com/LockR-Tech/mobile/pull/107), docs `docs/f2-g03-email-nguoi-nhan-va-dieu-khoan`): email người nhận bắt buộc + gửi lại mã/thông tin đơn qua email, đồng ý Điều khoản dịch vụ (user-service `V6`), nhắc bổ sung hồ sơ, nút quay lại, phóng to bản đồ drone — STATUS § 5, flow-2 (F2-G03), receiver-pickup-code (§ 8, § 9 mới).

## 2026-10-30

- F1-G11 · F1-G04 (backend, mobile, frontend, docs `fix/f1-g11-sua-loi-retest-roi-kien-2910`): handoff [2026-10-30-sua-loi-retest-roi-kien](handoff/2026-10-30-sua-loi-retest-roi-kien.md) — sửa lỗi của 4 báo cáo test lại rơi kiện 29/10 và thêm thư báo sự cố cho khách; drone-parcel-drop-incidents (thư, xác nhận drone về trạm, giao lại từ nơi giữ kiện, phiếu kiểm tra chỉ giao người trong ca), flow-1 (cập nhật 2026-10-30), sơ đồ drone-parcel-incident (báo rơi luôn `INVESTIGATING`, admin xác nhận drone về), STATUS § 3; trỏ từ 4 handoff 29/10.

## 2026-10-29

- Handoff [2026-10-29-test-khach-luong-drone-va-su-co-roi-kien](handoff/2026-10-29-test-khach-luong-drone-va-su-co-roi-kien.md) (F1-G11, F1-G13): test vai khách trên production — happy case tới lúc phóng, 27 unhappy case (form + gọi thẳng API, 25 đạt), rơi kiện → giao lại + bồi thường 2.400đ đã chuyển tiền; 24 lỗi (3 🔴: thiếu `Idempotency-Key` trả 500, chi tiết đơn thiếu mã lấy hàng cho KTV, đơn giao lại có thể tự đóng khi trạm dừng vì thời tiết).
- Handoff [2026-10-29-test-lai-roi-kien-sau-sua](handoff/2026-10-29-test-lai-roi-kien-sau-sua.md) (F1-G11): test lại trên production (admin + KTV kiosk trên điện thoại) case rơi kiện "giao lại + bồi thường một phần" sau bản sửa `fix/f1-g11-sua-loi-test-drone-2910` — xác nhận callback bồi thường → sự cố `PAID`, đơn gốc giữ `PAID`, lý do phiếu mới; lỗi mới: đơn giao lại bay từ tủ gửi cũ thay vì nơi giữ kiện và dùng lại ô của đơn cũ, `returnFlightStatus` kẹt `MANUAL_INTERVENTION_REQUIRED`, lời mời lấy hàng xoay vòng không báo admin, dữ liệu mẫu trộn vào web admin và app KTV kiosk, tỷ lệ "6000%"; case "chỉ bồi thường" và "thỏa thuận riêng" chưa test; chưa sửa code.
- Handoff [2026-10-29-test-ktv-drone-roi-kien-sau-sua](handoff/2026-10-29-test-ktv-drone-roi-kien-sau-sua.md) (F1-G11, báo cáo giữa chừng): test lại luồng rơi kiện sau bản sửa trên điện thoại thật, vai KTV drone + KTV tủ — đã kiểm chứng sự cố tự `PAID` khi duyệt phiếu chi, đơn giao lại 0đ; lỗi mới: lỗi xác nhận lấy hàng bị bàn phím che, hộp báo rơi kiện không đóng khi admin đã báo, phiếu kiểm tra drone giao cho tài khoản demo, đơn giao lại sinh ra khi mọi trạm dừng bay; case chỉ bồi thường và thỏa thuận riêng chưa chạy.
- Handoff [2026-10-29-retest-admin-roi-kien-sau-sua](handoff/2026-10-29-retest-admin-roi-kien-sau-sua.md) (F1-G11): test lại trên production sau khi deploy bản sửa, vai admin trên web, khách/KTV do người khác thao tác — case "Giao lại + bồi thường một phần" (DPI-143): callback chi bồi thường → sự cố `PAID`, phiếu bồi thường không đổi trạng thái hoàn tiền của đơn, lý do phiếu đúng; lỗi mới: admin đóng được phần giao lại khi đơn giao lại chưa xong, "hoàn phí giao" tick sẵn với phương án giao lại, modal duyệt phiếu bồi thường ghi "ĐÃ HOÀN TIỀN", badge 6000% (đã sửa local), nhãn chưa dịch; 2 case còn lại chưa test.
- Handoff [2026-10-26 § 5.4](handoff/2026-10-26-srs-anh-admin-kiosk-va-loi-phat-hien.md) (backend `fix/ktv-drone-ban-sai-va-drone-ket-bay`): ghi nguyên nhân đã kiểm trên production và cách sửa — KTV có đơn `DROP_REPORTED` không còn bị coi là bận; job đối soát đóng nhiệm vụ bay mồ côi và trả drone (DRONE-05). STATUS § 3 thêm dòng việc.
- F1-G11 · F1-G04 (backend, mobile, frontend, docs `fix/f1-g11-sua-loi-test-drone-2910`): sửa lỗi của handoff [2026-10-29](handoff/2026-10-29-test-mobile-luong-drone-unhappy-case.md) — thêm § 8 "Đã sửa" (đính chính § 3 #10 không phải lỗi); drone-parcel-drop-incidents (luồng chi bồi thường, callback payment, `resolutionNote`, giao lại), flow-1 (cập nhật 2026-10-29), architecture (payment → order callback), sơ đồ drone-parcel-incident, STATUS § 3.
- Giao diện mobile trên máy thật (docs + mobile `fix/ui-scale-may-that`): STATUS § 3 thêm dòng việc — thu nhỏ đều giao diện trên máy hẹp hơn 411dp, giới hạn cỡ chữ hệ thống 1.1×, đóng gói font Roboto, sửa hàng chữ/card tràn ở màn khách hàng, KTV tủ, KTV drone.
- Handoff [2026-10-29-test-mobile-luong-drone-unhappy-case](handoff/2026-10-29-test-mobile-luong-drone-unhappy-case.md) (F1-G11, F1-G13, F1-G04): test trên điện thoại thật (production) Happy case + thời tiết, hủy trước khi phóng, giao không hoàn tất, 4 phương án rơi kiện và rule tủ nhận ≥ 200 m — trạng thái đơn khớp giữa khách/KTV/admin; lỗi chính: sự cố có bồi thường kẹt `PROCESSING` sau khi đã chi, "hoàn phí giao" không thực hiện, lý do phiếu bồi thường sai tỷ lệ, thỏa thuận riêng kẹt vĩnh viễn, rule 200 m đo tủ bay → tủ nhận thay vì nơi gửi → tủ nhận, mời KTV vị trí cũ ngoài bán kính, đăng xuất không tắt ca; chưa sửa code.

## 2026-10-28

- F1-G13 (backend, frontend `feat/f1-g13-dieu-khien-bay-thoi-tiet`, mobile `feat/f1-g13-rut-tien-toi-thieu`): điều khiển bay theo thời tiết — ngưỡng thời tiết lên admin (thêm lượng mưa tối đa, mã mưa/dông, khoảng dự báo, chặn khi thiếu dữ liệu), dừng bay từng trạm, lịch sử chặn bay, trang admin `/admin/flight-control`; luật viết cứng khác lên admin (pin quay về, mời lại KTV, lệnh nắp, telemetry, rút tiền tối thiểu, QR kiosk, 2FA admin, mã BLE, vị trí KTV). Ghi vào flow-1 (cập nhật 2026-10-28, gap F1-G13), architecture (route gateway), drone-telemetry-contract, tom-tat-luong-nghiep-vu, STATUS § 3.

## 2026-10-27

- Kiosk (iot `fix/kiosk-o-nhap-ma-mo-o`): handoff 2026-10-26 § 5.2 và § 5.5a — màn nhập mã có nút 'Thử lại' và giữ mã khi chưa tra được (`ORDER_LOOKUP_UNAVAILABLE` / mất mạng), bàn phím ảo dạng số; xoá `PinScreen` không màn nào dẫn tới.
- F3-panel (iot, backend, frontend `feat/f3-panel-cau-hinh-tren-pi`): tab **Cấu hình** trên bảng `/service` của Pi — sửa bản đồ chân và sơ đồ đấu dây (thêm, xoá, sửa, đổi thứ tự) rồi Lưu ngay trên Pi, không cần admin web; bảng đấu dây mẫu theo bảng tay của chủ tủ (có tên dây). Thêm mục Kết nối máy chủ (mã tủ, MQTT, backend), Nâng cao (GPIO/RS485, chờ cửa, mức xung, Bluetooth) và Wi-Fi (thêm/xoá/ưu tiên, chuyển ngay có tự quay về). tu01-wiring-photos § 6.3 (bảng thực tế, driver 2), § 8 hết câu hỏi 4–5, § 9; pi-lockr-tu01 (mạng); mqtt-contract § 2.1.
- F3-panel (iot, backend, frontend `feat/f3-panel-cau-hinh-phan-cung-tu`): tab *Cấu hình phần cứng* trên trang Điều khiển tủ — sửa bản đồ chân (relay, cảm biến cửa, hai trục nắp, nắp trên ô nào, mức kích, thời gian kích) và sơ đồ đấu dây ngay trên admin, Lưu → Áp dụng ⇒ lệnh MQTT `hw-config`, Pi lưu `config/hardware_config.json` đè `.env` rồi khởi động lại, không cần sửa code; so với cấu hình đang chạy (`panel.hardware`). Chỉ ADMIN sửa/áp dụng. Bảng mới `iot_schema.cabinet_hardware_configs` (Flyway V9); mqtt-contract lên 1.4 (§ 2.1); tu01-wiring-photos § 9.
- Report 2 (docs `docs/report2-ke-hoach-du-an`): viết lại `rp2/Report2_Project_Management_Plan.docx` theo bố cục phần II của báo cáo mẫu — WBS theo giai đoạn (251 man-days), mục tiêu theo số lỗi từng giai đoạn kiểm thử, 18 rủi ro, quy trình Agile sprint 1 tuần, kế hoạch đào tạo, 9 sản phẩm bàn giao theo tuần, bảng phân công D/R/S/I có 2 giảng viên hướng dẫn, kế hoạch giao tiếp, quản lý cấu hình. `.gitignore` bỏ qua file báo cáo mẫu của nhóm khác (`rp3/Copy of *.docx`) và file khoá tạm của Word (`~$*`).

## 2026-10-26

- SRS (docs `docs/srs-anh-admin-kiosk`): chèn ảnh chụp thật admin web (3.6.1–3.6.11) và kiosk (3.5.1–3.5.2) vào `rp3/Report3_Software Requirement Specification_LockR.docx`, thêm ảnh thử mở ô qua Bluetooth (3.2.34) và thay ảnh điểm thưởng theo quy tắc tích 10 % (3.2.28); ảnh gốc trong `rp3/srs-assets/admin-web/`, `kiosk/`, `mobile-customer/c33*` (email, SĐT, số tài khoản, mã VietQR đã che). Sửa mô tả cho khớp màn hình: kiosk nhận hàng chỉ có ô nhập mã + 'Mở khóa' và báo nộp phí quá hạn trên app (không có VietQR), kiosk đăng nhập thêm tab số điện thoại, nút 'Gán vào tủ' / 'Cho tài khoản thử', tab 'Yêu cầu rút tiền' ở trang Thanh toán, nút 'Khôi phục mặc định'. 3.4.1 vẫn chờ ảnh (KTV drone chưa nhận được việc).
- Handoff [2026-10-26-srs-anh-admin-kiosk-va-loi-phat-hien](handoff/2026-10-26-srs-anh-admin-kiosk-va-loi-phat-hien.md): lỗi phát hiện khi chụp SRS và đề xuất sửa — doanh thu 503 (backend#110), kiosk sai mã báo "Hệ thống đang bận" + TimeLimiter 1 s ở 6 service (backend#111), nhãn `OUT_OF_SERVICE` (mobile#101), DRONE-05 kẹt `IN_FLIGHT` / KTV drone bị coi là bận (chưa sửa); ảnh SRS còn thiếu.
- Realtime màn khách hàng (docs `docs/realtime-man-khach-hang`): `architecture.md` ghi 3 sự kiện mới (`wallet.updated`, `loyalty.points.changed`, `catalog.changed`), kênh `/user/queue/events` và topic `/topic/public/catalog`; STATUS § 3 thêm dòng việc. Đợt 2–3: ghi `maintenance.changed`, `admin.data.changed`, `iot.device.status.changed` (giờ notification-service tiêu thụ), topic `/topic/staff/maintenance` (KTV + ADMIN), `/topic/admin/changes` (ADMIN) và cầu nối realtime của web admin; bỏ câu cũ "web admin chỉ dùng WebSocket ở Partner portal".
- SRS (docs `docs/srs-report3-hoan-thien`): hoàn thiện `rp3/Report3_Software Requirement Specification_LockR.docx` theo bố cục báo cáo mẫu — sơ đồ draw.io mới, ảnh chụp mobile thật cho khách hàng / KTV tủ / KTV drone, mô tả chức năng theo từng màn hình, bảng entity đủ 61 bảng; ảnh admin web và kiosk bổ sung sau. Sửa ảnh ERD logic 1/4 và 2/4 bị xuất nhầm trang và lỗi xuất song song trong `_generator/dio.py`.

## 2026-10-25

- SRS (docs `docs/srs-drawio-diagrams`): bộ sơ đồ draw.io cho báo cáo SRS trong [rp3/srs-assets/drawio/](rp3/srs-assets/drawio/) — context, use case, screen flow (khách hàng, KTV tủ, KTV drone, admin web), ERD khái niệm, ERD logic 4 trang + 1 trang tổng đủ mọi cột; ký hiệu `|` / `o|` theo FK NOT NULL / nullable thật; script sinh lại trong `_generator/`.

## 2026-10-24

- Loyalty (backend, mobile, frontend `feat/doi-diem-lay-voucher`): đổi điểm lấy voucher (`promotions.points_cost`, order V33; tab "Đổi điểm" trong "Ưu đãi của tôi"), chi tiết đơn hiện voucher / điểm đã dùng / điểm được cộng; chuyển sang 1 điểm = 1 đ, tích 10 % (loyalty V5 nhân điểm cũ ×100). business-settings § 6 dòng mã giảm giá và loyalty; STATUS § 3 thêm dòng.
- F3-G11 (backend, frontend, mobile, iot `feat/f3-g11-mo-o-bluetooth`): thử mở ô qua Bluetooth do admin cấp quyền — hợp đồng mới [ble-open-contract](01-overview/ble-open-contract.md); architecture thêm bảng iot V8 và đường công khai `/api/iot/ble/public-key`; flow-3 thêm gap F3-G11 (công cụ thử, không đổi checklist); STATUS § 3 thêm dòng.
- F1-G12 (iot, frontend `feat/f1-g12-nap-truc-theo-o`): nắp trượt gắn theo ô — `LID1_BOXES` / `LID2_BOXES` trong `.env` Pi; lệnh drone `lid: true` cho ô không có nắp ⇒ `NO_LID` thay vì mở nhầm nắp trục 1. CAB-TU01: **trục 1 nằm trên ô 3** (tu01-wiring-photos § 6, § 9); trang "Điều khiển tủ" hiện "Trục nắp 1 · trên ô 3"; mqtt-contract § 2.1, § 2.2.
- F3-panel (iot, backend, frontend `feat/f3-panel-nhat-ky-dieu-khien-tu`): nhật ký điều khiển ở cuối trang "Điều khiển tủ" — lệnh từ web (ghi cả `TIMEOUT` khi tủ mất mạng) và mọi lần tủ kích relay / chạy nắp (kèm số vòng thật); Pi lưu vào thẻ nhớ trước rồi gửi `cabinet/{id}/event/control` khi có mạng nên không mất log. Bảng mới `iot_schema.cabinet_control_logs` (Flyway V7); mqtt-contract lên 1.3 (§ 2.2, § 4).
- F3-panel (iot, backend `fix/f3-panel-mo-o-kich-relay`): mở ô trên admin web kích relay thật — trước đây tủ có một nắp trượt thì Pi đẩy **mọi** lệnh `open`/`close` sang nắp (và nắp đang bypass) nên cửa không mở. Giờ chỉ lệnh có `lid: true` (luồng drone) mới đi nắp; mqtt-contract lên 1.2 (§ 2.1).
- F3.07 · F3.08 (backend, mobile, frontend `feat/f3-g02-o-cho-ktv-kiem-tra`): khách báo ô ⇒ trạng thái mới `PENDING_CHECK` (chờ KTV kiểm tra), KTV từ chối phiếu (`REJECTED`) kèm phản hồi; sơ đồ `locker-cell-status` thêm C13–C15; flow-3 F3.07; business setting mới `app.maintenance.pending-check-hold-hours`.
- F3.07 · F3.08 (backend, mobile `feat/f3-g02-o-cho-ktv-kiem-tra`): sửa lỗi test tay luồng thuê tủ + sự cố ô — đơn đã chuyển ô không bị khoá lại, gộp phiếu báo trùng ở màn tủ, cấm chuyển vào ô drone, giờ phiếu phía khách đúng múi giờ; STATUS § 3 thêm dòng.

## 2026-10-23

- F3-panel (iot, backend, frontend, docs): bảng điều khiển tủ trên admin web — mở ô, điều khiển nắp/thanh trượt (mở/đóng/về gốc/dừng, chạy N vòng, chỉnh tốc độ), xem trạng thái; lệnh MQTT `cabinet/{id}/command/{lid|lid-jog|lid-tune|panel}` (mqtt-contract § 2.1) qua `/api/locker-technician/cabinet/**` (ADMIN + KTV tủ).
- fix(order): @Autowired cho DroneWeatherService — hết crash-loop 503 trên production (backend #96).

## 2026-10-22

- Sự cố order-service 22/10 (backend `fix/order-service-sap-va-kiem-deploy`): STATUS § 6 thêm Q4; release-deploy § 6 thêm kiểm đủ 10 service và cách xử lý khi một service trả 503 bằng workflow VM ops (không cần SSH).
- SEC-03 · SEC-05 · SEC-06 · SEC-09 (backend `sec/sec-03-05-06-khoa-api-don-iot`, iot `sec/sec-05-go-api-don-khong-dung`): gỡ API đơn không kiểm quyền, đọc đơn theo chủ/người nhận, báo hỏng ô và trạng thái IoT chỉ KTV tủ/ADMIN, WebSocket topic chung chỉ ADMIN, đóng actuator `gateway` — STATUS § 2 thêm SEC-09, flow-3 F3-G01, sơ đồ `order-status` (O11/O12 theo bảng chuyển trạng thái admin) và `locker-cell-status` (C6).

## 2026-10-19

- F2-G04 (backend, mobile, iot `feat/f2-g04-gia-lap-thanh-toan`): nút giả lập thanh toán VietQR khi test, admin bật/tắt — business-settings thêm nhóm "Giả lập thanh toán (test)".

- F2-G12 (backend, mobile, frontend `fix/f2-g12-doi-soat-tien`): đối soát tiền đơn tủ — ghi đúng số tiền nhận, hoàn tiền khi huỷ đơn đã trả, ví trả nhiều lần, phí ở quá giờ thuê, giá theo ô thật, giới hạn hoàn tiền + thu hồi điểm; flow-2 thêm gap F2-G12, architecture thêm hàng đợi `loyalty.order.events`/`payment.refunded`, business-settings thêm `app.order.rental-overtime-rate-percent`.

## 2026-10-17

- backend #79, frontend #52, mobile #78, iot #19 (đã merge): dùng điểm thưởng thanh toán đơn, hạng theo tổng điểm đã tích, voucher theo tủ, số mã mỗi đơn — business-settings § 4 thêm nhóm "Mã giảm giá" (order) và "Dùng điểm thanh toán" (loyalty); STATUS § 5.

## 2026-10-16

- backend #77: bỏ thông báo tiếng Anh trùng lặp (`<type> event received`), nạp ví, thanh toán lỗi và 5 thông báo đơn hàng của order-service chuyển sang tiếng Việt — STATUS § 5.

## 2026-10-13

- F2-G03 (backend #73): SMS mã mở tủ qua eSMS.vn (hoặc Twilio), thông báo gửi/nhận hàng tiếng Việt — cau-hinh-dich-vu-ngoai § 5.
- F2-G06 (backend #71, mobile #69): trang chi tiết đơn hàng chờ nhận / ủy quyền (người gửi, người nhận, tủ & ô, kiện hàng, mốc thời gian, drone, sự cố) và bổ sung chi tiết "Đơn của tôi" — flow-2 F2-G06.
- F4.09 · F4.10 (backend #68): trợ lý trả lời theo đơn hàng thật của người hỏi, hiểu tiếng Việt không dấu — flow-4 thêm 2 hạng mục (L4 giữ 100 %), F4-G10 thêm việc ghi dữ liệu đơn vào chính sách quyền riêng tư, ghi chú hạn mức Voyage; architecture: assistant-service gọi order-service/locker-service.
- F4.01 · F4.08: thêm `01-overview/tom-tat-luong-nghiep-vu.md` (19 luồng, từng bước ai làm gì) và nạp vào kho tri thức cho KTV/admin; flow-4 § 4 ghi lần nạp lại 13/10 (11 tài liệu).
- F2-G03 · F2.06 (mobile #67): người gửi chia sẻ mã lấy hàng cho người nhận từ app trong lúc chưa có SMS — flow-2 F2.06 thêm bằng chứng, F2-G03 ghi cách tạm thời. Firebase chuyển sang project `lockr-drone-delivery` (§ 11c, STATUS § 4 mục 3; mobile #64–#66, iot #17).
- F2-G04 · F2.03 (PR mở, chưa merge: backend #64, #65, iot #16, frontend #46, mobile #62): chỉ còn thanh toán SePay (VietQR), gỡ MoMo/VNPay — `architecture.md` (+ sơ đồ `architecture`), `admin-reporting-api.md` (VNPAY/MOMO/VNPAY_TOPUP thành giá trị cũ, `bankTransfer`), `business-settings.md` (`allowedItems`, `enabled-methods` mặc định `SEPAY`), flow-2 F2.03 đổi tên hạng mục + bằng chứng (verdict giữ PARTIAL, không đổi %), F2-G04 bỏ việc VNPay IPN / CASH kiosk, flow-1 thêm mục 2026-10-13; `cau-hinh-dich-vu-ngoai.md` § 10 SePay thay VNPay/MoMo, § 11c cấu hình Firebase cho đăng nhập SĐT; `chay-he-thong-cuc-bo.md`, `release-deploy.md` bỏ `VNPAY_*`/`MOMO_*`. STATUS: backend #59, #61, #62, mobile #56, iot #15 đã merge nhưng chờ backend #64 mới deploy được; thêm dòng đợt này, nút thắt CI đỏ, việc chủ dự án sau deploy (§ 4).

## 2026-10-09

- F1-G04 · F1-G06 (đã đẩy lên nhánh, chưa merge `main`): rà soát rule nghiệp vụ đơn drone — báo chuyến bay thất bại, giữ hồ sơ nhiệm vụ khi huỷ, ba hạn tự huỷ (chưa trả tiền, chưa tiếp nhận, nợ phụ thu), khai báo kiện, người gửi xác nhận bỏ kiện, kiện chờ trả, khách từ chối phụ thu, tầm bay/số đơn mở/tạm dừng bay, cộng đúng tiền từng lần thanh toán. flow-1 thêm mục 2026-10-09; sơ đồ `drone-mission` thêm D10, D12.

## 2026-10-07

- F1-G04 (local, chưa merge): đơn drone bị huỷ theo luồng hoàn tiền mới của backend #45 — `REFUND_PENDING` chờ admin chuyển khoản thay cho "hoàn về ví"; flow-1 thêm đoạn 2026-10-07. Không đổi %.

## 2026-10-06

- F2-G09: bảng điều khiển kỹ thuật `/service` trên Pi ([iot#12](https://github.com/LockR-Tech/iot/pull/12)) — mở từng ô với thời gian kích tuỳ chọn, sơ đồ 40 chân theo cấu hình đang chạy, chạy/chỉnh tốc độ trục nắp (vòng/giây, xung, tăng tốc, số vòng), chỉ nhận lệnh từ chính Pi qua SSH tunnel. Tủ `lockr-tu01` có **hai trục, 4 công tắc hành trình** (module 3 dây): `tu01-wiring-photos` § 6 viết lại (6.1 trục 1, 6.2 trục 2 với driver TB6600 thứ hai, GPIO9/11/7/8), § 8, § 9 (`LID_PULSE_US` 1000, `LID2_ENABLED`); guide § 3.E, § 4.3, § 5, § 6, § 7; hồ sơ Pi § 8. Không đổi verdict/%.
- F1-G04 · F1-G06 (một phần, local, chưa merge): rà soát thanh toán đơn drone — tự hoàn khoản tiền tới sau khi đơn đã huỷ, không đánh dấu `REFUNDED` khi hoàn 0 đ, khoá đơn ở khách huỷ và sự kiện thanh toán, `nextAction`/`paymentRequired` khớp guard trả trước. flow-1 thêm mục "Cập nhật 2026-10-06" kèm các điểm còn hở. Không đổi %.

## 2026-10-12

- `mqtt-contract.md` lên 1.1: lệnh khởi động lại bộ điều khiển `cabinet/{lockerId}/command/restart` + kết quả, không đổi ACL (backend #61, iot #15).
- STATUS § 3: thay 4 dòng ngày 11/10 (đã merge) bằng đợt rà soát app mobile (mobile #56, backend #61, iot #15) và PR vá đăng nhập số điện thoại (backend #59); § 5 thêm 2026-10-11. Không đổi % (đổi khi merge kèm bằng chứng).

## 2026-10-11

- SEC-02 · F3-G01 · F3-G05: STATUS § 2 ghi phần đã vá (backend #54) và PR còn lại (backend #55); flow-3 cập nhật gap F3-G01, F3-G05 (kiểm tài khoản ACTIVE ở gateway, tài khoản `DELETED` khi xoá người dùng — backend #56). Không đổi %.
- STATUS § 3 thay dòng web admin bằng 4 PR đang mở (backend #55, #56, mobile #52, frontend #40); § 5 thêm 2026-10-10 web admin lên production; ghi chú deploy mobile web đỏ từ cuối tháng 9.

## 2026-10-10

- F4-G09: L4 lên **100 %** — RAG chạy thật trên production từ 07/10, bộ đánh giá 27/27 ở ngưỡng 35 % (F4.08 PARTIAL → DONE), F4.06 thêm bằng chứng xem nội dung tài liệu (backend #50, frontend #35); STATUS § 1 tổng 69,7 % → 71,3 %, § 5 thêm hai dòng 07/10 và 08/10.
- Vận hành: `release-deploy.md` § 5 thêm cách sửa lỗi quyền trên VM làm deploy đỏ 05–08/10 (`/opt` cho user deploy, `~/.docker` của root, nhóm `docker`) và kiểm tra nhanh trước khi deploy.
- Web admin (PR đang mở: backend #54, frontend #39): `admin-reporting-api.md` thêm § 6 đánh giá dịch vụ / thống kê / giờ cao điểm, giá trị `REFUND_PENDING`, `DROP_REPORTED`, `SEPAY`/`SEPAY_TOPUP`, `WITHDRAW`, dạng thật của `appliedPromotionCodes` và `orderDetails`; STATUS § 3 thêm dòng sửa lỗi web admin.
- F1-G11 (nhánh `feature/drone-parcel-drop-incident`, chưa deploy): triển khai luồng quản lý sự cố rơi kiện drone end-to-end gồm camera/telemetry thật hoặc trạng thái unavailable, report idempotent, chặn delivered, RTL có acknowledgement, phiếu kiểm tra drone, nhiệm vụ KTV tủ thu hồi bằng ảnh/GPS, Admin verify/proposal có phiên bản, khách accept/dispute và snapshot policy bồi thường theo order. Thêm adapter + callback cho payout, redelivery và RTL; khi hạ tầng thật chưa có thì ghi `Integration Unavailable`, không trả success giả. Thêm đặc tả `drone-parcel-drop-incidents.md`, sơ đồ state machine và liên kết flow-1. Lưu ý: Backend xuất hiện commit/push `73a852f` và merge/push `fe3f1a5` từ thao tác ngoài phiên agent trong lúc chạy test; web/mobile/docs còn local.

## 2026-10-04

- F1-G01 (local, chưa merge): telemetry drone thật. Thêm `01-overview/drone-telemetry-contract.md` (topic `lockr/drones/{droneId}/telemetry|status`, payload schemaVersion 1, chữ ký HMAC theo khoá từng drone, quy tắc suy chặng, biến môi trường); flow-1 thêm mục "Cập nhật 2026-10-04 (telemetry drone thật)" và sửa dòng F1-G01; `architecture.md` § 2 + § 6; STATUS § 3 thêm việc đang làm, đóng câu hỏi Q3. Verdict và % giữ nguyên, chờ bay thử.
- Hạ tầng: production chuyển sang VM Azure mới `85.211.182.170` (Malaysia West, Ubuntu 24.04, `Standard_B2as_v2`) vì subscription cũ hết credit; chép nguyên dữ liệu 9 DB + `assistant-db`, RabbitMQ, nginx/Let's Encrypt; DNS `api.locker-drone.tech` và secret `AZURE_VM_HOST` đã trỏ sang máy mới. `architecture.md` § 3, `release-deploy.md` § 1.

## 2026-10-02

- Mobile · L3 (xử lý sự cố ô tủ & điều chuyển ô): khắc phục lỗi gán nhầm phiếu sự cố ô tủ đang mở vào các đơn hàng đã hủy (`CANCELED`) hoặc hoàn tất (`COMPLETED`) trong quá khứ; bổ sung cơ chế liên kết phiếu sự cố theo mã đơn `orderCode` và tự động nhận diện đơn đích khi KTV thực hiện `[ĐIỀU CHUYỂN Ô] ... sang ô #X`; bổ sung hồ sơ điều chuyển ô an toàn trong chi tiết đơn hàng (`_OrderRelocationCard`), gồm ô ban đầu, mã PIN cũ đã vô hiệu hoá, ô mới tiếp nhận, mốc thời gian KTV mở ô cũ kiểm tra hiện trường, mốc thời gian hoàn tất chuyển ô, mã PIN mở ô mới đang kích hoạt, ảnh KTV chụp minh chứng và nút mở trực tiếp phiếu sự cố.

## 2026-10-01

- F1-G01 (một phần) · F1-G03 · F1-G04 (một phần) · F1-G07 · F1-G09 (local, chưa merge): đơn drone STANDARD được điều phối viên xác nhận từng chặng (`…/advance`), chặng cuối đặt ô nhận OCCUPIED; đơn DEMO phát vị trí nội suy lên STOMP và app bật bản đồ trực tiếp; huỷ đơn drone đã PAID hoàn về ví (`payment-service` thêm `/internal/payments/orders/{id}/refund`); người nhận khác người đặt. flow-1 thêm mục "Cập nhật 2026-10-01"; `drone-mission.mmd` D5–D9, `drone-status.mmd` T4 + PDF; `architecture.md` § 6. Verdict và % giữ nguyên, chờ nghiệm thu.
- F1-G07 (local, chưa merge): đơn drone giữ thêm ô DRONE ở tủ gửi (`orders.source_box_id`, order `V17`) từ lúc tạo tới khi nạp hàng/huỷ, nên ô vừa đặt chuyển xám trên sơ đồ tủ; job đối soát ô tính cả đơn `AWAITING_DISPATCH`; đơn drone `COMPLETED`/`CANCELED`/`EXPIRED` kéo `deliveryStage` theo (trước đây đơn đã lấy hàng vẫn hiện "Chờ nhận hàng"). flow-1 § 3 bước 1; `drone-mission.mmd` D1, D3, D5, D11 + PDF. Không đổi %.
- F1-G07 · F1-G10 (local, nhánh `feat/f1-g07-live-drone-tracking`, chưa merge): một read model hành trình drone cho khách, điều phối viên và admin (lộ trình A → B, số ô, tên người, hồ sơ nạp hàng, mốc giờ, nhật ký mới nhất trước); gateway thêm `/api/admin/drone-orders/**`; web `/admin/drone-orders`; app bấm thông báo chặng giao mở màn theo dõi drone; khách huỷ đơn drone đặt `deliveryStage = CANCELED`. flow-1 F1.05 (bằng chứng, verdict giữ PARTIAL), § 3, F1-G07, F1-G10; `architecture.md` dòng gateway; `drone-mission.mmd` D6 + note, `order-status.mmd` O5 + PDF render lại; STATUS § 3. Không đổi %.
- F2-G09: Pi `lockr-tu01` ép 7 chân relay về mức thấp từ firmware (`gpio=5,6,13,19,26,22,23=op,dl` trong `config.txt`) — GPIO5, GPIO6 của người làm tủ kéo lên lúc khởi động. Đo: giây thứ 3 đã `op dl`, `main.py` chạy ở giây 64. Spec § 6.1, tu01-wiring-photos § 3, § 8, § 9, hồ sơ Pi § 6, § 9.
- F2-G09: kiosk của Pi `lockr-tu01` trỏ vào tủ thật `CAB-TU01` (id 7). Hồ sơ Pi thêm sự cố 26 (bật nguội ra 1024×768 vì cổng HDMI bị ép mà không đọc được EDID ⇒ kanshi đặt cứng 1024×600); guide § 3.F, § 6. STATUS § 3.
- F2-G09: bản đồ chân tủ `lockr-tu01` đổi theo **hướng dẫn của người làm tủ** — `IN1…IN7` về GPIO 5, 6, 13, 19, 26, 22, 23; dây nâu tín hiệu khoá về GPIO 4, 12, 16, 20, 21, 24, 25; dây vàng sọc xanh gom về GND. `cabinet-wiring-spec` thêm § 6.1; `tu01-wiring-photos` § 3–6, § 8, thêm § 9 (`.env` trên Pi), ảnh `04-domino-1.jpg` đổi nhãn; hồ sơ Pi § 6, § 9. `DIR−` và công tắc gốc của nắp dời sang GPIO27, GPIO17 vì trùng chân cửa. Không đổi verdict/%. Pi đã vào Wi-Fi của chỗ đặt tủ mới.
- F2-G09: [03-hardware/tu01-wiring-photos.md](03-hardware/tu01-wiring-photos.md) — nối dây tủ `lockr-tu01` theo ảnh; ảnh gốc ở `locker/`, ảnh đánh nhãn ở `03-hardware/img/tu01/` (sinh bằng `scripts/annotate-tu01-photos.py`). Guide § 3.F, § 4.5 (kiosk.sh thoát theo labwc, watchdog, `mouseEmulation`), § 6; hồ sơ Pi: sự cố 22–25, tủ `CAB-TU01` id 7, Pi lên `f76eaaa` ([iot#10](https://github.com/LockR-Tech/iot/pull/10)), Pi đổi chỗ. STATUS § 0 mốc iot `137d945` → `f76eaaa`, § 3, § 4, § 5. Không đổi verdict/%.

## 2026-09-29

- Trang đăng nhập admin thiết kế lại theo Lock.R, bỏ đăng nhập Partner ([frontend#24](https://github.com/LockR-Tech/frontend/pull/24)): STATUS § 5 thêm một dòng. Không đổi verdict/%.

## 2026-09-27

- F2-G09 · SEC-04: iot#9, backend#33, frontend#22 đã merge và deploy (backend 16:03 UTC xanh), Pi `lockr-tu01` lên `137d945`. [ADR-0008](adr/0008-hop-dong-mqtt-backend-tu.md) → Accepted. STATUS § 0 mốc iot `c843447` → `137d945`, § 2 SEC-04, § 3 (việc lắp tủ; thêm việc bật broker riêng), § 4 mục 5, § 5; flow-1 F1.10, flow-2 F2.10/F2-G09 (verdict giữ nguyên), `architecture.md`, guide § 7, hồ sơ Pi (cảnh báo không đặt `LOCKER_ID=1`).
- F2-G09 · SEC-04 · [ADR-0008](adr/0008-hop-dong-mqtt-backend-tu.md) (Proposed): hợp đồng MQTT backend ↔ tủ — topic vận hành `cabinet/{lockerId}`, lệnh mở mang `boxId` + `slotIndex = boxNumber − 1`, admin gán Pi vào tủ bằng MAC (`iot/{mac}/…`), trạng thái cửa `OPEN/CLOSED` về đúng ô, broker Mosquitto riêng qua `wss://…/mqtt` với tài khoản + ACL theo tủ (tắt mặc định). Đặc tả mới [mqtt-contract.md](01-overview/mqtt-contract.md) (topic, payload, mã lỗi, ACL, các bước bật broker). Cập nhật `architecture.md` (iot-service: bảng `gateway_devices`, endpoint `/api/admin/iot/gateways`, dòng MQTT broker, lệnh test iot), [controller-wiring-guide](03-hardware/controller-wiring-guide.md) (§ 4.3 `LOCKER_ID`, `REQUIRE_DOOR_SENSOR`, broker riêng; § 5.8 gán Pi trên admin; § 5.9; § 7 việc 3–5), `cau-hinh-dich-vu-ngoai.md` § 9 + bảng tra, `chay-he-thong-cuc-bo.md` (`main.py` đã trả lời được backend), flow-1 F1.10, flow-2 F2.10/F2-G09, STATUS § 0 § 2 § 3 § 4, [hồ sơ Pi](03-hardware/pi-lockr-tu01.md). Code: [iot#9](https://github.com/LockR-Tech/iot/pull/9), [backend#33](https://github.com/LockR-Tech/backend/pull/33), [frontend#22](https://github.com/LockR-Tech/frontend/pull/22) — chưa merge nên chưa đổi verdict/%.
- F2-G09: Pi `lockr-tu01` dựng lại trên thẻ microSD SanDisk 64 GB — bản USB flash hỏng cơ sở dữ liệu gói sau mất điện. Ghi image bằng `rpi-imager --cli`, cloud-init đặt sẵn mật khẩu user (tránh lỗi mất tự đăng nhập), script dựng theo guide § 4 chạy hết 5 phút (trên USB gần 8 giờ); khởi động lại lên mạng sau ~25 giây. [pi-lockr-tu01](03-hardware/pi-lockr-tu01.md) viết lại theo bản cài mới (bỏ cảnh báo cấm `apt`, thêm 3 sự cố 19–21, § 5 cách dựng lại); sửa model màn thành Waveshare 7inch HDMI LCD (C) ở hồ sơ và guide § 1, § 3.F.
- F2-G09 · [ADR-0007](adr/0007-tu-nam-viet-pi-dieu-khien-gpio-truc-tiep.md): tủ Nam Việt dùng **GPIO trực tiếp** như tài liệu nhà cung cấp, Arduino/RS485 giữ làm tuỳ chọn (`HARDWARE_BACKEND`) — thay đề xuất (a) ở cabinet-wiring-spec § 4 vì tủ giao không kèm Arduino/MAX485/adapter. [cabinet-wiring-spec](03-hardware/cabinet-wiring-spec.md): điểm quyết định 1 và 3 chốt, thêm § 6 bản đồ chân GPIO (chân relay trong GPIO9–27 vì kéo xuống lúc khởi động — kiểm bằng `pinctrl` trên Pi 5) và 3 chỉnh sửa so với nhà cung cấp (jumper relay H, `PUL+`/`DIR+` về 3,3 V, đo dây tín hiệu khoá). [controller-wiring-guide](03-hardware/controller-wiring-guide.md): danh sách mua tách phần chỉ cho RS485, sơ đồ khối GPIO, nối nguồn 24 V motor, nắp trượt, màn Waveshare HDMI, `.env` GPIO, `ExecStopPost` ép relay về LOW, bảng bring-up bằng `debug_gpio.py`, 6 lỗi hay gặp; mục 7 việc 6 còn lệnh MQTT. `architecture.md` dòng iot, STATUS § 3, hồ sơ `pi-lockr-tu01`.
- Gộp hướng dẫn chạy cục bộ cũ (`HUONG-DAN-CHAY-LOCAL.md`, chưa từng nằm trong repo) vào [chay-he-thong-cuc-bo.md](04-engineering/chay-he-thong-cuc-bo.md): thêm § chạy backend trên máy (build, `APP_SECURITY_JWT_SECRET` giờ bắt buộc, cổng, seed, biến môi trường chỉ ghi tên, trỏ web/mobile/kiosk về backend local, 9 lỗi hay gặp), đối chiếu lại với code hiện tại; sửa câu "admin web proxy `/api`" (thực ra gọi `VITE_API_BASE_URL`). Không chép tài khoản/mật khẩu mẫu của bản cũ. README: sơ đồ thư mục thêm 4 file `01-overview/`, `chay-he-thong-cuc-bo.md`, `handoff/`. Sửa dòng bảng lạc dính trước tiêu đề `cau-hinh-dich-vu-ngoai.md`.
- F2-G09: dựng thử Pi 5 `lockr-tu01` (Raspberry Pi OS Trixie) theo [controller-wiring-guide](03-hardware/controller-wiring-guide.md) và sửa § 4 theo kết quả: PostgreSQL cài bằng `apt` thay `docker-compose.postgres.yml` (file đó mở 5432 ra mạng với mật khẩu mặc định); gói `chromium` thay `chromium-browser`; kiểm cloud-init khi Imager không ghi Customisation; `SIMULATION=true` khi chưa có adapter RS485. **Kiosk**: gateway production trả 403 CORS cho `localhost:8000` (kiểm 2026-09-27) nên bỏ cách `:8000/ui`, chạy bản build bằng `vite preview` :3002 dùng lại proxy `/api` — việc nợ `base: '/ui/'` không còn chặn. Thêm § 4.6 (giới hạn dữ liệu chờ ghi, tắt máy đúng cách, journal vĩnh viễn, bootloader) và 8 dòng lỗi hay gặp. Thêm hồ sơ máy [pi-lockr-tu01.md](03-hardware/pi-lockr-tu01.md) với 18 sự cố, gồm hỏng hệ thống file trên USB flash sau mất điện. STATUS § 0 mốc iot `454c49a` → `e7b04c8`, § 3 cập nhật việc lắp tủ.

## 2026-09-25

- F1-G08 (local, chưa merge/deploy): thêm bước `AWAITING_LOADING → READY_TO_LAUNCH` bắt buộc trước khi phóng; lưu trạm nguồn, người nạp, khối lượng, mã niêm phong và checklist đúng kiện/cố định/khóa khoang; chặn quá tải, sai người phụ trách và launch thiếu hồ sơ; migration V15 đưa mission cũ về chờ nạp; mobile thêm hàng đợi và form xác nhận. F1.04 MISSING → DONE, L1 60 → 70 %; cập nhật sơ đồ drone mission.

- F2-G09: firmware tủ khớp sơ đồ đấu nối ([iot#7](https://github.com/LockR-Tech/iot/pull/7)) — `LOCK_PINS` / `MAGNETIC_PINS` đủ 7 ngăn theo bản đồ ở [cabinet-wiring-spec § 5](03-hardware/cabinet-wiring-spec.md), `MAX_SLOTS` 6 → 7, `SLAVE_ID` 2 → 1 (Pi chỉ quét từ 1 tới `MAX_CABINETS`). Sửa kèm một lỗi tiềm ẩn: mảng trạng thái cảm biến khai cứng `[6]` trong khi mọi vòng lặp chạy tới `NUM_SLOTS` — nâng lên 7 mà giữ `[6]` là ghi tràn mảng; giờ khai `[NUM_SLOTS]`. `RELAY_ON` giữ `HIGH` và đánh dấu **chưa xác minh với module thật**. Hai tài liệu phần cứng cập nhật theo, mục 7 của hướng dẫn gạch việc 1.

- F2-G09: thêm thư mục [03-hardware/](03-hardware/) — [cabinet-wiring-spec.md](03-hardware/cabinet-wiring-spec.md) chép sơ đồ đấu nối của nhà cung cấp (nguồn 12 V, TB6600, relay 8 kênh, 7 khoá) và đối chiếu với firmware: code điều khiển tủ qua **Arduino trên RS485** (`locker_controller.ino`, `serial_manager.py`) chứ không phải Pi cắm thẳng GPIO như tài liệu gốc; firmware mới khai 3 ngăn, trần 6 (`MAX_SLOTS`), chưa có gì cho động cơ bước. [controller-wiring-guide.md](03-hardware/controller-wiring-guide.md): chọn Pi thay Jetson, danh sách chuẩn bị, thứ tự nối dây, bảng bring-up dùng các script sẵn có, kiosk trên Pi (ba bẫy đã kiểm trong code: build thiếu `base: '/ui/'`, kiosk nhận tủ qua `?lockerId=`, origin `localhost:8000` chưa trong CORS gateway), và danh sách việc còn nợ trong code. Rà `iot` tới `454c49a`; STATUS § 0 cập nhật mốc iot, § 3 nhận việc lắp tủ.

## 2026-09-24

- Thêm [04-engineering/chay-he-thong-cuc-bo.md](04-engineering/chay-he-thong-cuc-bo.md): lệnh dựng admin web / landing / kiosk / mobile / giả lập tủ trên máy cá nhân, cổng mặc định theo `vite.config` từng repo, và 5 cái bẫy đã gặp (giả lập ghi thật vào production qua broker công khai — SEC-04; `flutter run` mất kết nối khi app bị kill; `adb` ngoài PATH; cổng không được nhả sau Ctrl+C; bẫy toolchain máy SA-KT32). Ghi rõ `flutter run -d chrome` nổ ở màn đăng nhập vì `main.dart` bỏ qua `Firebase.initializeApp` khi `kIsWeb` còn `login_screen` vẫn dựng `FirebaseAuth.instance`. Thêm dòng tra cứu vào AGENTS.md.
- STATUS § 5: ghi đợt sửa lỗi 2026-09-23 đã merge (mobile #24–#26, frontend #19, backend #26). **Chưa tính lại %** vì chưa rà lại checklist từng luồng.

## 2026-09-22

- F3-G06: cập nhật STATUS và flow 3 theo phần ADMIN quản lý drone đã merge trước 2026-09-21 22:51 (backend #24, frontend #17): route admin đổi trạng thái/pin không cần claim, giữ phân công KTV, chặn sửa/ngừng drone đang `RESERVED`/`IN_FLIGHT`; chưa tính các chỉnh sửa sau mốc này.

## 2026-09-21

- L2 (gửi hàng + thuê ô, 65 → 70 %): F2.04 DONE; cập nhật F2.03, F2.08, F2.09 và mục "luồng chạy" theo backend #20/#21, mobile #19, iot #5 — đơn thuê không bị kết thúc khi mở lại, xác nhận bỏ hàng cần đã mở ô, chặn mã của đơn chưa trả/thuê quá hạn, kiosk xác nhận bỏ hàng và kết thúc thuê bằng mã, app bỏ CASH chờ PAID. F2-G01 xong; F2-G04, F2-G07, F2-G11 xong một phần.
- L3 (phần KTV tủ, % giữ 45): F3.07, F3.08, F3.10 thêm bằng chứng backend #22, frontend #15, mobile #20 — KTV phụ trách tủ, định tuyến + thông báo phiếu, đóng phiếu trả tài sản, kiểm tra định kỳ ĐẠT/KHÔNG ĐẠT, nhắc hạn; F3-G08 xong; F3-G02, F3-G04, F3-G07 xong một phần. Ma trận vai trò và vòng đời phiếu viết lại.
- L4 (trợ lý RAG, 0 → 94 %): file luồng viết lại theo backend #23, frontend #16, mobile #21. [ADR-0006](adr/0006-tro-ly-rag-claude-voyage-pgvector-rieng.md): Claude + Voyage AI, kho vector là container pgvector riêng (đóng STATUS Q2 phần LLM).
- `architecture.md`: thêm `assistant-service`, `assistant-db`, sự kiện `locker.report.routed/assigned`, `locker.schedule.due`, đường kiosk công khai mới, RBAC mới; bỏ hai dòng bảng lạc lên đầu file. Runbook dịch vụ ngoài thêm mục Anthropic/Voyage. Sơ đồ `order-status`, `locker-cell-status`, `architecture` cập nhật và render lại.

## 2026-09-20

- F1-G02 (backend #18, mobile #15, đã deploy): bổ sung trạng thái drone `RESERVED`, khóa cả order và drone để chống nhận trùng, giữ drone bằng compare-and-set khi nhận đơn; kiểm tra lại pin/bãi đáp/reservation trước cất cánh; hủy nhả reservation; simulator không ghi đè FAULT. Cập nhật flow 1 và hai sơ đồ drone; ghi nhận chu kỳ DEMO 3 giây.

## 2026-09-16

- Bàn giao: phần mobile đã kiểm tra đầy đủ (analyze 259 = baseline, 154 test pass, build Android thành công) nên bỏ cảnh báo "chưa qua kiểm tra máy móc". Ghi chú môi trường thêm bẫy Java 25 làm `flutter run` chết với thông báo `25.0.2` mà `flutter doctor` không phát hiện được.

- STATUS và bàn giao: ghi rõ cả ba repo đều đang đi trước production (kèm commit từng bên), và đánh dấu `mobile #7` là thay đổi duy nhất chưa qua kiểm tra máy móc.

- Trang `/admin/services` dựng lại theo mô hình thật (ba loại đơn, quy tắc ở `system_settings`) thay cho trang cũ gọi endpoint không tồn tại; `business-settings.md` thêm mục 7 mô tả trang này và cảnh báo `GET /api/admin/services` trả 404. Giao diện admin và app bỏ mã số nội bộ, hiện tên tủ, tên cửa hàng và số ô in trên tủ.

- Thêm [bàn giao trạng thái đầy đủ](handoff/2026-09-16-trang-thai-day-du-va-viec-con-lai.md): mốc commit từng repo, nút thắt quota Actions, thứ tự việc còn lại, kết quả kiểm tra, nợ kỹ thuật, ghi chú môi trường. STATUS § 3 gọn lại còn hai nút thắt vận hành; § 4 đặt deploy backend lên đầu; § 5 nhận hai mốc mới; SEC-01 và SEC-07 ghi rõ đã merge, chờ deploy.

- SEC-01, SEC-07 và FCM: ghi nhận backend #10 đã vá bằng code — STATUS § 2 và § 4, `architecture.md` (JWT secret, hàng FCM push). Thêm [`04-engineering/cau-hinh-dich-vu-ngoai.md`](04-engineering/cau-hinh-dich-vu-ngoai.md): runbook nạp khoá cho từng dịch vụ ngoài (JWT, Cloudinary, Twilio, SMTP, Azure, Cloudflare, MQTT, VNPay/MoMo, Firebase) — nơi đặt, cách kiểm tra đã ăn chưa, thứ tự ưu tiên theo rủi ro, và việc phải làm khi khoá bị lộ. AGENTS và README thêm con trỏ.

- F2-G03: thêm hợp đồng [`01-overview/receiver-pickup-code.md`](01-overview/receiver-pickup-code.md) — kênh gửi mã mở tủ cho người nhận chưa có tài khoản (SMS Twilio + email dùng chung SMTP auth-service), quy tắc bật/tắt trên admin, biến môi trường; `architecture.md` cập nhật hàng Email và SMS. Flow 2 cập nhật F2.06 và F2-G03; STATUS Q2 chốt nhà cung cấp SMS là Twilio và nhận việc mới.

- STATUS: mốc cập nhật 2026-09-16; F2-G08 (phần web) chuyển từ § 3 sang § 5 sau khi merge `43e5d00` và deploy Cloudflare xanh; § 5 ghi thêm API báo cáo backend và ADR-0005 đã lên production.

- F2-G08 (phần web): 3 trang `/admin/orders`, `/admin/payments`, `/admin/revenue` chuyển sang dữ liệu thật theo [`01-overview/admin-reporting-api.md`](01-overview/admin-reporting-api.md); F2.09 bỏ "web thiếu EXPIRED" khỏi cột còn thiếu; F2-G08 ghi rõ phần enum web đã xong và phần legacy còn lại. Thêm [bàn giao 2026-09-16](handoff/2026-09-16-bao-cao-admin-web-va-mobile-con-lai.md).

## 2026-09-15

- Thêm ADR-0005 (Proposed) và hợp đồng [`01-overview/business-settings.md`](01-overview/business-settings.md): quy tắc nghiệp vụ cấu hình trên admin, mỗi service sở hữu bảng `system_settings`; STATUS § 3 nhận 2 việc (cấu hình nghiệp vụ, trang đơn hàng/thanh toán/doanh thu dữ liệu thật).

- Bàn giao lưu ảnh Cloudinary: ghi nhận đã merge + deploy backend #3, frontend #4, mobile #4; smoke test backend đỏ do race Eureka (không rollback); việc còn lại là cấu hình `CLOUDINARY_URL` trên VM.

- Thêm `handoff/2026-09-15-luu-anh-cloudinary.md`: trạng thái PR, việc còn lại theo thứ tự, ghi chú môi trường để người/AI khác tiếp tục việc lưu ảnh Cloudinary; STATUS § 3 trỏ tới file này.

- Thêm ADR-0004 (Proposed) và hợp đồng API [`01-overview/media-storage.md`](01-overview/media-storage.md): lưu ảnh trên Cloudinary bằng signed direct upload; cập nhật `architecture.md` (route `/api/media/**`, bảng `report_attachments`, biến `CLOUDINARY_URL`); STATUS § 3 nhận việc.

## 2026-09-13

- Khởi tạo repo `docs`: README, AGENTS/CLAUDE, STATUS, tổng quan sản phẩm, kiến trúc, luật Git/commit/deploy/tài liệu, ADR-0001…0003.
- Rà soát code 4 luồng tại backend `705c556`, frontend `e1b9a73`, mobile `5890184`, iot `927b057`: L1 60 %, L2 65 %, L3 45 %, L4 0 %.
- L2 hạ F2.04 từ DONE xuống PARTIAL sau khi xác minh bug `send_parcel_page.dart:377-382` (xác nhận bỏ hàng bằng id payment).
- Ghi nhận rủi ro SEC-01…SEC-08.
- Thêm 5 sơ đồ A4: kiến trúc, trạng thái đơn hàng, vòng đời giao hàng drone, trạng thái drone, trạng thái ô tủ; script `render-a4.mjs` + CI kiểm tra 1 trang.
