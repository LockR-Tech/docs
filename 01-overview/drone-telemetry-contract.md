# Hợp đồng telemetry drone — Pi trên drone → backend

Nguồn sự thật cho topic, payload và chữ ký giữa **Pi đi kèm trên drone** (`iot/drone-iot/`) và **order-service** (`DroneTelemetry*`). Tách hẳn khỏi [hợp đồng MQTT của tủ](mqtt-contract.md): topic riêng, kết nối riêng, không đi qua iot-service. Đổi bất kỳ thứ gì ở đây ⇒ sửa **cả hai phía** và test hai phía:

- backend: `order-service/src/test/java/…/order/service/DroneTelemetryMqttListenerTest.java`, `DroneTelemetryServiceTest.java`
- iot: `drone-iot/tests/test_telemetry.py`, `test_signing.py`

Phiên bản hợp đồng: **1** (2026-10-04). Trả lời câu hỏi Q3 của STATUS: drone nói **MAVLink** với Pi, Pi nói **MQTT** với backend.

## 1. Đường đi

```
Pixhawk 6C (ArduPilot) ──USB/MAVLink 2──> Pi 5 (drone-iot) ──MQTT 5 + TLS──> broker ──> order-service
                                                                                          ├─ đẩy chặng bay (DroneMissionProgressService)
                                                                                          ├─ vị trí ⇒ notification-service ⇒ STOMP /topic/deliveries/{orderId}/position
                                                                                          └─ pin ⇒ locker-service /internal/drones/telemetry
```

Pi **chỉ đọc** autopilot. Thứ duy nhất nó gửi xuống là `MAV_CMD_SET_MESSAGE_INTERVAL` (xin tần suất message). Không gửi heartbeat kiểu trạm mặt đất, không có lệnh arm, đổi mode, servo.

## 2. Topic

| Topic | QoS | Retained | Nội dung |
|---|---|---|---|
| `lockr/drones/{droneId}/telemetry` | 0 | không | số đo, mỗi giây một bản tin |
| `lockr/drones/{droneId}/status` | 1 | có | `online` khi Pi kết nối, `offline` khi tắt hoặc rớt mạng (Last Will) |

`droneId` = mã drone trên admin (`drone_units.code`), 1–50 ký tự chữ, số, `-`, `_`. Backend hiện chỉ nghe `lockr/drones/+/telemetry`; "drone còn tín hiệu" tính từ bản tin telemetry gần nhất (`app.drone.telemetry.live-window-seconds`, mặc định 15 giây), không dựa vào topic `status`.

Telemetry không gửi bù: Pi mất kết nối broker lúc nào thì bản tin lúc đó bị bỏ.

### 2.1 Telemetry

```json
{
  "schemaVersion": 1, "droneId": "DRONE-S550-01", "sequence": 42,
  "observedAt": "2026-10-04T08:25:35.946Z",
  "link":     { "mavlink": "connected", "heartbeatAgeMs": 642 },
  "position": { "lat": 10.8412345, "lng": 106.8098765, "relativeAltM": 25.34, "headingDeg": 87.5, "ageMs": 109, "stale": false },
  "gps":      { "fixType": 3, "satellites": 14, "ageMs": 109, "stale": false },
  "battery":  { "percent": 76, "percentSource": "AUTOPILOT", "voltageV": 15.83, "currentA": 12.5, "ageMs": 109, "stale": false },
  "velocity": { "groundSpeedMs": 6.23, "climbMs": -0.5, "ageMs": 109, "stale": false },
  "flight":   { "mode": "AUTO", "armed": true, "systemStatus": "ACTIVE", "ageMs": 642, "stale": false },
  "landed":   { "landedState": "IN_AIR", "ageMs": 109, "stale": false },
  "warnings": [ { "severity": "WARNING", "text": "PreArm: …", "at": 1791102683594 } ]
}
```

- `observedAt`: lúc Pi chụp số đo (UTC). Backend bỏ bản tin lệch giờ máy chủ quá `app.drone.telemetry.max-clock-skew-seconds` (120 giây) ⇒ **Pi phải đồng bộ NTP**.
- `link.mavlink`: `connected` · `heartbeat_lost` (cổng mở nhưng autopilot im quá 5 giây) · `disconnected` (không mở được cổng).
- Mỗi nhóm kèm `ageMs` (tuổi số đo) và `stale` (quá 5 giây chưa được làm mới, hoặc chưa từng nhận). Nhóm stale vẫn giữ giá trị cuối; backend **không dùng** nhóm stale.
- Giá trị autopilot báo "không biết" là `null`: toạ độ (0, 0), hướng 65535, số vệ tinh 255, pin −1, `landedState` UNDEFINED.
- `landed.landedState` ∈ `ON_GROUND | IN_AIR | TAKEOFF | LANDING | null` (MAVLink `EXTENDED_SYS_STATE`). Đây là căn cứ **duy nhất** để nói drone đang bay hay đã đáp — không suy từ `armed` hay độ cao.
- `gps.fixType` theo MAVLink `GPS_FIX_TYPE`; backend chỉ dùng toạ độ khi ≥ 3.
- `battery.voltageV` < 1 V (drone cấp điện qua USB, chưa cắm pin) ⇒ backend bỏ qua `percent`.
- `battery.percentSource` (F1-G25, thêm field — vẫn schemaVersion 1, backend bỏ qua field lạ): `AUTOPILOT` = Pixhawk tự báo (cần `BATT_MONITOR` + `BATT_CAPACITY`; ArduPilot coi pin đầy lúc khởi động) · `VOLTAGE_ESTIMATE` = Pixhawk không báo % nên Pi ước tính theo điện áp, mỗi cell 4,2 V đầy → 3,5 V cạn (`BATTERY_CELLS` trong `.env`, mặc định 4 ⇒ 16,8 V → 14,0 V; điện áp vô lý với số cell ⇒ `null`) · `null` = không biết. Lúc bay điện áp tụt nên số ước tính thấp hơn thực tế. Từ F1-G26 hộp "Drone đã về trạm" của app hiện sẵn số pin này (bản tin nhận trong 60 giây gần nhất, `batteryPercent()` dùng được) và máy chủ dùng nó khi KTV không nhập pin.

### 2.2 Status

```json
{ "schemaVersion": 1, "droneId": "DRONE-S550-01", "state": "online", "at": 1791102683594 }
```

## 3. Chữ ký

Broker mặc định là broker công khai (SEC-04) nên ai cũng ghi được vào topic. Backend chỉ nhận bản tin có chữ ký đúng, gửi kèm dưới dạng **MQTT 5 user property `sig`**:

```
deviceKey = hex(HMAC-SHA256(DRONE_TELEMETRY_SECRET, "lockr-drone:" + droneId))
sig       = hex(HMAC-SHA256(deviceKey, topic + "\n" + payload))
```

Mỗi Pi chỉ giữ `deviceKey` của drone mình (`DEVICE_KEY` trong `.env`, quyền 600); khoá gốc chỉ nằm ở backend. Lộ khoá một Pi không giả được drone khác. Vector kiểm chéo hai ngôn ngữ nằm trong `test_signing.py` và `DroneTelemetryMqttListenerTest`.

Bật mà không có `DRONE_TELEMETRY_SECRET` lẫn tài khoản broker riêng ⇒ order-service **từ chối nghe**.

## 4. Backend làm gì với telemetry

Chỉ áp dụng cho mission đang bay của đơn **STANDARD** có `drone_code = droneId`. Đơn DEMO vẫn do bộ giả lập chạy.

| Chặng | Điều kiện (bản tin còn mới) |
|---|---|
| LAUNCHING → DEPARTED | `landedState` ∈ IN_AIR / TAKEOFF / LANDING |
| DEPARTED → EN_ROUTE | cách tủ gửi ≥ `departed-distance-m` (30 m) |
| EN_ROUTE → APPROACHING | cách tủ nhận ≤ `approach-distance-m` (150 m) |
| APPROACHING → ARRIVED | `landedState = ON_GROUND` và cách tủ nhận ≤ `arrival-radius-m` (mặc định 3 m, admin chỉnh 0,3–3 m ở *Cài đặt › Kết nối tủ & định vị drone › Drone đáp đúng tủ trong bán kính* — F1-G24; cùng thông số dùng để tự xác nhận drone đã về trạm) |
| ARRIVED → hàng vào ô | **không tự động** — điều phối viên xác nhận (`POST …/advance`); telemetry không biết kiện đã vào ô |

Ba ngưỡng khoảng cách là quy tắc nghiệp vụ admin chỉnh ở nhóm "Kết nối tủ & định vị drone" (`app.drone.telemetry.*`, mặc định như bảng). Tuyến ngắn thì ngưỡng co theo chiều dài tuyến. Tủ thiếu toạ độ hoặc GPS chưa khoá ⇒ chỉ chặng cất cánh tự đẩy; điều phối viên vẫn xác nhận tay được mọi chặng khi mất tín hiệu. Mỗi lần đẩy ghi nhật ký hành trình "Telemetry drone {mã}: …".

Ngoài ra: vị trí thật phát lên STOMP tối đa 1 lần/giây (ETA = quãng còn lại ÷ tốc độ đo được); pin thật đồng bộ về `drone_units.battery_percent` khi đổi, tối đa 30 giây/lần; read model trả `liveTracking` để app chỉ mời xem bản đồ khi có tín hiệu.

F1-G25 — mọi bản tin (cả khi drone đứng yên ở trạm, không có chuyến) được chuyển sang locker-service tối đa 3 giây/lần (`POST /internal/drones/telemetry`): `drone_devices` lưu vị trí cuối cùng (`last_latitude`, `last_longitude`, `position_updated_at` — chỉ khi GPS khoá 3D, **không lưu độ cao**; mất GPS thì giữ vị trí cũ), `ground_speed_ms`, `battery_percent_source` (mất autopilot ⇒ xoá tốc độ và nguồn pin). Admin xem ở trang chi tiết drone › phần cứng.

## 5. Biến môi trường

**order-service** (`.env` của VM, qua `docker-compose.yml`):

| Biến | Ý nghĩa | Mặc định |
|---|---|---|
| `APP_DRONE_TELEMETRY_ENABLED` | bật nghe telemetry | `false` |
| `DRONE_TELEMETRY_SECRET` | khoá gốc ký bản tin (**secret**) | trống |
| `DRONE_MQTT_BROKER_URL` | broker | `MQTT_BROKER_URL` của iot-service, rồi HiveMQ công khai |
| `DRONE_MQTT_USERNAME`, `DRONE_MQTT_PASSWORD` | tài khoản khi dùng broker riêng (**secret**) | trống |
| `DRONE_FLIGHT_LOG_DIR` | thư mục lưu hộp đen chuyến bay (§ 7) | `/data/drone-flight-logs` (volume `drone_flight_logs`) |

**Pi** (`~/lockr-drone/.env`): `DRONE_ID`, `MAVLINK_PORT` (đường dẫn `/dev/serial/by-id/…`), `MAVLINK_BAUD`, `MQTT_HOST`, `MQTT_PORT`, `MQTT_TLS`, `DEVICE_KEY` (**secret**); tuỳ chọn `MQTT_TRANSPORT`, `MQTT_WS_PATH`, `MQTT_USERNAME`, `MQTT_PASSWORD`. Mẫu: `iot/drone-iot/.env.example`.

Cấp khoá cho một drone mới: tính `deviceKey` từ khoá gốc theo công thức § 3 (`lockr_drone.signing.device_key`) rồi ghi vào `.env` của Pi đó.

## 6. Chưa có

- Broker riêng chưa cấp tài khoản/ACL cho topic `lockr/drones/…` (`infra/mosquitto` mới chỉ có tủ) — khi bật broker riêng phải bổ sung trước khi chuyển drone sang.
- Chưa có lệnh từ backend xuống drone, chưa có topic `events`.
- Hạ cánh sai chỗ, mất tín hiệu giữa chuyến, quay về trạm: backend chưa có trạng thái FAILED/DELAYED (F1-G04) nên chỉ dừng đẩy chặng.

## 7. Hộp đen chuyến bay (F1-G29)

Telemetry § 2 chỉ là ảnh chụp 1 lần/giây và mất khi rớt mạng. Hộp đen ghi **mọi bản tin MAVLink** của một chuyến xuống thẻ nhớ Pi, không cần mạng, rồi tải lên sau khi đáp. Test hai phía: `drone-iot/tests/test_blackbox.py` · `order-service/…/order/it/DroneFlightLogPostgresTest.java`, `…/order/service/DroneFlightLogSignatureTest.java` (vector chữ ký chung).

### 7.1 Ghi trên Pi (`lockr_drone/blackbox.py`)

- **Phiên** = arm → disarm, kèm `BLACKBOX_PRE_ROLL_S` (30 s) trước lúc arm và `BLACKBOX_POST_ROLL_S` (10 s) sau disarm. Đóng phiên khi: disarm + hết post-roll (`DISARMED`) · mất heartbeat autopilot quá 120 s (`AUTOPILOT_LOST`) · Pi khởi động lại giữa phiên ⇒ lần chạy sau đóng phiên dở (`INTERRUPTED`, tóm tắt dựng lại từ chính `.tlog`).
- Pi **chỉ đọc** autopilot; để hộp đen đủ dày, Pi xin thêm tần suất bằng `MAV_CMD_SET_MESSAGE_INTERVAL`: `ATTITUDE`, `GLOBAL_POSITION_INT`, `VFR_HUD` ở `BLACKBOX_RATE_HZ` (5 Hz); `EKF_STATUS_REPORT`, `VIBRATION`, `BATTERY_STATUS`, `MISSION_CURRENT` 1 Hz; `SERVO_OUTPUT_RAW`, `RC_CHANNELS`, `NAV_CONTROLLER_OUTPUT` 2 Hz.
- Mỗi phiên 3 file (ghi từng nhịp, `fsync` mỗi 5 s — mất điện chỉ mất vài giây cuối):

| File | Nội dung |
|---|---|
| `flight.tlog` | định dạng tlog của Mission Planner: mỗi bản ghi = 8 byte thời điểm UNIX µs (big-endian) + gói MAVLink gốc. Mở thẳng bằng Mission Planner / QGroundControl / UAV Log Viewer |
| `events.jsonl` | một dòng một sự kiện `{t, type, severity, message, data}`; `severity` ∈ `INFO` / `WARNING` / `CRITICAL` |
| `track.jsonl` | đường bay 1 điểm/giây `{t, lat, lng, altM, headingDeg, speedMs, battery, mode, landed, armed}` |

- Sự kiện: `ARMED`, `DISARMED`, `MODE_CHANGED`, `LANDED_STATE`, `SYSTEM_STATUS` (CRITICAL / EMERGENCY / FLIGHT_TERMINATION), `GPS_LOST` / `GPS_RESTORED`, `BATTERY_LOW` (ngưỡng 30 / 20 / 10 %, trễ 5 %), `AUTOPILOT_MESSAGE` (STATUSTEXT mức ≤ INFO), `ATTITUDE_EXTREME` (nghiêng > 60° khi arm), `AUTOPILOT_LOST` / `AUTOPILOT_RESTORED`, `MISSION_ASSIGNED` / `MISSION_CLEARED`, `DELIVERY_STATE`, `PARCEL_RELEASE`, `MQTT_CONNECTED` / `MQTT_DISCONNECTED`.
- Đóng phiên: gzip 3 file, băm SHA-256, ghi `manifest.json` rồi chuyển nguyên thư mục `active/<phiên>` → `outbox/<phiên>` (nguyên tử qua thư mục `.tmp`).

### 7.2 Tải lên (`lockr_drone/flight_log_uploader.py`)

`POST https://api.locker-drone.tech/api/drone-flight-logs` (gateway: public, chỉ POST), multipart:

| Phần | Nội dung |
|---|---|
| `manifest` | JSON ASCII (`ensure_ascii`, không khoảng trắng): `schemaVersion`, `recorderVersion`, `droneId`, `sessionId`, `startedAt`, `armedAt`, `disarmedAt`, `endedAt`, `endReason`, `missionId`, `orderId`, `summary{…}`, `files{tlog,events,track: {name, sha256, bytes, rawBytes}}`, `signedAt` |
| `tlog`, `events`, `track` | 3 file `.gz` |

Header `X-Drone-Id: <droneId>` và `X-Drone-Signature = hex(HMAC-SHA256(deviceKey, "lockr/drones/{droneId}/flight-log" + "\n" + manifest))` — cùng `deviceKey` và công thức § 3, "topic" là chuỗi cố định trên.

- Chỉ tải khi không có phiên đang ghi (drone đã đáp). 2xx ⇒ `uploaded/` · 400 / 413 / 415 / 422 ⇒ `rejected/` (không thử lại) · lỗi khác / mất mạng ⇒ thử lại sau 60 → 120 → 300 → 600 → 1800 s.
- Dọn thẻ nhớ: bản `uploaded/` quá `BLACKBOX_KEEP_DAYS` (30 ngày) bị xoá; `uploaded/` + `rejected/` vượt `BLACKBOX_MAX_DISK_MB` (2048) thì xoá bản cũ nhất. `outbox/` (chưa gửi được) **không bao giờ** bị xoá.

### 7.3 Máy chủ nhận (order-service)

1. Không có `DRONE_TELEMETRY_SECRET` ⇒ 503 `FLIGHT_LOG_DISABLED`. Sai chữ ký (kể cả ký bằng khoá drone khác) ⇒ 401. `droneId` / `sessionId` trong manifest khác header hoặc sai dạng ⇒ 422. `signedAt` lệch quá `max-clock-skew-seconds` (600 s) ⇒ 401 (chặn gửi lại bản cũ).
2. Phiên đã có (`UNIQUE (drone_code, session_id)`) ⇒ **200** trả bản đã lưu, `duplicate = true` — Pi gửi lại khi mất phản hồi không tạo bản thứ hai.
3. Lưu từng file vào thư mục tạm, băm lại; khác `sha256` trong manifest hoặc không giải nén được ⇒ 422, không để lại file nào. Mỗi file ≤ 25 MB (`max-file-bytes`).
4. Đếm sự kiện **từ file** (bỏ dòng hỏng, tối đa 5000 dòng), không tin số trong manifest.
5. Gắn với đơn: `missionId` Pi báo mà mission đó đúng drone này ⇒ `REPORTED`; không thì tìm mission của cùng drone phóng trong 15 phút trước lúc arm và chưa kết thúc trước lúc arm ⇒ `MATCHED`; không có ⇒ `NONE` (bay thử, bay tay).
6. Chuyển thư mục sang `{DRONE_FLIGHT_LOG_DIR}/{droneId}/{sessionId}/` (ATOMIC_MOVE), lưu `order_schema.drone_flight_logs` + `drone_flight_log_events` (Flyway V48) ⇒ **201**.

File nằm trên ổ VM (Docker volume `drone_flight_logs`, gắn vào `/data/drone-flight-logs`) — sao lưu VM là sao lưu hộp đen. Chưa tự xoá bản cũ trên máy chủ.

### 7.4 Admin xem (`/api/admin/drone-flight-logs`, ADMIN)

| API | Dùng cho |
|---|---|
| `GET /` (`droneCode`, `orderId`, `severity` = WARNING / CRITICAL, `link` = LINKED / UNLINKED, `endReason`, `from`, `to`, `page`, `size`) | danh sách chuyến bay |
| `GET /stats` (cùng bộ lọc trừ `severity`, `link`) | thẻ tổng quan — bấm thẻ ra đúng danh sách được đếm |
| `GET /orders/{orderId}` | khối "Hộp đen chuyến bay" ở chi tiết đơn drone |
| `GET /{id}` | thông số + dòng thời gian sự kiện |
| `GET /{id}/track` | đường bay để phát lại (rút còn ≤ 20 000 điểm) |
| `GET /{id}/files/{tlog\|events\|track}` | tải file gốc đã giải nén (`{droneId}_{sessionId}.tlog` …) |

Web admin: *Drone › Hộp đen chuyến bay* (`/admin/flight-logs`, chi tiết `/admin/flight-logs/{id}`).

### 7.5 Biến môi trường

- **order-service**: `DRONE_FLIGHT_LOG_DIR` (mặc định `/data/drone-flight-logs`); dùng chung `DRONE_TELEMETRY_SECRET` § 5. Tham số `app.drone.flight-log.max-clock-skew-seconds` (600), `app.drone.flight-log.max-file-bytes` (25 MB); multipart tối đa 25 MB/file, 40 MB/request.
- **Pi**: `BLACKBOX_ENABLED` (true), `BLACKBOX_DIR` (trống ⇒ `~/lockr-drone/blackbox`), `BLACKBOX_RATE_HZ` (5, 1–50), `BLACKBOX_UPLOAD_URL` (https; http chỉ cho localhost), `BLACKBOX_KEEP_DAYS` (30), `BLACKBOX_MAX_DISK_MB` (2048), `BLACKBOX_PRE_ROLL_S` (30), `BLACKBOX_POST_ROLL_S` (10). Không có `DEVICE_KEY` ⇒ vẫn ghi, không tải lên.

Chưa có: tự kéo log `.bin` (dataflash) từ Pixhawk — để sau.
