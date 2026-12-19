# Hợp đồng MQTT — backend ↔ tủ

Nguồn sự thật cho mọi topic và payload giữa **iot-service** (backend) và **bộ điều khiển tủ** (Pi chạy `iot/main.py`, hoặc `iot/simulate_demo_cabinet.py`). Lý do chọn: [ADR-0008](../adr/0008-hop-dong-mqtt-backend-tu.md). Đổi bất kỳ thứ gì ở đây ⇒ sửa **cả hai phía** và contract test ở cả hai repo:

- backend: `iot-service/src/test/java/…/iot/service/LockerMqttServiceTest.java`, `GatewayProvisioningServiceTest.java` ([backend#33](https://github.com/LockR-Tech/backend/pull/33))
- iot: `tests/test_mqtt_contract.py` ([iot#9](https://github.com/LockR-Tech/iot/pull/9))
- giao diện gán thiết bị: [frontend#22](https://github.com/LockR-Tech/frontend/pull/22)

Phiên bản hợp đồng: **1.4** (2026-10-27) — lệnh cấu hình phần cứng `cabinet/{lockerId}/command/hw-config`, `panel.hardware` (§ 2.1). Bản 1.3 (2026-10-24): nhật ký điều khiển `cabinet/{lockerId}/event/control` (§ 2.2, § 4). Bản 1.2 (2026-10-24): cờ `lid` trên lệnh mở/đóng ô (§ 2.1). Bản 1.1 (2026-10-12): lệnh khởi động lại bộ điều khiển (§ 2.1, § 2.2). Bản 1: 2026-09-27.

## 1. Định danh

| Tên | Ý nghĩa | Ai đặt |
|---|---|---|
| `lockerId` | id số của **tủ** trong locker-service (`lockers.id`) | admin tạo tủ |
| `boxId` | id số của **ô** (`locker_boxes.id`), duy nhất toàn hệ thống | admin tạo ô |
| `boxNumber` | số ô in trên cửa, bắt đầu từ 1 | admin |
| `slotIndex` | vị trí ô trên bộ điều khiển, bắt đầu từ 0 — **luôn bằng `boxNumber − 1`** | iot-service tính |
| `mac` | MAC `wlan0` của Pi, chữ HOA, có dấu `:` (ví dụ `2C:CF:67:DB:C5:C3`) | Pi |

Pi đổi `slotIndex` ra chân phần cứng: `GPIO_RELAY_PINS[slotIndex]` và `GPIO_DOOR_PINS[slotIndex]` (GPIO), hoặc lệnh `T<slotIndex>` (Arduino). Đấu lệch thứ tự thì đổi thứ tự hai danh sách đó trong `.env` của Pi, **không** đánh số lại ô trên admin.

## 2. Vận hành — `cabinet/{lockerId}/…`

### 2.1 Backend → tủ (QoS 1)

**Mở ô** — `cabinet/{lockerId}/command/open`

```json
{ "commandId": "5f0c…", "boxId": 12, "box_id": 12, "slotIndex": 3, "action": "OPEN", "timeout": 15 }
```

- `timeout`: số giây cửa được phép mở, lấy từ `app.iot.door-open-timeout-seconds`. Pi hiện chưa dùng.
- `box_id`: bản sao của `boxId` cho giả lập cũ; sẽ bỏ ở phiên bản 2.
- Nếu iot-service không tra được `boxNumber` thì payload **không có** `slotIndex`. Khi đó Pi tra `boxId` trong sơ đồ đã setup (§ 3); không tra được thì trả `FAILED / UNKNOWN_SLOT`.
- `lid` (tuỳ chọn, mặc định không có): `true` ⇒ Pi **trượt nắp trên nóc tủ** thay vì kích relay cửa trước của ô. Trục: `lidAxis` nếu lệnh ghi rõ; không thì theo ô qua `LID1_BOXES` / `LID2_BOXES` trong `.env` Pi (số ô in trên cửa, ví dụ CAB-TU01 `LID1_BOXES=3`); ô không thuộc trục nào ⇒ `FAILED / NO_LID`, Pi **không** kích relay thay vào. Cả hai biến trống ⇒ mọi ô dùng trục 1. `panel` trả thêm `boxes` cho mỗi trục. Chỉ luồng drone thả hàng gửi cờ này (order-service, cả `open` lẫn `close`). Mở ô của khách, KTV, admin **không** có cờ ⇒ luôn kích relay, kể cả ô drone (khách lấy hàng bằng cửa trước). Nắp còn bị `LID_BYPASS_PHYSICAL_MOTION` (`.env` Pi, mặc định `true`) chặn: khi bật, Pi chỉ báo `SUCCESS` mà không quay động cơ.

**Đồng bộ trạng thái ô** — `cabinet/{lockerId}/command/sync` (không cần phản hồi)

```json
{ "boxId": 12, "state": "OCCUPIED", "orderId": 99 }
```

`state` ∈ `RESERVED | OCCUPIED | AVAILABLE | FAULT`; `orderId` có thể thiếu. Không kèm `slotIndex` để luồng đặt chỗ khỏi thêm một lời gọi sang locker-service; Pi vẫn chấp nhận nếu sau này có.

**Đóng ô** — `cabinet/{lockerId}/command/close`: dành sẵn; backend hiện chưa gửi. Payload và kết quả giống lệnh mở; `SUCCESS` khi cảm biến thấy cửa đóng.

**Khởi động lại bộ điều khiển** — `cabinet/{lockerId}/command/restart`

```json
{ "commandId": "9a1e…", "action": "RESTART" }
```

- Gửi khi KTV bấm "Khởi động lại" (`POST /api/locker-technician/devices/{id}/restart`). Chỉ khởi động lại tiến trình `lockr-controller`, **không** reboot máy.
- Pi gửi kết quả (§ 2.2) **rồi mới** thoát tiến trình với mã 75; systemd chạy lại `lockr-controller` (unit hiện dùng `Restart=on-failure`, mã khác 0 nên vẫn được chạy lại). Chạy lại xong Pi kết nối broker, gửi heartbeat/discovery như lúc khởi động.
- Lệnh chạy cùng hàng đợi với lệnh phần cứng: lệnh mở ô đang dở xong trước. Lệnh trùng (QoS 1 giao lại) chỉ được trả lời, không thoát lần nữa. `action` khác `RESTART` ⇒ `FAILED`, không thoát.

**Điều khiển nắp/thanh trượt** (bảng điều khiển tủ trên admin web — ADMIN + KTV tủ)

```json
// cabinet/{lockerId}/command/lid      { "commandId": "…", "axis": 1, "action": "open|close|home|stop" }
// cabinet/{lockerId}/command/lid-jog  { "commandId": "…", "axis": 1, "revolutions": 2, "direction": "open|close" }
// cabinet/{lockerId}/command/lid-tune { "commandId": "…", "axis": 1, "changes": { "rps": 1.5, "pulse_us": 1000, "steps_per_rev": 400 } }
// cabinet/{lockerId}/command/panel    { "commandId": "…" }
```

- Gửi khi ADMIN/KTV tủ bấm nút trên trang `/admin/cabinet-control` (`iot-service` `/api/locker-technician/cabinet/{lockerId}/…`). KTV chỉ điều khiển tủ mình phụ trách; ADMIN mọi tủ.
- Pi trả `cabinet/{lockerId}/command/{lid|lid-jog|lid-tune|panel}/result` cùng `commandId`. **Lệnh chạy nắp (lid, lid-jog) trả `ACCEPTED` ngay** (không chờ động cơ quay xong) — trang web poll `panel` mỗi 4 giây để xem trạng thái; `lid-tune` trả `SUCCESS` kèm `config`; `panel` trả `SUCCESS` kèm `lids` (mỗi trục: `axis`, `enabled`, `status`). Lỗi ⇒ `FAILED` kèm `errorCode` (`AXIS_DISABLED`, `BAD_ACTION`, `LID_BUSY`, `TOO_MANY_REVS`, `TUNE_REJECTED`, …) + `errorMessage`.
- `axis` 1 = trục nắp thứ nhất, 2 = trục thứ hai (chỉ khi `LID2_ENABLED=true`). Mở ô dùng lại lệnh `open` ở trên.
- Không cần đổi ACL: Pi đã đọc `cabinet/{lockerId}/command/#` và ghi `cabinet/{lockerId}/command/+/result`; `iot-service` đã subscribe `cabinet/+/command/+/result`.

**Cấu hình phần cứng** — `cabinet/{lockerId}/command/hw-config` (ADMIN bấm "Áp dụng xuống tủ" ở tab *Cấu hình phần cứng* của trang Điều khiển tủ)

```json
{ "commandId": "…", "config": {
  "relayPins": [5, 6, 13, 19, 26, 22, 23], "relayActiveHigh": true, "unlockMs": 1000,
  "doorPins": [4, 12, 16, 20, 21, 24, 25], "doorClosedLow": true, "requireDoorSensor": false,
  "lidBypassPhysicalMotion": false,
  "lids": [
    { "axis": 1, "enabled": true,  "pulPin": 18, "dirPin": 27, "homePin": 17, "endPin": 10, "openDirHigh": true, "limitActiveLow": true, "boxes": [3] },
    { "axis": 2, "enabled": false, "pulPin": 9,  "dirPin": 11, "homePin": 7,  "endPin": 8,  "openDirHigh": true, "limitActiveLow": true, "boxes": [2] } ] } }
```

- Chân là số **GPIO (BCM)**; phần tử thứ *i* của `relayPins` / `doorPins` là ô *i+1*. Ánh xạ sang `.env`: `GPIO_RELAY_PINS`, `GPIO_RELAY_ACTIVE_HIGH`, `UNLOCK_PULSE_MS`, `GPIO_DOOR_PINS`, `GPIO_DOOR_CLOSED_LOW`, `REQUIRE_DOOR_SENSOR`, `LID_BYPASS_PHYSICAL_MOTION`, `LID_*` / `LID2_*` (`ENABLED`, `PUL_PIN`, `DIR_PIN`, `HOME_PIN`, `END_PIN`, `OPEN_DIR_HIGH`, `LIMIT_ACTIVE_LOW`), `LID1_BOXES` / `LID2_BOXES`.
- Luật hợp lệ (giống nhau ở `iot/config/hardware_config.py` và `iot-service` `HardwareConfigValidator`): chỉ GPIO2–27; mỗi chân một việc (relay, cảm biến, chân của trục **đang bật**); số chân relay = số chân cảm biến (1–16); `unlockMs` 100–10000; ô dưới nắp có trong tủ và không thuộc cả hai trục.
- Pi kiểm tra ⇒ ghi `config/hardware_config.json` (bản trước giữ ở `.bak`) ⇒ đổi `open_dir_high`/`limit_active_low` trong `lid_tuning.json` theo ⇒ nếu đổi chân relay thì chạy `sudo -n python3 scripts/boot_relay_pins.py <chân>` để sửa dòng `gpio=…=op,dl` trong `config.txt` và `ExecStopPost` của `lockr-controller` ⇒ trả `cabinet/{lockerId}/command/hw-config/result` `{commandId, status: ACCEPTED, config, warnings[]}` (chờ broker xác nhận) ⇒ thoát mã 75 để systemd chạy lại. Lúc khởi động, `config/settings.py` đè file này lên `.env`; file hỏng hoặc sai luật ⇒ bỏ cả file, chạy theo `.env`.
- Sai luật ⇒ `FAILED` `errorCode: INVALID_CONFIG` kèm `errors[]`, không đổi gì. Không cập nhật được dòng an toàn lúc khởi động ⇒ vẫn `ACCEPTED`, kèm cảnh báo trong `warnings`.
- `panel` trả thêm `hardware` = cấu hình đang chạy (cùng định dạng) để trang so với bản đã lưu.
- Cùng file đó sửa được ngay trên Pi: bảng `/service` (chỉ nhận từ 127.0.0.1 / SSH tunnel) có `GET`/`PUT /service/api/hardware` `{config, wiring}` — cùng luật hợp lệ; đổi bản đồ chân thì Pi tự khởi động lại, chỉ sửa sơ đồ đấu dây thì không. Lệnh `hw-config` từ admin **giữ nguyên** sơ đồ đấu dây đã ghi trên Pi (file có thêm khoá `wiring`, Pi không dùng để chạy).
- iot-service lưu cấu hình theo tủ ở `iot_schema.cabinet_hardware_configs` (Flyway V9; kèm `wiring` = sơ đồ đấu dây chỉ để tra cứu). API: `GET` / `PUT /api/locker-technician/cabinet/{lockerId}/hardware`, `POST …/hardware/apply` — xem: ADMIN và KTV phụ trách tủ; lưu và áp dụng: **chỉ ADMIN**. Tủ chưa lưu ⇒ trả mẫu TU01 (`defaultTemplate: true`). Mỗi lần áp dụng ghi một dòng nhật ký `HW_CONFIG` (§ 2.2).

**Wi-Fi của Pi** — `cabinet/{lockerId}/command/wifi` (ADMIN ở tab *Mạng & màn hình* của trang Điều khiển tủ; xem trạng thái: cả KTV phụ trách tủ)

```json
{ "commandId": "…", "action": "status" }
{ "commandId": "…", "action": "scan" }
{ "commandId": "…", "action": "switch",   "name": "FPTU_Library" }
{ "commandId": "…", "action": "add",      "ssid": "Phong lab", "passwordEnc": "<base64>", "priority": 30 }
{ "commandId": "…", "action": "delete",   "name": "Anh Huy" }
{ "commandId": "…", "action": "priority", "name": "TH HOUSE P1", "priority": 100 }
{ "commandId": "…", "action": "auto",     "auto": { "enabled": true, "marginPercent": 20, "minSignal": 50, "intervalSeconds": 60 } }
```

- Pi trả `…/wifi/result` `{commandId, status: SUCCESS, action, result}` hoặc `FAILED` kèm `errorCode` (`UNKNOWN_ACTION`, `NO_WIFI` — máy không có NetworkManager, `NOT_FOUND`, `INVALID`, `WIFI_ERROR`) + `errorMessage`. Lệnh Wi-Fi chạy hàng đợi riêng trên Pi (`NetCmd`), không bắt lệnh mở ô chờ quét sóng.
- `status` ⇒ `result = {current, saved[], visible[], lastSwitch, auto, publicKey}`: `current` như `network` của nhịp tim; `saved` = mạng đã lưu `{name, ssid, autoconnect, priority, active}`; `visible` = sóng NetworkManager đang giữ (không quét lại) `{ssid, signal, channel, band, security, inUse}`; `lastSwitch` = kết quả lần chuyển gần nhất `{target, previous, trigger: manual|admin|auto, ok, reverted, error, at}`; `auto` = cấu hình + quyết định gần nhất của bộ tự chuyển. `scan` quét lại sóng (vài giây) ⇒ `result = {visible[]}`.
- `switch` trả `SUCCESS {switching, from, to, trigger: "admin"}` ngay; Pi chờ 2 giây (cho kết quả kịp tới broker) rồi chạy `scripts/wifi_switch.py` tách rời: mạng mới không có IPv4 / không ping được gateway trong ~60 giây ⇒ tự quay về mạng cũ. Kết quả ghi `config/wifi_switch_result.json`, thấy lại ở `lastSwitch`.
- **Mật khẩu không đi qua broker dạng rõ:** Pi giữ khoá RSA-2048 riêng (`config/wifi_key.pem`, tạo lần đầu) và gửi khoá công khai (SPKI DER base64) ở `status.result.publicKey`; iot-service mã hoá mật khẩu bằng RSA-OAEP SHA-256 / MGF1 SHA-256 thành `passwordEnc`. Không có `passwordEnc` ⇒ mạng mở. `add` chỉ lưu, không chuyển ngay. Mật khẩu không ghi vào nhật ký.
- **Tự chuyển sang Wi-Fi mạnh hơn** (`iot/services/wifi_auto.py`, cấu hình `config/wifi_auto.json`, mặc định **tắt**): mỗi `intervalSeconds` (30–900) Pi quét sóng; chuyển sang mạng **đã lưu, còn tự nối** khi sóng ≥ `minSignal` % (20–95) và hơn mạng đang dùng ≥ `marginPercent` điểm (5–60), đúng 2 lần quét liên tiếp, và đã qua 10 phút từ lần chuyển gần nhất (bằng tay hay tự động). Chuyển bằng cùng script có đường lui (`trigger: auto`). Pi tủ TU01 còn timer cũ `wifi-prefer.timer` luôn kéo về "TH HOUSE P1" — bật tính năng này thì tắt timer đó.
- iot-service: `GET /api/locker-technician/cabinet/{lockerId}/network` ⇒ `{live, lastReport}` (`live` = kết quả `status`, đã bỏ `publicKey`; `lastReport` = `network` của nhịp tim gần nhất, giữ trong bộ nhớ); `POST …/network/wifi/{scan|switch|add|delete|priority|auto}` (chỉ ADMIN, body như trên nhưng `add` gửi `password` thường qua HTTPS). Mỗi lệnh đổi Wi-Fi ghi nhật ký `WIFI_<ACTION>`.

**Màn kiosk** — `cabinet/{lockerId}/command/kiosk` (chỉ ADMIN)

```json
{ "commandId": "…", "mode": "maintenance", "message": "Tủ bảo trì tới 15:00" }
{ "commandId": "…", "action": "reload" }
{ "commandId": "…", "action": "lang", "lang": "en" }
{ "commandId": "…" }
```

- `mode` ∈ `customer` (màn khách) · `status` (trạng thái kỹ thuật: Wi-Fi, IP, MAC, tủ đang phục vụ) · `maintenance` (tạm ngưng phục vụ + `message` ≤ 200 ký tự; khách không thao tác được). `action` (làm một lần) ∈ `reload` (tải lại trang kiosk) · `home` (bỏ phiên khách đang dở, về màn chính) · `lang` (đổi ngôn ngữ, `lang` vi | en). Không có `mode`/`action` ⇒ chỉ trả trạng thái.
- Pi lưu `config/kiosk_display.json` (giữ qua khởi động lại), trả `…/kiosk/result` `{commandId, status, kiosk}` với `kiosk = {mode, message, lang, reloadSeq, homeSeq, langSeq, updatedAt, kioskOnline, kioskSeenSecondsAgo, showing}`. Sai ⇒ `FAILED / INVALID`. `panel` trả thêm `kiosk` (trang web poll 4 giây).
- Kiosk (`iot/ui`) hỏi `GET /kiosk/display?showing=<màn đang hiện>` trên API cục bộ của Pi mỗi 3 giây; action là bộ đếm tăng dần, kiosk chỉ làm khi bộ đếm đổi so với lúc mở trang. `kioskOnline` = kiosk hỏi trong 20 giây gần nhất. Pi chưa gán tủ thì kiosk luôn hiện mã QR gán.
- iot-service: `POST /api/locker-technician/cabinet/{lockerId}/kiosk` `{mode?, message?, action?, lang?}`; ghi nhật ký `KIOSK_<MODE|ACTION>`.

### 2.2 Tủ → backend

**Chỉ nhận từ bộ điều khiển đã gán.** Kết quả lệnh, trạng thái cửa và nhịp tim đều mang `macAddress` của Pi. Tủ đã có bộ điều khiển admin gán (`gateway_devices.locker_id`, § 3) ⇒ iot-service chỉ nhận ba loại tin này khi `macAddress` trùng MAC đã gán (không phân biệt hoa thường); thiếu MAC hoặc MAC khác ⇒ bỏ qua và ghi cảnh báo (mỗi nguồn, mỗi tủ tối đa 10 phút một dòng): kết quả không hoàn tất lệnh đang chờ, trạng thái cửa không ghi vào `box_hardware_status`, nhịp tim không giữ tủ "Hoạt động" (thiết bị có MAC vẫn được cập nhật "thấy lần cuối"). Tủ chưa gán bộ điều khiển ⇒ nhận như cũ (chạy cục bộ, giả lập). MAC đã gán được nhớ 30 giây, gán / gỡ có hiệu lực sau tối đa chừng đó; không tra được DB ⇒ giữ MAC đã biết, chưa biết thì nhận. `event/control` không lọc (bỏ trùng bằng `eventId`); kết quả lệnh nắp drone mà order-service tự nghe cũng không qua bộ lọc này. Pi bản cũ không gửi MAC ⇒ cập nhật iot trước backend (`CabinetControllerGuard`, F3-G26).

**Kết quả mở** — `cabinet/{lockerId}/command/open/result` (QoS 1)

```json
{
  "commandId": "5f0c…", "boxId": 12, "slotIndex": 3,
  "status": "SUCCESS", "hwState": "OPEN",
  "errorCode": null, "errorMessage": "Door opened",
  "macAddress": "2C:CF:67:DB:C5:C3",
  "timestamp": "2026-09-27T10:00:03+00:00"
}
```

- Backend khớp bằng `commandId`, chờ tối đa `app.iot.unlock-wait-seconds`. `status = "FAILED"` ⇒ "Hardware failed to open"; hết giờ ⇒ "IoT device timeout".
- `SUCCESS` nghĩa là relay đã chạy **và** cảm biến thấy cửa mở sau thời gian chờ lò xo. Nếu đặt `REQUIRE_DOOR_SENSOR=false` trên Pi thì chỉ cần relay chạy (dùng khi cảm biến chưa nối).

| `errorCode` | Khi nào |
|---|---|
| `JAMMED` | Relay chạy nhưng cảm biến vẫn thấy cửa đóng (kẹt cửa, hoặc cảm biến chưa nối — khi đó đặt `REQUIRE_DOOR_SENSOR=false`) |
| `UNKNOWN_SLOT` | Không có `slotIndex` và không tra được `boxId` trong sơ đồ |
| `INVALID_SLOT` | `slotIndex` vượt số ô phần cứng |
| `NO_LID` | Lệnh có `lid: true` nhưng ô không nằm dưới nắp trục nào (`LID1_BOXES` / `LID2_BOXES`) |
| `UNKNOWN_SLAVE`, `GPIO_NOT_STARTED` | Cấu hình GPIO sai hoặc chưa khởi động (`HARDWARE_BACKEND=gpio`) |
| `POSITION_UNKNOWN` | Lệnh nắp drone (`lid: true`) đã nhận trước khi Pi khởi động lại mà vị trí nắp không rõ (hoặc lệnh bị cắt giữa chừng): không chạy lại, cần kỹ thuật viên kiểm tra |
| `INTERRUPTED` | Lệnh mở cửa ô bị cắt ngang trước khi có kết quả (tiến trình dừng): không mở lại, ô có thể đã mở |
| `TIMEOUT`, `SERIAL_ERROR` | Arduino không trả lời hoặc lỗi cổng RS485 (`HARDWARE_BACKEND=rs485`) |
| `HW_ERROR` | Lỗi phần cứng khác; chi tiết nằm ở `errorMessage` |

Lệnh gửi lại với cùng `commandId` (QoS 1, hết giờ chờ) không chạy motor / nhả khoá lần hai: Pi ghi `commandId` và kết quả ra `config/command_journal.json` (nhớ `DRONE_LID_COMMAND_MEMORY_S`, kể cả qua khởi động lại) và trả lại đúng kết quả cũ kèm `"duplicate": true`.

Lệnh mở xếp hàng trên Pi: mỗi lúc chỉ một khoá có điện, lệnh sau chờ lệnh trước (khoảng 3 giây mỗi lệnh).

**Trạng thái cửa** — `cabinet/{lockerId}/locker/{slotIndex}/status` (QoS 1), gửi mỗi khi cảm biến đổi trạng thái

```json
{ "slotIndex": 3, "boxId": 12, "hwState": "OPEN", "doorOpen": true, "macAddress": "2C:CF:67:DB:C5:C3", "timestamp": "…" }
```

- `hwState` ∈ `OPEN | CLOSED`, theo cảm biến **cửa trước** của ô. `OPEN` kéo dài quá mốc admin là "cửa quên đóng", tính cho mọi loại ô kể cả ô drone (F3-G34).
- Nắp trượt của ô drone **không** gửi topic này: trạng thái nắp chỉ đi theo kết quả lệnh `open` / `close` có `lid: true`. iot-service ghi nắp mở là `OPEN` nhưng không đặt `open_since`, nên nắp mở lúc drone thả hàng không thành "cửa quên đóng"; cửa trước đang mở thì kết quả lệnh nắp không đổi trạng thái của ô.
- Pi chỉ gửi `boxId` khi biết (từ sơ đồ setup, hoặc từ lệnh gần nhất cho ô đó). Backend dùng `boxId` nếu có, nếu không thì tra ô có `boxNumber = slotIndex + 1` trong tủ `lockerId`.

**Nhịp tim** — `cabinet/{lockerId}/heartbeat` (QoS 0, mỗi 60 giây)

```json
{
  "cabinetId": "1", "status": "online", "macAddress": "2C:CF:67:DB:C5:C3",
  "firmwareVersion": "v1.0.0", "uptime": 3600,
  "lockers": [ { "slotIndex": 0, "boxId": 12, "hwState": "CLOSED" } ],
  "network": { "connected": true, "connection": "TH HOUSE P1", "ssid": "TH HOUSE P1", "signal": 72,
               "band": "2.4 GHz", "channel": 11, "ip": "192.168.0.102", "autoSwitch": false },
  "timestamp": "…"
}
```

`network` (Pi có NetworkManager; không có thì thiếu khoá): Wi-Fi đang dùng, đọc không quét lại. iot-service giữ bản gần nhất mỗi tủ trong bộ nhớ (`CabinetNetworkCache`) để admin web vẫn thấy khi tủ vừa mất kết nối.

Backend ghi `device_statuses` với `deviceId` = `macAddress` (nếu thiếu thì lấy đoạn `{lockerId}` của topic) và `lockerId` = đoạn topic; đồng thời cập nhật "thấy lần cuối" của thiết bị trong `gateway_devices`. Pi gửi một nhịp ngay mỗi lần (lại) kết nối broker.

**Kết quả khởi động lại** — `cabinet/{lockerId}/command/restart/result` (QoS 1)

```json
{ "commandId": "9a1e…", "status": "ACCEPTED", "macAddress": "2C:CF:67:DB:C5:C3" }
```

- `status` ∈ `ACCEPTED | FAILED`; `FAILED` kèm `errorMessage`. Pi chờ broker xác nhận kết quả tối đa 5 giây rồi vẫn thoát.
- Backend khớp bằng `commandId`, chờ tối đa `app.iot.unlock-wait-seconds` (như lệnh mở); hết giờ ⇒ REST trả `status: TIMEOUT`. REST trả `data: {accepted, status: ACCEPTED|TIMEOUT|FAILED, message, deviceId, lockerId}`; mỗi lần ghi một dòng `box_access_logs` (`boxId` 0, `credentialType` MASTER, `result` RESTART_ACCEPTED | RESTART_TIMEOUT | RESTART_FAILED).
- Backend đã subscribe `cabinet/+/command/+/result` nên không cần subscription mới. Pi bản cũ không trả lời ⇒ backend báo TIMEOUT.

**Nhật ký điều khiển** — `cabinet/{lockerId}/event/control` (QoS 1). Pi gửi sau **mỗi lần kích relay** và **mỗi lượt chạy nắp kết thúc**, bất kể lệnh từ đâu (backend, kiosk, bảng `/service` trên Pi).

```json
{ "eventId": "3f2a…", "action": "LID_CLOSE", "status": "STOPPED", "axis": 1, "revolutions": 42.5,
  "message": "về phía đóng, dừng giữa chừng", "occurredAt": "2026-10-24T08:40:47+00:00" }
{ "eventId": "8c1d…", "action": "BOX_OPEN", "status": "OK", "slotIndex": 3, "boxId": 41,
  "message": "Kích relay ô 4 trong 3000 ms (lệnh từ hệ thống)", "occurredAt": "…" }
```

- `action` ∈ `BOX_OPEN | BOX_TEST | BOX_OPEN_BLE | BLE_REJECTED | LID_OPEN | LID_CLOSE | LID_HOME | LID_JOG`; `status` ∈ `OK | STOPPED | FAILED`. Trường không có giá trị thì bỏ hẳn.
- **Mở ô qua Bluetooth** (`BOX_OPEN_BLE`, `BLE_REJECTED`) kèm `nonce` (hex 16 ký tự của mã), `userId`, `boxNumber`; mở được nhưng cửa vẫn đóng ⇒ `status: FAILED`, `errorCode: JAMMED`. Nonce thuộc mã **theo đơn** ⇒ iot-service chuyển trạng thái đơn như mở bằng PIN/QR ([ble-open-contract § 7](ble-open-contract.md#7-mở-ô-theo-đơn)); nonce của mã thử ⇒ chỉ ghi nhật ký.

```json
{ "eventId": "a71e…", "action": "BOX_OPEN_BLE", "status": "OK", "slotIndex": 0, "boxNumber": 1,
  "nonce": "9f3c2a1b0d4e5f67", "userId": 42, "message": "Mở ô 1 qua Bluetooth (tài khoản #42)", "occurredAt": "…" }
```
- **Không mất khi tủ mất mạng:** Pi ghi sự kiện vào `config/control_log_outbox.jsonl` (`CONTROL_LOG_FILE`, fsync) **trước**, rồi mới gửi theo thứ tự; chỉ xoá dòng khi broker xác nhận (PUBACK). Mất mạng hoặc Pi khởi động lại thì gửi tiếp khi có mạng. File giữ tối đa 5000 dòng (bỏ dòng cũ nhất).
- Có thể tới **muộn hoặc lặp**: backend giữ `occurredAt` làm giờ xảy ra (đồng hồ Pi lệch về tương lai quá 5 phút thì lấy giờ nhận) và bỏ trùng theo `eventId` (cột `UNIQUE`). `slotIndex` ⇒ `boxNumber = slotIndex + 1`.
- iot-service lưu vào `cabinet_control_logs` (source `CABINET`), cùng bảng với lệnh admin/KTV gửi từ trang "Điều khiển tủ" (source `WEB`, ghi ngay kể cả khi `TIMEOUT`; lệnh `panel` không ghi vì trang hỏi 4 giây một lần). Đọc: `GET /api/locker-technician/cabinet/{lockerId}/logs?limit=100` (tối đa 200, mới nhất trước, cùng phân quyền với điều khiển tủ).

## 3. Cấp phát — `iot/{mac}/…`

Trình tự: Pi khởi động → báo discovery → admin gán Pi vào tủ trên web → backend gửi setup → Pi mở thử từng ô (tuỳ chọn) → báo kết quả → lưu `lockerId` và sơ đồ ô → subscribe `cabinet/{lockerId}/command/#`.

**Pi báo mình** — `iot/{mac}/discovery/result` (QoS 1). Gửi mỗi lần (lại) kết nối broker, khi phần cứng kết nối lại, sau setup/clear-setup, và khi được yêu cầu. iot-service lưu vào bảng `gateway_devices`; màn admin gọi `GET /api/admin/iot/gateways`, gán bằng `POST /api/admin/iot/gateways/{id}/assign {lockerId, testDoors}` (cùng `…/unassign`, `…/discover`, `DELETE …/{id}`).

```json
{
  "macAddress": "2C:CF:67:DB:C5:C3", "firmwareVersion": "v1.0.0", "hardware": "gpio",
  "lockerId": 1, "slaves": [ { "slaveId": 1, "availableSlots": 7 } ],
  "timestamp": "…"
}
```

`lockerId` là tủ Pi đang phục vụ (đã setup, hoặc lấy từ `LOCKER_ID` trong `.env`); `null` nếu chưa có.

**Yêu cầu báo lại** — `iot/{mac}/discovery/start`: `{ "maxCabinets": 1 }`

**Gán tủ** — `iot/{mac}/command/setup` (QoS 1)

```json
{
  "action": "SETUP_LOCKERS", "commandId": "…", "macAddress": "2C:CF:67:DB:C5:C3",
  "lockerId": 1, "cabinetId": "1", "cabinetCode": "CAB-TU01", "slaveId": 1,
  "totalRows": 7, "totalColumns": 1, "testDoors": true, "testTimeout": 10,
  "lockerLayout": [ { "boxId": 12, "slotIndex": 0, "row": 1, "column": 0, "label": "1" } ]
}
```

- `macAddress` phải khớp MAC của Pi, nếu không Pi bỏ qua.
- `testDoors = true`: Pi mở lần lượt từng ô và đọc cảm biến. `false`: chỉ lưu sơ đồ, không mở ô nào.
- Sơ đồ có ô vượt số ô phần cứng ⇒ Pi từ chối với `FAILED`.

**Tiến độ và kết quả** — `iot/{mac}/setup/progress` (mỗi ô) và `iot/{mac}/setup/result`

```json
{
  "commandId": "…", "cabinetId": "1", "lockerId": 1, "status": "COMPLETED",
  "summary": { "total": 7, "totalOk": 7, "totalFail": 0, "duration": 24 },
  "lockers": [ { "slotIndex": 0, "boxId": 12, "row": 1, "column": 0, "testResult": "OK",
                 "hwState": "CLOSED", "responseTimeMs": 3012, "errorCode": null, "errorMessage": null } ],
  "timestamp": "…"
}
```

`status` ∈ `COMPLETED | PARTIAL | FAILED`. Pi chỉ lưu khi khác `FAILED`, và **lưu xong mới gửi kết quả** — thấy `COMPLETED` là gửi lệnh mở được ngay. Sơ đồ sai (ô vượt phần cứng, `slotIndex` hỏng) ⇒ `FAILED` kèm `errorMessage`, không có `lockers`.

**Gỡ khỏi tủ** — `iot/{mac}/command/clear-setup`: `{ "action": "CLEAR_SETUP", "commandId": "…" }`. Pi xoá sơ đồ, quay về `LOCKER_ID` trong `.env` (nếu có).

## 4. Kết nối và phân quyền

| | Dev / hiện tại | Production (sau § 6) |
|---|---|---|
| Broker | `broker.hivemq.com` công khai | Mosquitto 2 trong `backend/docker-compose.yml` (profile `mqtt`) |
| iot-service vào | `tcp://broker.hivemq.com:1883` | `tcp://mosquitto:1883` trong mạng Docker, tài khoản `iot-service` |
| Pi vào | TLS `broker.hivemq.com:8883` | `wss://api.locker-drone.tech/mqtt` (Nginx 443 → `127.0.0.1:9001`) |
| Xác thực | không | mỗi Pi một tài khoản, username = **MAC viết liền** (`2CCF67DBC5C3`); `allow_anonymous false` |

File mật khẩu của Mosquitto cấm dấu `:` trong tên, nên tên đăng nhập bỏ dấu `:`; topic vẫn dùng MAC có dấu `:`. Client id của Pi cũng là MAC viết liền — hai tiến trình cùng MAC sẽ đá nhau ra khỏi broker.

**ACL** (`backend/infra/mosquitto/acl.base` + `devices.acl` do `mqtt-device.sh` sinh):

| Ai | Đọc | Ghi |
|---|---|---|
| `iot-service` | `cabinet/#`, `iot/#` | `cabinet/#`, `iot/#` |
| Pi `2CCF67DBC5C3` gắn tủ `{lockerId}` | `cabinet/{lockerId}/command/#`, `iot/{MAC}/command/#`, `iot/{MAC}/discovery/start` | `cabinet/{lockerId}/command/+/result`, `cabinet/{lockerId}/locker/+/status`, `cabinet/{lockerId}/heartbeat`, `cabinet/{lockerId}/event/control`, `iot/{MAC}/discovery/result`, `iot/{MAC}/setup/#` |
| Tài khoản không phải MAC (giả lập) | `cabinet/{lockerId}/command/#` | `cabinet/{lockerId}/command/+/result`, `…/locker/+/status`, `…/heartbeat` |

Thiết bị **không** ghi được `…/command/open` và không nhận lệnh của tủ khác. Mosquitto vẫn trả SUBACK thành công khi subscribe ngoài quyền nhưng không giao tin — muốn kiểm quyền thì xem tin có tới hay không. `lockerId` = `*` cho quyền mọi tủ, chỉ dùng cho giả lập `simulate_demo_cabinet.py` (nó nghe `cabinet/+/command/…` nhưng chỉ trả lời các tủ liệt kê trong `SIM_CABINETS`).

Lệnh khởi động lại không cần đổi ACL: Pi đã đọc `cabinet/{lockerId}/command/#` (gồm `…/command/restart`) và ghi `cabinet/{lockerId}/command/+/result` (gồm `…/restart/result`); `iot-service` ghi `cabinet/#`. Thiết bị vẫn không gửi được lệnh restart cho tủ khác.

Kiểm chứng 2026-09-27 trên Docker (Mosquitto 2.1 + Nginx TLS): ẩn danh và sai mật khẩu bị từ chối; Pi không gửi được lệnh mở, không nhận lệnh tủ khác, không giả được discovery của Pi khác; Pi tự nối và subscribe lại sau khi broker khởi động lại.

## 5. Biến môi trường

**iot-service** (`.env` của VM, truyền qua `docker-compose.yml`): `MQTT_BROKER_URL` (mặc định HiveMQ công khai), `MQTT_USERNAME`, `MQTT_PASSWORD` (secret). Mosquitto: `COMPOSE_PROFILES=mqtt`, `MQTT_IOT_SERVICE_PASSWORD` (secret, cùng giá trị với `MQTT_PASSWORD`), tuỳ chọn `MQTT_DEVICES_DIR` (mặc định `/etc/lockr/mosquitto`) và `MQTT_WS_PORT` (mặc định `9001`).

**Pi** (`~/iot/.env`):

| Biến | Ý nghĩa | Mặc định |
|---|---|---|
| `LOCKER_ID` | tủ dự phòng khi chưa được gán trên admin | trống |
| `REQUIRE_DOOR_SENSOR` | mở/thử ô chỉ `SUCCESS` khi cảm biến thấy cửa mở | `true` |
| `MQTT_BROKER`, `MQTT_PORT_SSL` | máy chủ và cổng TLS | — , `8883` |
| `MQTT_USE_TLS` | bật TLS | `true` |
| `MQTT_TRANSPORT` | `tcp` hoặc `websockets` | `tcp` |
| `MQTT_WS_PATH` | đường dẫn WebSocket | `/mqtt` |
| `MQTT_USERNAME`, `MQTT_PASSWORD` | tài khoản thiết bị (username = MAC viết liền) | trống |
| `MQTT_CA_CERTS` | file CA (PEM) nếu broker dùng chứng chỉ riêng | trống = kho CA hệ điều hành |

## 6. Bật broker riêng trên VM

Chưa bật thì hệ thống vẫn chạy trên HiveMQ công khai như trước. Các bước (chạy trên VM, trong thư mục backend đã deploy):

1. Thêm vào `.env` của VM: `COMPOSE_PROFILES=mqtt`, `MQTT_IOT_SERVICE_PASSWORD=<openssl rand -hex 24>`.
2. Cấp tài khoản cho từng Pi: `sudo infra/mosquitto/mqtt-device.sh add 2C:CF:67:DB:C5:C3 <lockerId>`. Script in `MQTT_USERNAME=…` và `MQTT_PASSWORD=…` **một lần** — chép vào `.env` của Pi. Gán Pi sang tủ khác trên admin thì chạy `mqtt-device.sh move <MAC> <lockerId mới>` cho khớp.
3. `sudo infra/azure/enable-mqtt-websocket.sh` — thêm `location = /mqtt` vào vhost HTTPS của certbot, chạy `nginx -t` (lỗi thì trả lại file cũ), reload.
4. `docker compose up -d mosquitto`, rồi thêm `MQTT_BROKER_URL=tcp://mosquitto:1883`, `MQTT_USERNAME=iot-service`, `MQTT_PASSWORD=<như bước 1>` và `docker compose up -d iot-service`.
5. Trên Pi, trong `~/iot/.env`: `MQTT_BROKER=api.locker-drone.tech`, `MQTT_PORT_SSL=443`, `MQTT_TRANSPORT=websockets`, cùng hai dòng ở bước 2; rồi `sudo systemctl restart lockr-controller`.
6. Kiểm tra: `journalctl -u lockr-controller` có `MQTT Connected`; admin → Tủ → sơ đồ → khung **Bộ điều khiển tủ** thấy Pi online. Giả lập (nếu dùng): `mqtt-device.sh add sim-demo '*'`, chạy với `MQTT_BROKER_URL=wss://api.locker-drone.tech/mqtt`.

Quay lại HiveMQ: xoá ba biến `MQTT_*` của iot-service trong `.env` rồi `docker compose up -d iot-service`; trên Pi đặt lại `MQTT_BROKER=broker.hivemq.com`, `MQTT_PORT_SSL=8883`, `MQTT_TRANSPORT=tcp` và bỏ tài khoản.
