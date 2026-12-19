# Chạy hệ thống trên máy cá nhân

Lệnh để dựng từng thành phần Lock.R trên máy mình, cổng mặc định, và những cái bẫy đã thực sự gặp. Dành cho người vừa vào dự án hoặc vừa đổi máy.

> **Chỉ sửa giao diện thì không cần dựng backend.** Admin web gọi `VITE_API_BASE_URL`, mặc định `https://api.locker-drone.tech` (`frontend/fe/src/constants/api-paths.ts:5-6`); kiosk proxy `/api` sang cùng địa chỉ; app mobile đọc `API_BASE_URL` từ `.env` cũng trỏ production. Cả nhóm dùng chung một server + một database — **thao tác trên máy bạn là thao tác trên dữ liệu thật**. Sửa backend hoặc không muốn đụng dữ liệu thật thì dựng backend trên máy: [§ Chạy backend trên máy](#chạy-backend-trên-máy).

Đường dẫn ví dụ `D:\LockR\…` — thay bằng thư mục bạn clone các repo. Dựng Raspberry Pi cho tủ thật: [03-hardware/controller-wiring-guide.md § 4](../03-hardware/controller-wiring-guide.md#4-nạp-firmware-và-cấu-hình-phần-mềm).

## Yêu cầu công cụ

| Công cụ | Bản đã kiểm | Dùng cho |
|---|---|---|
| Flutter | 3.44.9 stable (Dart SDK `^3.11.5`) | mobile |
| Node.js | 24.x | admin web, landing page, kiosk |
| uv | 0.12.x | giả lập tủ IoT (Python) |
| Android SDK | có emulator `Pixel_9` | mobile trên máy ảo |
| Docker Desktop | mới | chỉ khi chạy backend trên máy |
| JDK · Maven | 21 (`backend/pom.xml:38`) · 3.9+ — repo **không có** `mvnw` | chỉ khi chạy backend trên máy |

## Bảng tra nhanh

| Thành phần | Thư mục | Lệnh | Cổng |
|---|---|---|---|
| Admin web | `frontend/fe` | `npm run dev` | 3000 (`strictPort`) |
| Landing page | `frontend/landingPage` | `npm run dev` | 5173 |
| Kiosk (màn hình tại tủ) | `iot/ui` | `npm run dev` | 3002 |
| Bảng thử kiosk ảo (chọn tình huống, tủ ảo = bộ điều khiển Pi thật + phần cứng giả) | `iot/tests/kiosk-thu` | mở https://api.locker-drone.tech/thu-kiosk/ (trạm thử trên VM) · chạy trên máy: `Chay-thu-kiosk.cmd cuc-bo` | — · trên máy: 3010 (+ kiosk 3002) |
| Mobile (máy ảo) | `mobile` | `flutter run -d emulator-5554` | — |
| Mobile (trình duyệt) | `mobile` | `flutter run -d chrome` | ngẫu nhiên |
| Giả lập tủ IoT | `iot` | `SIM_CABINETS=<id tủ> uv run python simulate_demo_cabinet.py` | — (MQTT) |
| Backend (tuỳ chọn) | `backend` | `mvn -B clean package -DskipTests` → `docker compose up -d --build` | 18080 (gateway) |

Cổng lấy từ `vite.config` của từng repo nên chạy mặc định là đủ, không đụng nhau. Đừng ép `--port` nếu không có lý do.

## Admin web

```powershell
cd D:\LockR\frontend\fe
npm install      # lần đầu
npm run dev
```

→ http://localhost:3000

## Landing page

```powershell
cd D:\LockR\frontend\landingPage
npm run dev
```

→ http://localhost:5173

## Kiosk

```powershell
cd D:\LockR\iot\ui
npm install      # lần đầu
npm run dev
```

→ http://localhost:3002 — chọn tủ ở dropdown đầu trang, hai luồng **Mở Tủ / Nhận Đồ** (mã PIN hoặc QR) và **Gửi Đồ / Thuê Tủ**.

### Bảng thử kiosk ảo

Muốn thử kiosk theo **tình huống** mà không cần tủ thật: mở **https://api.locker-drone.tech/thu-kiosk/** (bấm đúp `iot/tests/kiosk-thu/Chay-thu-kiosk.cmd` cũng chỉ mở link này). Không cài gì, không đăng nhập; link công khai, không mật khẩu.

**Trạm thử trên VM** chạy sẵn mọi tủ ảo, ngày đêm (container `lockr-thu-kiosk`); bảng thử và kiosk ảo nằm chung một trang. Mỗi người chọn một tủ; hai người chọn cùng tủ thì thấy chung cửa ô (ai cũng đóng được), tình huống đang xem là riêng từng trình duyệt. Trang nhớ tủ đã chọn (`?tu=<id>` trên địa chỉ).

Chạy trên chính máy mình (sửa công cụ, hoặc khi trạm thử chưa cài): `Chay-thu-kiosk.cmd cuc-bo` hoặc `./tests/kiosk-thu/chay-thu-kiosk.sh cuc-bo` trong thư mục `iot`. Cần Node.js và uv (hoặc Python 3.10+; không cần PostgreSQL); kiosk ở 3002, bảng điều khiển ở http://127.0.0.1:3010, một tủ ảo chạy trên máy đó (tủ nào trạm thử đang chạy thì báo "Tủ đang bận").

**Bảng thử chỉ là phần cứng của tủ.** Mỗi tủ ảo chạy đúng bộ điều khiển của Pi (`main.py`), chỉ khoá và cảm biến cửa là giả. Công cụ không đăng nhập, không tạo đơn, không lưu mật khẩu: người thử đặt đơn trên app bằng **tài khoản đang có trên production** rồi gõ mã trên kiosk ảo như khách. Lệnh mở ô, heartbeat, đơn, mã, phiếu, thông báo và email đi qua production và tới đúng người.

Cách thử (từ 16/12/2026 bảng thử **chỉ hướng dẫn**, F3-G27: không chạy, không giữ / đóng cửa, không chấm):

1. Chọn **tủ** ở thanh trên cùng, chờ chip "Tủ ảo Hoạt động" (ô chọn tủ ghi kèm tủ nào chưa gán, đang bận, có người đang thử).
2. Bấm một trong 10 **tình huống** (lấy hàng / gửi hàng / thuê ô / mã sai; đóng cửa ngay hay quên đóng — F3-G26, F3-G27; tạo đơn gửi ngay tại kiosk — F2-G16): cột phải hiện **hướng dẫn** của tình huống đó — Chuẩn bị, Các bước, Kết quả cần thấy — đã điền tên tủ, KTV phụ trách, mốc "Báo cửa ô quên đóng sau"; **N** = số ô kiosk báo mở. Trình duyệt nhớ tình huống đang xem.
3. Người thử tự làm từ đầu tới cuối trên app / kiosk. **Cửa ô không tự đóng**: thẻ *Cửa ô* liệt kê mọi ô đang mở, mỗi ô có đồng hồ "mở được" (canh mốc quên đóng) và nút *Đóng cửa ô #N* — đóng ngay, để quên qua mốc, hay để mở ~45 giây rồi đóng là do người thử bấm.
4. Tự đối chiếu *Kết quả cần thấy*: mục ghi "Xem trạng thái ô" đọc ở thẻ *Trạng thái ô trên hệ thống* (sơ đồ công khai của tủ, 3 giây một lần; ô "Chờ KTV kiểm tra" = có phiếu cửa quên đóng); mục khác (đơn, phiếu, thông báo, chữ trên kiosk) xem trên app / web admin theo gợi ý dưới mục. Ô drone cũng có phiếu cửa quên đóng như ô thường (F3-G34): lấy hàng drone bằng mã rồi để cửa mở quá mốc.

API chạy tình huống cũ (`api/chay`, `api/bat-dau`, `api/danh-dau`: giữ đúng lần mở theo trạng thái ô, tự chấm) vẫn còn trong `phien_thu.py` nhưng giao diện không gọi nữa.

Không chọn tình huống cũng dùng như tủ thật: ô mở thì đứng mở tới khi bấm *Đóng cửa ô #N*. **Lưu ý:** trạm thử chạy cả các tủ demo — ai mở ô tủ demo từ app mà không ai bấm đóng thì cửa đứng mở và quá mốc sẽ có phiếu "Cửa ô quên đóng".

Dùng được **mọi tủ ảo**, tức mọi tủ trừ tủ thật CAB-TU01; công cụ (và cả bộ điều khiển ảo) từ chối tủ thật theo cả id lẫn mã tủ. Bộ điều khiển của tủ:

- **tủ ảo**: `main.py` thật chạy trong tiến trình con (`tests/kiosk-thu/tu_ao.py`) với phần cứng giả và MAC cố định: MAC ảo `02:4C:4B` + 3 byte id tủ, riêng tủ demo 800001–800013 dùng đúng MAC demo đã gán sẵn;
- **gán một lần**: tủ dùng MAC ảo chỉ "Hoạt động" (app cho đặt đơn) khi admin đã gán MAC đó vào tủ ở web admin › Thiết bị (bỏ chọn thử mở từng ô). Chưa gán thì bảng thử báo kèm đúng MAC;
- **tủ đang bận** — tủ có bộ điều khiển khác đang trả lời (bảng thử cục bộ của ai đó, hay bộ điều khiển cũ vừa tắt — máy chủ còn ghi "Hoạt động" tới 150 giây) ⇒ không chạy bộ điều khiển thứ hai; trạm thử tự nhận lại tủ mỗi phút. Tủ demo "Hoạt động" chỉ nhờ backend tự giả lập (heartbeat `source: iot-demo-sync` khi tủ không có bộ điều khiển nào trả lời) không tính là bận: trạm thử nghe đủ 150 giây mà chỉ thấy heartbeat đó thì chạy tủ ảo (sau khi cài lại trạm thử: khoảng 3 phút). Trạm thử **không** tự cập nhật khi merge `iot` (chỉ Pi tủ thật tự cập nhật) — đổi `iot/ui` hay `tests/kiosk-thu` thì chạy lại script cài trạm thử.

Trạm thử thay container máy giả lập demo cũ `lockr-demo-sim`: các tủ demo giờ chạy bằng `main.py` thật như mọi tủ ảo khác. Cài / cập nhật / gỡ bằng `iot/tests/kiosk-thu/vm/cai-tren-vm.sh` (kiểm RAM — mỗi tủ ảo khoảng 50–60 MB —, build image, Nginx `/thu-kiosk/` → `127.0.0.1:3011`; lỗi thì tự gỡ và bật lại máy giả lập cũ); trạm thử không tự cập nhật theo `main`, sửa công cụ xong thì cài lại. Chi tiết ở README của công cụ.

Ô chọn tủ chia hai nhóm: **nhận đơn mới** (thử mọi tình huống) và **không nhận đơn mới** (chỉ thử mã sai).

Thêm hoặc sửa tình huống trong `kich_ban.py`, chi tiết ở `iot/tests/kiosk-thu/README.md`. Thư mục nằm trong `tests/` nên merge không làm Pi thật khởi động lại dịch vụ.

## Mobile

```powershell
cd D:\LockR\mobile
flutter pub get                         # lần đầu hoặc khi pubspec đổi
flutter emulators --launch Pixel_9
flutter run -d emulator-5554
```

Máy ảo mất ~30–60 giây để boot; `flutter run` báo không thấy thiết bị thì chờ rồi chạy lại. Trong lúc `flutter run` chạy: `r` hot reload · `R` hot restart · `q` thoát.

`API_BASE_URL` đọc từ `mobile/.env` (gitignore). Mặc định trỏ production; chạy backend local thì dùng `http://10.0.2.2:18080` cho máy ảo Android, và **đổi `.env` xong phải chạy lại**:

```powershell
dart run build_runner build --delete-conflicting-outputs
```

### Mobile trên web

`flutter run -d chrome` dựng được, **nhưng màn đăng nhập nổ**: `main.dart` bỏ qua `Firebase.initializeApp` khi `kIsWeb`, trong khi `login_screen` vẫn dựng `FirebaseAuth.instance` trong `initState`.

```
TypeError: Instance of 'FirebaseException': type 'FirebaseException'
is not a subtype of type 'JavaScriptObject'
```

Dùng máy ảo Android để test luồng khách.

> Từ [mobile #62](https://github.com/LockR-Tech/mobile/pull/62) (PR mở 13/10): bản web chỉ khởi tạo Firebase khi đã dán cấu hình Web App vào `lib/firebase_options.dart` (`DefaultFirebaseOptions.isWebConfigured`). Chưa dán thì nút SĐT / Google bị ẩn, **đăng nhập email vẫn dùng được**; nút "Thanh toán bằng app ngân hàng" không có trên web.

## Giả lập tủ IoT

Không có Raspberry Pi + Arduino thì đây là cách duy nhất chạy trọn vòng mở tủ.

```powershell
cd D:\LockR\iot
uv sync                                        # lần đầu
$env:SIM_CABINETS = "5"                        # bắt buộc: tủ giả lập trả lời
uv run python simulate_demo_cabinet.py
```

Nó nối `broker.hivemq.com:1883` — **đúng broker mà `iot-service` production dùng** (`application.yml` → `${MQTT_BROKER_URL:tcp://broker.hivemq.com:1883}`, compose không override) — rồi subscribe `cabinet/+/command/…` nhưng **chỉ trả lời các tủ trong `SIM_CABINETS`** (thiếu biến này thì không chạy), như tủ thật.

Tủ đã gán bộ điều khiển (Pi thật, tủ của trạm thử kiosk ảo) thì backend bỏ qua kết quả / trạng thái cửa / nhịp tim không mang đúng MAC đã gán ([mqtt-contract § 2.2](../01-overview/mqtt-contract.md#22-tủ--backend)) — giả lập không có MAC nên chỉ dùng được cho tủ **chưa gán**; tủ đã gán thì chạy `main.py` với `MAC_ADDRESS` đã gán (đoạn dưới) hoặc dùng trạm thử.

| Biến | Tác dụng |
|---|---|
| `SIM_CABINETS=1,2,3,4,5` | **bắt buộc** — tủ giả lập trả lời, báo ONLINE ngay khi kết nối (tên cũ `SIM_HEARTBEAT_CABINETS` vẫn nhận) |
| `SIM_FORCE_FAIL=true` | luôn trả FAILED — test đường lỗi |
| `SIM_DELAY_SECONDS=8` | cửa mở chậm; đặt > 20 để ép timeout phía backend |

```powershell
$env:SIM_CABINETS = "1,2,3,4,5"
uv run python simulate_demo_cabinet.py
```

Từ [iot#9](https://github.com/LockR-Tech/iot/pull/9) + [backend#33](https://github.com/LockR-Tech/backend/pull/33) (hợp đồng [ADR-0008](../adr/0008-hop-dong-mqtt-backend-tu.md)), `main.py` cũng trả lời được backend: `SIMULATION=true LOCKER_ID=<id tủ> uv run python main.py` đóng vai một tủ thật (mở ô nào cũng "thành công"). Khác `simulate_demo_cabinet.py` ở chỗ nó chỉ phục vụ **một** tủ, đi qua đúng code chạy trên Pi, và hiện trong admin → Tủ → **Bộ điều khiển tủ** để thử gán. Mỗi máy nên đặt `MAC_ADDRESS` riêng (ví dụ `02:00:00:00:00:01`) để khỏi đá Pi thật ra khỏi broker.

Cần API cục bộ `:8000` của Pi controller (kiosk gọi `/system/info`) thì chạy `main.py` ở chế độ giả lập, kèm Postgres riêng:

```powershell
cd D:\LockR\iot
docker compose -f docker-compose.postgres.yml up -d    # Postgres :5432, mật khẩu mặc định — chỉ dùng trên máy dev
$env:SIMULATION = "true"
uv run python main.py                                  # log "System is READY", API http://localhost:8000
```

## Chạy backend trên máy

Dùng khi sửa backend hoặc không muốn đụng dữ liệu production.

### Build và bật

```powershell
cd D:\LockR\backend
mvn -B clean package -DskipTests       # build jar TRƯỚC — Dockerfile chép target/*.jar
docker compose up -d --build           # Postgres, RabbitMQ, Eureka, gateway, 11 service
```

- `docker compose up` **từ chối chạy** khi thiếu `APP_SECURITY_JWT_SECRET` (`backend/docker-compose.yml:69,124,280`). Tạo `backend/.env` (đã gitignore) với secret sinh bằng `openssl rand -base64 48` — [cau-hinh-dich-vu-ngoai § 3](cau-hinh-dich-vu-ngoai.md#3-jwt-secret-sec-01--làm-trước-tiên).
- Jar cũ/hỏng ⇒ container restart liên tục với `ClassNotFoundException`, vì Dockerfile chỉ chép `${MODULE}/target/*.jar` (`backend/order-service/Dockerfile:5`). Build lại rồi `up --build`.
- Lần đầu mất vài phút; Flyway tự tạo schema khi từng service khởi động.

### Kiểm tra

```powershell
docker compose ps                       # mọi container "running", không restart liên tục
docker compose logs -f api-gateway      # log một service
```

| Địa chỉ | Là gì |
|---|---|
| `http://localhost:18080` | API gateway — cổng duy nhất để gọi API (`API_GATEWAY_PORT`, `docker-compose.yml:80`) |
| `http://localhost:8761` | Eureka — phải thấy 11 service đăng ký (auth, user, order, locker, payment, notification, iot, store, loyalty, assistant, gateway) |
| `http://localhost:15672` | RabbitMQ UI, tài khoản mặc định của RabbitMQ |
| `localhost:15432` · `localhost:15433` | Postgres chính (`ll-ms-postgres`) · Postgres pgvector của trợ lý |

Eureka, RabbitMQ và hai Postgres chỉ nghe `127.0.0.1` (`docker-compose.yml:12,33,53,407`). Service vừa lên cần 30–60 giây để đăng ký Eureka — gọi sớm hơn nhận `503`.

### Dữ liệu mẫu và tài khoản

```powershell
Get-Content scripts\seed-local-complete.sql -Raw | docker exec -i ll-ms-postgres psql -U postgres -v ON_ERROR_STOP=1
```

- Chạy sau khi backend đã lên ít nhất một lần (Flyway phải tạo xong schema — `scripts/seed-local-complete.sql:7-12`). Script **xoá sạch** dữ liệu nghiệp vụ rồi nạp lại; tài khoản mẫu ghi ở đầu file script.
- Admin mặc định do `AdminBootstrap` tạo lúc `auth-service` khởi động, lấy từ `BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD` (`docker-compose.yml:117-120`). Seed xoá bảng tài khoản ⇒ admin mặc định mất cho tới khi restart `auth-service`.
- API đăng nhập nhận field **`identifier`**, không phải `email` (`auth-service/…/dto/LoginRequest.java:5`).

### Biến môi trường

Đặt trong `backend/.env`. Chỉ ghi **tên** biến ở đây; cách lấy giá trị thật: [cau-hinh-dich-vu-ngoai](cau-hinh-dich-vu-ngoai.md).

| Biến | Mặc định | Khi nào đổi |
|---|---|---|
| `APP_SECURITY_JWT_SECRET` | **không có — bắt buộc** | luôn phải đặt |
| `API_GATEWAY_PORT` | `18080` | cổng bị chiếm |
| `APP_CORS_ALLOWED_ORIGINS` | `http://localhost:3000,http://localhost:3001` (`docker-compose.yml:72`) | web chạy ở cổng khác — kiosk dev ở 3002 phải thêm vào |
| `BOOTSTRAP_ADMIN_EMAIL` · `BOOTSTRAP_ADMIN_PASSWORD` | giá trị dev trong compose | đặt riêng trên mọi môi trường không phải máy dev |
| `SPRING_MAIL_*` | auth: `localhost:1025`; notification: trống ⇒ tắt kênh email | gửi email thật |
| `FIREBASE_CREDENTIALS_JSON` | trống | đăng nhập số điện thoại / Google, push |
| ~~`VNPAY_*` · `MOMO_*`~~ | — | **đã bỏ** cùng VNPay/MoMo (backend #65) |
| `SEPAY_API_KEY` · `SEPAY_BANK_BIN` · `SEPAY_BANK_ACCOUNT_NO` | **không có — bắt buộc** từ backend #65 (máy dev đặt giá trị thử bất kỳ; webhook chỉ nhận khi gửi đúng `Apikey`) | luôn phải đặt — [cau-hinh-dich-vu-ngoai § 10](cau-hinh-dich-vu-ngoai.md#10-sepay-chuyển-khoản-vietqr) |
| `SEPAY_ACCOUNT_NAME` · `SEPAY_MERCHANT_ID` · `SEPAY_SECRET_KEY` | `LaundryLocker` · trống · trống | đổi tên tài khoản hiện cho khách / dùng cổng SePay PG |
| `MQTT_BROKER_URL` | `tcp://broker.hivemq.com:1883` (`iot-service/…/application.yml:81`) | broker riêng (SEC-04) |

### Sửa code rồi chạy lại một service

```powershell
mvn -B clean package -DskipTests -pl order-service -am
docker compose up -d --build order-service
```

### Trỏ ứng dụng về backend trên máy

| Ứng dụng | Đặt | Ghi chú |
|---|---|---|
| Admin web | `frontend/fe/.env`: `VITE_API_BASE_URL=http://localhost:18080` | xoá dòng ⇒ về production; khởi động lại `npm run dev` |
| Mobile | `mobile/.env`: `API_BASE_URL=` `http://10.0.2.2:18080` (máy ảo Android) · `http://localhost:18080` (iOS simulator, web) | app đọc `API_BASE_URL`, **không** phải `API_URL` (`mobile/lib/core/config/env_config.dart:9-10`); đổi `.env` xong chạy `dart run build_runner build --delete-conflicting-outputs` rồi `flutter run` lại |
| Mobile web | `flutter run -d chrome --web-port 3001` | cổng 3001 nằm trong CORS mặc định |
| Kiosk | `iot/ui/.env`: `VITE_API_URL=http://localhost:18080` | thêm `http://localhost:3002` vào `APP_CORS_ALLOWED_ORIGINS`; để trống ⇒ proxy về production (`iot/ui/src/api.js:18`) |

- `mobile/lib/core/config/env_config.g.dart` được commit sẵn với URL production. **Đừng commit** bản đã sinh với localhost.
- Điện thoại thật qua Wi-Fi (`http://192.168.x.x:18080`) bị Android chặn HTTP — `network_security_config.xml:8-12` chỉ cho `10.0.2.2`, `localhost`, `127.0.0.1`. Dùng `adb reverse tcp:18080 tcp:18080` rồi `API_BASE_URL=http://localhost:18080`.

### Lỗi hay gặp khi chạy backend

| Hiện tượng | Nguyên nhân / cách xử lý |
|---|---|
| `docker compose up` báo `APP_SECURITY_JWT_SECRET … chua dat` | Thiếu secret trong `backend/.env` |
| Container restart liên tục, `ClassNotFoundException` | Jar cũ/hỏng — `mvn -B clean package -DskipTests` rồi `up -d --build` |
| API trả `503` ngay sau khi bật | Service chưa đăng ký Eureka — đợi 30–60 giây |
| Web báo CORS khi gọi backend trên máy | Web phải chạy ở 3000/3001, hoặc thêm origin vào `APP_CORS_ALLOWED_ORIGINS` rồi bật lại gateway |
| Mobile vẫn gọi production dù đã sửa `.env` | Quên `build_runner`, hoặc sửa `API_URL` thay vì `API_BASE_URL` |
| Đăng nhập lỗi dù đúng mật khẩu | Body phải dùng field `identifier` |
| Seed báo thiếu bảng | Backend chưa khởi động xong lần nào — Flyway chưa tạo schema |
| Admin mặc định không đăng nhập được sau khi seed | Seed xoá bảng tài khoản — `docker compose restart auth-service` |
| Cổng `15432` / `5432` bị chiếm | Tắt Postgres cài sẵn trên máy, hoặc đổi cổng trong file compose |

## Năm cái bẫy đã gặp

1. **Giả lập trả lời cho *mọi* tủ trên broker công khai dùng chung.** Hai người cùng chạy thì cả hai cùng trả lời một lệnh mở tủ. Nó cũng ghi thật vào production: heartbeat làm tủ hiện ONLINE ở `GET /api/manage/iot/device-status`, mỗi lần mở ghi `hwState` cho ô. Đây chính là **SEC-04** — ai publish vào `cabinet/{id}/command/open` cũng mở được tủ.

2. **`flutter run` tự thoát** với `Lost connection to device` khi app bị vuốt tắt hoặc Android kill tiến trình nền. App vẫn nằm trên máy ảo nhưng mất hot reload; chạy lại `flutter run` là xong.

3. **`adb` không có trong PATH.** Dùng đường dẫn đầy đủ:
   ```powershell
   & "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" devices
   & "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" emu kill     # tắt máy ảo
   ```

4. **Ctrl+C không phải lúc nào cũng nhả cổng** — `node` và `dartvm` sống sót sau khi shell cha bị tắt. Chạy lại mà báo cổng bận:
   ```powershell
   Get-NetTCPConnection -LocalPort 3000 -State Listen |
     ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
   ```

5. **Máy SA-KT32**: `cmdline-tools` bản 23 bỏ `--licenses`, giữ bản 19. Smart App Control từng chặn binary không ký — đã tắt vĩnh viễn 21/09/2026.

## Tắt sạch

```powershell
foreach ($p in 3000,3002,5173) {
  Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
}
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" emu kill
```

Giả lập IoT thì Ctrl+C trong cửa sổ đang chạy. Backend trên máy:

```powershell
cd D:\LockR\backend
docker compose down        # tắt, GIỮ dữ liệu
docker compose down -v     # tắt và XOÁ database (volume postgres_data, assistant_db_data)
```
