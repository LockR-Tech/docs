# Sự cố rơi kiện trong hành trình Drone

Trạng thái: triển khai local trên nhánh `feature/drone-parcel-drop-incident`, chưa merge/deploy.

## 1. Phạm vi và nguồn sự thật

`order-service` sở hữu incident vì sự cố gắn với order, mission, quyền sở hữu kiện, phương án giao lại và bồi thường. `locker-service` tiếp tục sở hữu tài sản vật lý, KTV và phiếu bảo trì; incident chỉ lưu `inspection_report_id` để liên kết, không sao chép lịch sử sửa chữa. Ảnh dùng hợp đồng Cloudinary ký sẵn trong [media-storage.md](media-storage.md). Policy dùng `system_settings` và được snapshot vào order lúc đặt đơn.

Không dùng `order_complaints` vì bảng đó không biểu diễn được state machine an toàn bay, custody của kiện, telemetry bất biến, evidence có GPS và proposal có phiên bản. Vì vậy migration V21 chỉ thêm các bảng chuyên biệt và cột snapshot; không đổi/xóa dữ liệu production.

## 2. Luồng chính

1. Admin hoặc KTV Drone đang phụ trách mở Journey Detail. API camera trả HLS thật và telemetry; thiếu gateway thì trả `UNAVAILABLE`, không sinh stream giả.
2. `Report Dropped Parcel` cần `Idempotency-Key`, mission đang bay và đúng actor. Backend khóa order, tạo một incident duy nhất cho order/mission, lưu telemetry/GPS/evidence rồi chuyển mission/order sang `DROP_REPORTED` để không thể đi tiếp tới delivered.
3. Drone chuyển `IN_FLIGHT → FAULT`. RTL chỉ được yêu cầu khi autopilot online, drone airborne, pin ≥ 15% và telemetry còn live. Kết quả gọi adapter không đồng nghĩa drone đã về; callback phần cứng cập nhật lần lượt `COMMAND_ACCEPTED → RETURNING → COMPLETED`. Không gửi được RTL (DEMO, telemetry cũ) ⇒ chỉ `returnFlightStatus = MANUAL_INTERVENTION_REQUIRED`, sự cố vẫn `INVESTIGATING`; đội bay đưa drone về rồi admin bấm "Xác nhận drone đã về trạm" ⇒ `COMPLETED` (cập nhật 2026-10-30, [handoff](../handoff/2026-10-30-sua-loi-retest-roi-kien.md)).
4. `locker-service` tạo idempotent phiếu `DRONE_INSPECTION`, tự giao cho KTV Drone phụ trách drone chỉ khi người đó **đang trong ca**; không thì phiếu `OPEN` và báo cả đội drone. Đồng thời chọn KTV tủ active của kiosk gần GPS rơi nhất, sau đó dùng workload để phá hòa; tọa độ kiosk chỉ là vùng trách nhiệm, không được ghi là vị trí live của KTV.
5. KTV tủ nhận việc, bắt đầu tìm, chụp ảnh thật + GPS + tình trạng và submit. Admin verify. Kiện tìm thấy phải xác nhận về Hub/kho trước khi giao lại. Từ lúc KTV bấm "Xác nhận bàn giao kiện về Hub / kho" (`parcelStatus = RETURNED_TO_HUB`) tới khi sự cố `RESOLVED` / `CLOSED` hoặc kiện đã giao lại (`REDELIVERED`), đơn hiện ở trang **Đồ lưu kho** của web admin (thẻ "Kiện rơi về hub"); nút "Xử lý sự cố" mở trang sự cố để admin làm tiếp như cũ. Không có bước trao trả tại quầy riêng cho kiện rơi (F1-G27, 2026-12-12).
6. Admin tạo proposal phiên bản mới. Khách accept hoặc request review; lịch sử proposal cũ không bị ghi đè.
7. Lệnh RTL chỉ được đánh dấu thành công khi adapter thật xác nhận. Bồi thường: khách đồng ý (và admin duyệt khi `incident-approval-required`) ⇒ payment-service tạo phiếu chi `RF-CMP-<mã sự cố>-…` (`PROCESSING`); admin duyệt / từ chối phiếu ở trang Hoàn tiền ⇒ payment-service gọi callback `PAID` / `PAYMENT_FAILED`. Sự cố tự `RESOLVED` khi không còn phần giao lại hay chi trả nào dở (cả thỏa thuận riêng không có việc qua hệ thống); đơn giao lại hoàn tất ⇒ phần giao lại tự `COMPLETED` (cập nhật 2026-10-29, [handoff](../handoff/2026-10-29-test-mobile-luong-drone-unhappy-case.md) § 8).

### 2.1 Drone dừng bất thường — hệ thống tự mở sự cố (F1-G30)

- `DroneStallDetector` (order-service) quét mỗi 30 giây đường bay thật (`drone_flight_track_points`, nguồn `DRONE`). Chặng đi giao `DEPARTED`/`EN_ROUTE`/`APPROACHING`: điểm mới nhất cũ hơn ngưỡng ⇒ **mất tín hiệu** (`SIGNAL_LOST`, vị trí cuối, `gpsSource = LAST_TELEMETRY`); mọi điểm trong ngưỡng nằm trong 25 m ⇒ **đứng yên** (`STATIONARY`). Bỏ qua trong 50 m quanh tủ gửi/tủ nhận (đang đáp/nạp) và đơn DEMO. Ngưỡng `app.order.drone-stall-minutes` (mặc định 10, 0 = tắt).
- Chặng đi giao ⇒ sự cố `incidentKind = DRONE_STALLED`, `autoDetected = true`, người báo id 0, idempotency `auto-stall-order-{id}`; các bước 2–7 ở trên giữ nguyên (nhãn "drone dừng bất thường" thay "rơi kiện"; phiếu kiểm tra ghi "Vị trí drone dừng"). Dòng thời gian `DRONE_STALL_DETECTED`.
- Chặng bay về trạm (`returnStatus = RETURNING`) ⇒ không mở sự cố, không đụng đơn/khách: drone `FAULT` + phiếu kiểm tra drone ngay (`DroneReturnFlightService.markStalled`, audit `DRONE_RETURN_STALLED`), không chờ hết hạn bay về.
- **Báo việc theo vùng (cả sự cố tự mở lẫn báo rơi kiện):** locker-service trả KTV đang trực có toạ độ trong bán kính (`GET /internal/drone-incidents/recovery-candidates?latitude&longitude&radiusMeters`); thử 5 km (`app.order.drone-recovery-offer-radius-km`), không ai thì 10 km (`…-max-radius-km`). Có người ⇒ recovery `OFFERED`, mỗi người một dòng `drone_recovery_offers` (`OFFERED`), thông báo `DRONE_PARCEL_RECOVERY_OFFERED`, timeline `RECOVERY_OFFERED`. Không ai ⇒ `AWAITING_ASSIGNMENT` + `RECOVERY_NO_CANDIDATES`, admin giao trên bản đồ. Gọi locker-service lỗi ⇒ giữ cách cũ (giao KTV tủ phụ trách kiosk gần nhất).
- KTV bấm **Nhận việc** (`POST /api/locker-technician/drone-recoveries/{id}/claim`, KTV tủ và KTV drone) ⇒ `ACCEPTED`, lời báo `CLAIMED`, lời báo của người khác `WITHDRAWN` + thông báo `DRONE_PARCEL_RECOVERY_OFFER_WITHDRAWN`; admin nhận `DRONE_PARCEL_RECOVERY_CLAIMED`. Người đến sau ⇒ 409 `RECOVERY_ALREADY_CLAIMED`; không được báo ⇒ 403 `RECOVERY_OFFER_NOT_FOUND`. Admin vẫn `recovery/assign` được khi `OFFERED` (lời báo bị rút).

## 3. State transitions

| Máy trạng thái | Chuyển hợp lệ chính | Actor / điều kiện |
|---|---|---|
| Incident | `REPORTED → INVESTIGATING → RECOVERY_IN_PROGRESS → AWAITING_ADMIN_REVIEW → AWAITING_CUSTOMER_RESPONSE → RESOLUTION_IN_PROGRESS/DISPUTED → RESOLVED → CLOSED` | Reporter/Admin; recovery assignee; Admin; customer |
| Recovery | `OPEN/AWAITING_ASSIGNMENT → ASSIGNED → ACCEPTED → SEARCHING → SUBMITTED → VERIFIED → CLOSED`; báo việc theo vùng: `OFFERED → ACCEPTED` (KTV đầu tiên nhận việc) hoặc `OFFERED → ASSIGNED` (admin giao thẳng) | Admin assign; đúng KTV tủ; KTV được báo việc (F1-G30); Admin verify; found parcel về Hub |
| Return flight | `RETURN_REQUESTED → COMMAND_ACCEPTED → RETURNING → COMPLETED`; mọi chặng có thể sang `FAILED/MANUAL_INTERVENTION_REQUIRED`; `FAILED/MANUAL_INTERVENTION_REQUIRED → COMPLETED` khi admin xác nhận drone đã về | Callback adapter/phần cứng; admin xác nhận tay khi không điều khiển được từ xa |
| Parcel | `DROP_REPORTED → RECOVERY_PENDING → FOUND/DAMAGED/LOST → RETURNED_TO_HUB → REDELIVERY_PENDING/COMPENSATED` | Evidence + verify + phương án đã chấp nhận |
| Resolution | Proposal `AWAITING_CUSTOMER_ACCEPTANCE → ACCEPTED/DISPUTED`; dispute tạo proposal version mới | Khách của order; policy cho phép dispute |

Sơ đồ: [drone-parcel-incident.mmd](../diagrams/src/drone-parcel-incident.mmd).

## 4. API contract

### Journey / reporter

- `GET /api/admin/drone-orders/{orderId}/camera`
- `GET /api/drone-technician/drone-orders/{orderId}/camera`
- `POST /api/admin/drone-orders/{orderId}/drop-incident`
- `POST /api/drone-technician/drone-orders/{orderId}/drop-incident`
- Header bắt buộc khi report: `Idempotency-Key`.
- Body: `reason`, GPS thủ công tùy chọn, `cameraStatus`, `cameraSnapshot` đã ký, `snapshotCapturedAt` ISO-8601 có timezone.

### Admin

- `GET /api/admin/drone-incidents`
- `GET /api/admin/drone-incidents/{id}`
- `POST /api/admin/drone-incidents/{id}/recovery/assign`
- `POST /api/admin/drone-incidents/{id}/recovery/verify`
- `POST /api/admin/drone-incidents/{id}/proposals` — `resolutionType`, `redeliveryOffered`, `compensationAmount`, `refundShippingFee`, `overrideReason`, `resolutionNote` (nội dung gửi khách, bắt buộc với `MANUAL_RESOLUTION`; thiếu thì lấy `overrideReason`).
- `POST /api/admin/drone-incidents/{id}/compensation/approve` (cũng dùng để retry an toàn; payout key idempotent theo incident/proposal).
- `POST /api/admin/drone-incidents/{id}/return-flight/confirm` — body tuỳ chọn `{ "note" }`; đóng bước drone quay về (`COMPLETED`), timeline `RETURN_FLIGHT_CONFIRMED`.
- `POST /api/admin/drone-incidents/{id}/redelivery/complete` — chỉ còn để gỡ sự cố cũ: từ chối `REDELIVERY_ORDER_NOT_COMPLETED` khi đơn giao lại chưa `COMPLETED` (bình thường phần giao lại tự đóng khi đơn giao lại hoàn tất).
- `GET /api/admin/orders/search?storageReason=DRONE_DROP` — đơn có kiện rơi đang ở hub, sự cố chưa xong (F1-G27); `storageReason=OVERDUE,DRONE_DROP` là cả trang Đồ lưu kho. Mỗi đơn drone trong kết quả admin có `dropIncident` (`id`, `incidentCode`, `status`, `parcelStatus`, `redeliveryStatus`, `compensationStatus`, `atHub`, `returnedToHubAt`, `returnedToHubByName`, `hubLockerId`, `hubName`).

### KTV tủ

- `GET /api/locker-technician/drone-recoveries`
- `GET /api/locker-technician/drone-recoveries/{id}`
- `POST /api/locker-technician/drone-recoveries/{id}/actions` với `ACCEPT` hoặc `START_SEARCHING`.
- `POST /api/locker-technician/drone-recoveries/{id}/claim` — KTV (tủ hoặc drone) được báo việc nhận sự cố `OFFERED` (F1-G30). Danh sách / chi tiết của KTV có cả sự cố mình đang được báo; response thêm `incidentKind`, `stallReason`, `stalledSince`, `autoDetected`, `recoveryOfferRadiusM`, `recoveryOfferedAt`, `recoveryOffers[]`. Bản trả cho khách (`GET /api/orders/drone-incidents`, phản hồi phương án) luôn để `recoveryOffers` rỗng; app khách đọc `incidentKind` để ghi "drone dừng bất thường" thay cho "rơi kiện".
- `POST /api/locker-technician/drone-recoveries/{id}/submit` với outcome `FOUND/NOT_FOUND/UNSAFE`, condition và ít nhất một evidence.
- `POST /api/locker-technician/drone-recoveries/{id}/hub-handover`.

### Khách hàng và callback nội bộ

- `GET /api/orders/drone-incidents` — sự cố của các đơn mình gửi hoặc nhận. Luôn là bản cho khách, kể cả tài khoản có thêm vai trò KTV (trước đây tài khoản CUSTOMER + LOCKER_TECHNICIAN nhận nhầm hàng việc thu hồi của KTV).
- `GET /api/orders/drone-incidents/{id}` — chỉ người gửi / người nhận của đơn xem được, người khác ⇒ `INCIDENT_FORBIDDEN`.
- `POST /api/orders/drone-incidents/{id}/response` với `ACCEPT/REQUEST_REVIEW`.
- Bản cho khách ẩn: `recoveryBoxPin` (PIN ô cất kiện ở trạm — chỉ admin/KTV), `trackPoints` (vết GPS của KTV), `recoveryOffers`. Thêm `redeliveryOrderCode`, `redeliveryOrderStatus`, `redeliveryDeliveryStage` (đơn giao lại) và `resolvedAt`.
- App khách: phiếu `INC-…` hiện như phiếu sự cố tủ — dải cảnh báo trên thẻ đơn và đầu chi tiết đơn (cả đơn gặp sự cố lẫn đơn giao lại, cùng mở một phiếu), chung danh sách "Báo cáo sự cố" với phiếu `RPT-…` (thẻ Drone, bộ lọc Drone), hồ sơ phiếu có đơn liên quan (Xem đơn / Theo dõi), tiến trình 5 bước, phương án và nhật ký; không có hồ sơ điều chuyển ô. Câu tình trạng: có đơn giao lại ⇒ "Đơn của bạn đang được giao lại ORD-…", tới tủ ⇒ "Đơn giao lại ORD-… đã tới tủ", giao xong ⇒ "Đơn của bạn đã được giao lại xong ORD-…"; mất kiện ⇒ "Chưa tìm thấy kiện" rồi "Đang chi trả / Đã bồi thường …"; KTV tìm thấy ⇒ "Đã tìm thấy kiện của bạn". Người nhận thấy cùng phiếu ở "Hàng chờ nhận" (thẻ đơn + chi tiết đơn nhận), chỉ người gửi chọn phương án.
- Thông báo cho khách (người gửi + người nhận, tham chiếu `DRONE_ORDER`, mở theo dõi đơn): `DRONE_PARCEL_DROP_REPORTED`, `DRONE_INCIDENT_TECHNICIAN_ASSIGNED` (KTV nhận việc lần đầu), `DRONE_PARCEL_RECOVERY_VERIFIED`, `DRONE_INCIDENT_RESOLUTION_PROPOSED`, `DRONE_INCIDENT_REDELIVERY_CREATED` (mở đơn giao lại), `DRONE_INCIDENT_COMPENSATION_PAID` (chỉ người gửi, phiếu chưa khép), `DRONE_INCIDENT_RESOLVED`.
- Ghi chú nạp kiện drone ("Đã nạp kiện … g, niêm phong NP-…") không còn bị app coi là bước xử lý sự cố ô (trước đây đơn drone hiện "Hồ sơ can thiệp" kèm phiếu giả `RPT-0`).
- `POST /internal/drone-incidents/{incidentCode}/return-flight` dành cho adapter backend/IoT; transition được validate.
- `POST /internal/drone-incidents/{incidentCode}/compensation` — payment-service gọi khi admin duyệt (`PAID`) / từ chối (`PAYMENT_FAILED`) phiếu `RF-CMP-…`; chỉ nhận sau trạng thái `PROCESSING`.

## 5. Cấu hình policy

Các key scope `ORDER`: `app.order.incident-policy-enabled`, `app.order.incident-compensation-rate` (mặc định 60), `app.order.incident-compensation-cap`, `app.order.incident-free-redelivery`, `app.order.incident-refund-shipping-fee`, `app.order.incident-recovery-sla-hours`, `app.order.incident-approval-required`, `app.order.incident-dispute-allowed`. Tỷ lệ 60% là policy sản phẩm, không phải khẳng định pháp lý. `eligibleBase` hiện là `parcel_declared_value`; amount vượt mức gợi ý cần `overrideReason` và audit actor.

## 6. Giới hạn tích hợp hiện tại

- Camera chỉ live khi cấu hình `app.drone.camera.stream-url-template` trỏ tới HLS gateway có quyền truy cập phù hợp. Không có gateway thì web/mobile hiện `UNAVAILABLE`.
- `DroneReturnCommandGateway` có fallback `Unavailable`; callback đã có hợp đồng nhưng cần adapter MAVLink/MQTT triển khai tại môi trường có phần cứng và xác thực service-to-service.
- Chi bồi thường là phiếu chuyển khoản tay của admin (`POST /internal/payments/orders/{id}/compensation-refund`), không có cổng chi tự động. Lý do phiếu do order-service dựng: phương án, tình trạng kiện, số tiền và tỷ lệ thực trên giá trị khai báo. Phiếu `RF-CMP-…` không tính là hoàn tiền đơn (không đổi `paymentStatus`); `refundShippingFee` ⇒ thêm một phiếu hoàn phí giao thường. Gọi payment lỗi ⇒ `PAYMENT_PENDING`, admin bấm duyệt lại.
- Giao lại tạo đơn drone mới 0đ (`OrderIncidentRedeliveryGateway`), không có bước lấy hàng tận nhà. Tủ cất cánh = tủ KTV bàn giao kiện về (`recoveryLockerId`) nếu tủ đó có bãi đáp; không thì giữ tủ bay của đơn cũ và ghi `staffNote` "mang kiện từ kho tủ #… tới trạm bay tủ #… trước khi nạp". Ô nhận chuyển hẳn sang đơn giao lại (đơn cũ bỏ `reservedBoxId`). Đơn giao lại không bị job tự đóng (chặn quá hạn, quá hạn điều phối) — kiện ở kho chờ trạm mở lại. Adapter lỗi ⇒ giữ `ACCEPTED` + `REDELIVERY_INTEGRATION_UNAVAILABLE`.
- Thư cho khách (SMTP qua notification-service, `DroneDeliveryMailer`): báo rơi kiện ⇒ người gửi, và người nhận nếu drone đã phóng; gửi phương án ⇒ người gửi; khách đồng ý ⇒ người gửi + người nhận (giao lại bằng đơn nào / không giao). Đơn bị chặn sau khi phóng (trời xấu giữa chuyến, drone lỗi giữa chuyến, nắp tủ nhận lỗi) ⇒ thư "tạm dừng" và "tiếp tục" cho cả hai. Nhật ký hành trình ghi thư đã tới ai.
- Tọa độ live của KTV chưa có trong user/location service; routing dùng kiosk active gần nhất như vùng trách nhiệm và ghi rõ giới hạn này.

## 7. Chạy local và kiểm thử

Backend: chạy migration bằng Flyway khi start, rồi `mvn -B test`. Web: đặt `VITE_API_BASE_URL` về gateway local, `npm run build`. Mobile: cấu hình API local trong env hiện hành, chạy `flutter analyze` và `flutter test`. Camera có thể để trống template để kiểm tra nhánh `UNAVAILABLE`; không dùng stream mock để đánh dấu hoàn thành tích hợp.
