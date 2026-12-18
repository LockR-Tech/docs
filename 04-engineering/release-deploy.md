# Release & deploy production

## 1. Môi trường

| Thành phần | URL | Chạy trên | Nguồn deploy |
|---|---|---|---|
| API | `https://api.locker-drone.tech` | Azure VM `85.211.194.202` — `/opt/laundry-locker-microservices` | `LockR-Tech/backend` → `deploy-azure.yml` |
| Admin web | `https://admin.locker-drone.tech` | Cloudflare Worker `laundry-locker-frontend-1` | `LockR-Tech/frontend` → `deploy.yml` |
| Landing | `https://locker-drone.tech` | Cloudflare Worker `laundry-locker-landing` | `LockR-Tech/frontend` → `deploy.yml` |
| Mobile web | Worker `laundry-locker-mobile-web` | Cloudflare | `LockR-Tech/mobile` → `deploy-web.yml` |
| Trang chính sách | `https://lockr-tech.github.io/legal/privacy-policy.html` · `terms-of-service.html` (+ bản `-en`) · `data-deletion.html` | GitHub Pages | `LockR-Tech/legal` (`main`, `/`) |
| App Android/iOS | Store (build tay) | — | `LockR-Tech/mobile` |
| Tủ vật lý | Raspberry Pi tại từng tủ | — | `LockR-Tech/iot` (cập nhật tay) |

**Chỉ có production. Không có staging.** Nguồn deploy duy nhất là org `LockR-Tech`; workflow deploy ở các repo cá nhân cũ đã bị tắt ([ADR-0003](../adr/0003-snapshot-sach-khi-chuyen-org.md)).

## 2. Cái gì deploy khi nào

| Merge vào `main` của | Điều kiện đường dẫn | Kết quả | Thời gian |
|---|---|---|---|
| backend | mọi file trừ `**.md`, `docs/**`, `.gitignore`, `LICENSE` | `mvn verify` → đóng gói → scp → **thay toàn bộ stack** trên VM (jar build tái lập được — F3-G33 — nên `docker compose up -d --build` chỉ khởi động lại service có mã đổi; service khác giữ nguyên container) → chờ health + 10 service đăng ký Eureka → smoke test | ~20 phút; service được khởi động lại gián đoạn 1–3 phút |
| frontend | `fe/**`, `landingPage/**`, `.github/workflows/deploy.yml` | build + `wrangler deploy` 2 Worker | ~2 phút, không gián đoạn |
| mobile | mọi file trừ `**.md`, `docs/**`, `DEPLOY-LOG.md` | `flutter test` (fail = không deploy) → build web → `wrangler deploy` | ~5 phút |
| iot, legal, docs | — | Không deploy tự động (legal: Pages tự build lại) | — |

Chạy tay: tab **Actions → chọn workflow → Run workflow** (`workflow_dispatch`).

## 3. Trước khi merge một thay đổi có deploy

- [ ] CI xanh trên PR; đã chạy/test phần đổi ở local.
- [ ] Không có secret mới nằm trong code. Secret mới ⇒ đã thêm vào **GitHub secrets** hoặc **`.env` trên VM** _trước_ khi merge, và ghi **tên** vào [architecture § 7](../01-overview/architecture.md#7-cicd).
- [ ] Biến môi trường mới có giá trị mặc định an toàn; thiếu biến thì service fail rõ ràng, không chạy với giá trị dev.
- [ ] Migration DB tuân thủ § 4.
- [ ] Đổi hợp đồng API/MQTT dùng chung ⇒ client cũ (app đã phát hành, kiosk, Pi) vẫn chạy được, hoặc có kế hoạch cập nhật đồng thời.
- [ ] Người merge ở lại theo dõi tới khi workflow xanh và smoke test § 6 đạt.

## 4. Migration cơ sở dữ liệu

Flyway, **chỉ tiến, không lùi**. Rollback code **không** rollback schema ⇒ mọi migration phải để **bản code trước đó vẫn chạy được**.

1. **Không sửa** file migration đã merge. Sai ⇒ viết migration mới.
2. Đặt tên `V<n>__<mo_ta>.sql`, `n` tăng dần trong từng service.
3. Đổi schema phá vỡ ⇒ **expand → migrate → contract** qua ít nhất 2 lần deploy:
   - Deploy 1: thêm cột/bảng mới (nullable hoặc có default), code ghi cả cũ lẫn mới.
   - Deploy 2: backfill, code chỉ đọc cái mới.
   - Deploy 3: xoá cột/bảng cũ.
4. Không `DROP`/`RENAME` cột mà code đang chạy còn dùng.
5. Thêm `NOT NULL` ⇒ backfill trước trong migration riêng.
6. Index lớn trên bảng đông ⇒ `CREATE INDEX CONCURRENTLY` (migration riêng, không transaction).
7. Đổi image Postgres (ví dụ sang pgvector cho L4) ⇒ thử trên bản sao volume production trước, ghi ADR.

## 5. Rollback

**Nguyên tắc: khôi phục dịch vụ trước, tìm nguyên nhân sau.**

### Backend

| Tình huống | Cách làm |
|---|---|
| Deploy **thất bại** (health/Eureka không đạt trong 12 phút) | `deploy-from-artifact.sh` **tự rollback** về `/opt/laundry-locker-microservices.previous`. Kiểm tra log workflow. |
| Deploy **thành công nhưng lỗi nghiệp vụ** — cách chuẩn | `git revert <sha>` trên nhánh `hotfix/…` → PR → merge ⇒ pipeline deploy lại bản cũ (~20 phút). |
| Khẩn cấp, không chờ được pipeline | SSH vào VM: `cd /opt && sudo mv laundry-locker-microservices laundry-locker-microservices.bad && sudo mv laundry-locker-microservices.previous laundry-locker-microservices && cd laundry-locker-microservices && docker compose up -d --build --remove-orphans`. Sau đó **vẫn phải** revert trên `main`, nếu không lần merge sau sẽ deploy lại lỗi. |

⚠ `.previous` chỉ giữ **một** bản trước và bị ghi đè ở lần deploy kế. ⚠ Bản cũ phải tương thích schema hiện tại (§ 4) — nếu không Flyway sẽ từ chối khởi động.

**Deploy đỏ ngay ở bước "Deploy on Azure VM" do quyền trên VM** (xảy ra từ 05/10 tới 08/10/2026 sau khi chuyển VM — 11 lần deploy liền không lên, production đứng ở code 04/10). Script chạy bằng user deploy (`azureuser`), **không sudo**, nên VM phải đúng các bước quyền của `backend/infra/azure/bootstrap-vm.sh` (dòng 69-78). Khi dựng/chuyển VM bằng tay, chạy lại các lệnh này rồi bấm chạy lại workflow:

| Lỗi trong log | Sửa trên VM |
|---|---|
| `mkdir: cannot create directory '/opt/laundry-locker-microservices.new': Permission denied` | `sudo chgrp azureuser /opt && sudo chmod 2775 /opt` và `sudo chown -R azureuser:azureuser /opt/laundry-locker-microservices` |
| `open /home/azureuser/.docker/buildx/.lock: permission denied` | `sudo chown -R azureuser:azureuser /home/azureuser/.docker` (thường do từng chạy `docker` bằng sudo) |
| `permission denied` khi gọi `docker` | `sudo usermod -aG docker azureuser` (phiên SSH mới mới nhận nhóm) |

Kiểm tra nhanh trước khi deploy: `mkdir /opt/laundry-locker-microservices.permtest && rmdir $_ && docker buildx ls` (chạy bằng `azureuser`, không sudo). Theo dõi `infra/azure/DEPLOY-LOG.md` trong repo backend: nhiều dòng `failure` liên tiếp nghĩa là code đã merge **chưa** lên production.

### Cloudflare (admin web, landing, mobile web)

```bash
npx wrangler deployments list --name laundry-locker-frontend-1
npx wrangler rollback --name laundry-locker-frontend-1          # về bản ngay trước
```
Rồi `git revert` trên `main` như backend.

### App mobile đã phát hành

Không rollback được trên máy người dùng ⇒ tắt tính năng bằng feature flag / cấu hình từ server, phát hành bản vá, backend giữ tương thích với bản app cũ.

## 6. Kiểm tra sau deploy

Workflow backend tự chạy các kiểm tra này; khi deploy/rollback tay thì chạy lại:

```bash
curl -fsS https://api.locker-drone.tech/actuator/health           # 200
curl -fsS -o /dev/null -w '%{http_code}\n' https://api.locker-drone.tech/api/lockers        # 200
curl -s  -o /dev/null -w '%{http_code}\n' https://api.locker-drone.tech/api/admin/users     # 401
curl -fsS -o /dev/null -w '%{http_code}\n' https://admin.locker-drone.tech                  # 200
curl -fsS -o /dev/null -w '%{http_code}\n' https://locker-drone.tech                        # 200
# Mỗi service nghiệp vụ một lần (đường công khai qua gateway): 503 = service không còn instance trong Eureka
for s in auth user order locker payment notification iot store loyalty assistant; do
  printf '%-22s ' "$s-service"; curl -s -o /dev/null -w '%{http_code}\n' "https://api.locker-drone.tech/v3/api-docs/$s-service"
done
```

Có service trả 503 (lần 22/10: order-service) — **không cần SSH**: tab Actions của repo backend → **VM ops** → Run workflow trên `main`:

1. `status` — trạng thái mọi container (`OOMKilled`, `ExitCode`, số lần restart) và RAM của VM.
2. `diagnose` + tên service — 60 dòng lỗi gần nhất (đã che email, chuỗi ≥ 6 chữ số, token). Đọc nguyên nhân trước khi restart.
3. `restart` + tên service — khởi động lại và chờ đăng ký lại Eureka.

Workflow này phải có trên `main` mới chạy được. Khi chưa có: **Deploy to Azure VM** → Run workflow trên `main` — build lại jar nên mọi container được tạo lại (mất kết nối vài phút); service không lên được thì deploy đỏ, tự rollback, và log Actions in lỗi của service đó. Người có SSH: `docker compose logs --tail=300 <service>` và `docker compose restart <service>` trong `/opt/laundry-locker-microservices`. Từ nhánh `fix/order-service-sap-va-kiem-deploy`, JVM hết heap thì tự thoát (`-XX:+ExitOnOutOfMemoryError`) để Docker dựng lại, và workflow kiểm đủ 10 service này.

Sau đó thử tay luồng bị ảnh hưởng (đăng nhập, tạo đơn, mở tủ bằng giả lập).

### Trước khi mở cho khách thật

Web admin › Cấu hình nghiệp vụ › thẻ **Giả lập & demo** phải ở trạng thái **"Đã tắt hết — vận hành chính thức"**: không còn nút giả lập thanh toán, tủ và điểm gửi demo không hiện với khách, đơn drone bay thật. Cần demo thì bấm "Bật chế độ demo", xong tắt lại ([business-settings § Cụm Giả lập & demo](../01-overview/business-settings.md)).

## 7. Secret

| Nơi lưu | Secret (chỉ ghi tên) |
|---|---|
| GitHub `backend` | `AZURE_VM_HOST`, `AZURE_VM_USER`, `AZURE_VM_PORT`, `AZURE_VM_SSH_KEY` |
| GitHub `frontend`, `mobile` | `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` |
| Máy chủ dự án, ngoài repo | Khoá ký Android release (`.jks`, alias `lockr`) + mật khẩu; `mobile/android/key.properties` (gitignore) trỏ tới nó — xem § 8 |
| VM `/opt/laundry-locker-microservices/.env` | Cấu hình runtime backend: SMTP, SePay (tài khoản nhận VietQR), bootstrap admin, Firebase, `CLOUDINARY_URL`… (được giữ lại qua mỗi lần deploy). VNPay/MoMo đã bỏ (backend #65) — xoá `VNPAY_*`, `MOMO_*` |

Luật: secret không bao giờ nằm trong repo, issue, PR, chat hay tài liệu. Lộ ⇒ **xoay ngay**, ghi vào STATUS § 2. Giá trị secret GitHub không đọc lại được — nhập mới thì lấy từ nguồn gốc (Cloudflare dashboard, `~/.ssh`, nhà cung cấp).

## 8. Phát hành có phiên bản

- **Backend**: tag `vX.Y.Z` trên `main` ⇒ `backend-release.yml` tạo GitHub Release kèm artifact, SBOM, attestation. Tag không tự deploy.
- **Mobile**: tăng `version: X.Y.Z+build` trong `pubspec.yaml` trước khi build lên store.
- **APK/AAB Android phải là bản release** (`flutter build apk --release` / `appbundle`). Bản debug chạy chậm hơn nhiều
  (không biên dịch AOT, nặng ~4 lần) — chỉ dùng khi đang dev, đừng gửi cho người thử.
- **Ký bản release:** `build.gradle.kts` đọc `mobile/android/key.properties` (`storeFile`, `storePassword`, `keyAlias`,
  `keyPassword`). Khoá release tạo 03/11/2026, SHA-1 `AE:64:8F:92:A9:F8:A8:48:A5:B7:01:C4:83:7F:5F:60:0A:5B:BB:EA`,
  SHA-256 `40:62:F1:80:3B:E7:53:5D:56:8C:0C:AC:45:07:97:EC:C4:DA:A8:24:2A:F4:A2:25:62:B3:B2:35:E7:3B:BB:94`.
  **Mất khoá = không cập nhật được app đã cài** (phải gỡ rồi cài lại): giữ bản sao `.jks` + mật khẩu ở nơi an toàn
  ngoài máy dev. Khoá mới phải khai SHA trên Firebase ([cau-hinh-dich-vu-ngoai](cau-hinh-dich-vu-ngoai.md) — mục
  "Việc còn lại khi thêm máy / khoá ký mới"), không thì đăng nhập Google và SĐT báo lỗi; email + mật khẩu vẫn chạy.
  APK ký khoá khác (vd. debug) không cài đè được — gỡ bản cũ trước.
- Semver: `MAJOR` phá vỡ API/hợp đồng · `MINOR` tính năng · `PATCH` sửa lỗi.
