# Gửi mã mở tủ cho người nhận — SMS & email

Hợp đồng kênh thông báo cho người **chưa có tài khoản Lock.R**. Liên quan: gap
[F2-G03](../02-flows/flow-2-locker-send.md), câu hỏi Q2 trong [STATUS](../STATUS.md).

## 1. Vấn đề

Trước đây mã mở tủ chỉ tới được người nhận **đã có tài khoản**: `OrderService.notifyParcelReadyForReceiver`
tra số điện thoại trong user-service, trùng một tài khoản thì đẩy thông báo trong app.
Không trùng ⇒ **không gửi gì**, người gửi phải tự copy mã chuyển tay. Vì phần lớn
người nhận không phải khách Lock.R, đây là điểm hỏng thường gặp nhất của luồng gửi hàng.

## 2. Kênh mới

`notification-service` nhận thêm một endpoint nội bộ:

```
POST /internal/notifications/guest
```

```json
{
  "phone": "0901234567",
  "email": "an@example.com",
  "subject": "Mã mở tủ Lock.R cho đơn ORD-20260915-K3F9QZ",
  "smsMessage": "Lock.R: Ban co kien hang ORD-… tai Tu Le Loi (1 Le Loi, Q1). Ma mo tu: 482913. Han lay: 09:00:00 16/09/2026.",
  "emailBody": "…"
}
```

- `phone` và `email` **đều tuỳ chọn** nhưng phải có ít nhất một.
- `emailBody` trống ⇒ dùng `smsMessage`.
- `email` sai định dạng ⇒ `400 VALIDATION_ERROR`.

Trả về:

```json
{ "smsSent": true, "emailSent": false, "smsChannelAvailable": true, "emailChannelAvailable": false }
```

`*Sent` = lần gửi này có đi hay không. `*ChannelAvailable` = kênh **có được cấu hình**
hay không — hai thứ khác nhau, để phân biệt "gửi hỏng" với "chưa bật bao giờ".

`/internal/**` bị gateway chặn ra ngoài. Nếu không, ai cũng nhắn tin được dưới tên Lock.R.

## 3. Nhà cung cấp

| Kênh | Bản chạy thật | Khi thiếu cấu hình |
|---|---|---|
| SMS | **Twilio** Messages API, gọi thẳng HTTP | Bản chỉ ghi log, `isReal() = false` |
| Email | **SMTP dùng chung với auth-service** (đang gửi OTP đăng nhập) | Bản chỉ ghi log |

Thiếu khoá thì service **vẫn khởi động** — máy lập trình và CI không cần khoá thật.

Số điện thoại được chuẩn hoá sang E.164 nên `0901234567`, `090 123-4567`, `84901234567`
và `+84901234567` đều ra `+84901234567`. Số đã có dấu `+` giữ nguyên để không phá số nước ngoài.

> ⚠️ **Tài khoản Twilio dùng thử** chỉ gửi được tới số đã xác minh trong console và
> chèn thêm một dòng quảng cáo vào tin. Nâng lên tài khoản trả phí là gửi được mọi
> số, **không phải sửa dòng code nào**.

## 4. Bảo mật

- **Log không bao giờ ghi nội dung tin nhắn** — tin chứa mã mở tủ, ai đọc được log là
  mở được tủ người khác. Đây đúng là rủi ro [SEC-07](../STATUS.md) đang có với OTP email.
- Số điện thoại và email ghi dạng che bớt: `090****567`, `a***@example.com`.
- Khoá nhà cung cấp là **secret**, chỉ nạp qua biến môi trường. Tài liệu chỉ ghi **tên** biến.

## 5. Biến môi trường

Đặt trên VM (`docker-compose.yml` đã khai báo sẵn với mặc định rỗng):

| Biến | Ý nghĩa |
|---|---|
| `APP_SMS_TWILIO_ACCOUNT_SID` | Account SID trong Twilio console |
| `APP_SMS_TWILIO_AUTH_TOKEN` | Auth Token |
| `APP_SMS_TWILIO_FROM_NUMBER` | Số gửi Twilio cấp, dạng E.164 |
| `SPRING_MAIL_HOST` | Bắt buộc — trống là kênh email tắt, `emailChannelAvailable=false` |
| `SPRING_MAIL_*` còn lại, `APP_MAIL_FROM` | Giống khối `auth-service` đã có |

Khác với SMS, khối `notification-service` trong compose để **trống** cả `SPRING_MAIL_HOST` và
`SPRING_MAIL_USERNAME`. Trước đây hai biến này mặc định `localhost` / `noreply@laundry.test`,
mà compose không chạy mail catcher nào, nên `emailChannelAvailable` luôn báo `true` kể cả khi
máy chủ chưa hề cấu hình SMTP — đúng thứ trường này sinh ra để phân biệt.

Thiếu **bất kỳ** giá trị nào trong ba biến Twilio ⇒ rơi về bản ghi log.

## 6. Quy tắc bật/tắt (admin cấu hình)

Bật/tắt kênh là quy tắc nghiệp vụ nên nằm trên `/admin/settings` theo
[ADR-0005](../adr/0005-quy-tac-nghiep-vu-cau-hinh-tren-admin.md), nhóm **Thông báo cho người nhận**:

| Key | Mặc định | Ý nghĩa |
|---|---|---|
| `app.order.receiver-notify-sms` | `true` | Nhắn mã tới số điện thoại người nhận |
| `app.order.receiver-notify-email` | `true` | Gửi mã tới email người nhận |

Bật mà máy chủ chưa nạp khoá thì vẫn không gửi được — admin bật là **cho phép**, không phải **bảo đảm**.

## 7. Luồng khi người gửi bỏ hàng

`PUT /api/orders/{id}/confirm` ⇒ đơn sang `STORING`, phát PIN nhận hàng, rồi thử **cả ba**
đường (không dừng ở đường đầu thành công — mã không tới nơi là hỏng cả lượt nhận hàng):

1. thông báo trong app, nếu số điện thoại trùng một tài khoản;
2. SMS tới số người gửi đã nhập;
3. email, nếu người gửi có nhập.

Sau đó báo lại cho **người gửi**: gửi được thì *"Pickup code sent to the receiver"*, không
kênh nào tới nơi thì *"We could not reach the receiver — please share the PIN with them yourself"*.
Người gửi chỉ chủ động chuyển mã nếu biết là cần.

Tin nhắn kèm **tên và địa chỉ tủ** (tra qua `/internal/lockers/batch`; tra hỏng thì rơi về
`tủ #id`) và hạn lấy hàng **đổi sang giờ Việt Nam** — container chạy UTC.

## 7a. Các lần gửi email cho người nhận đơn gửi hàng (từ 2026-10-31)

Đơn `SEND` bắt buộc có email người nhận (backend #122, `RECEIVER_EMAIL_REQUIRED`). Người nhận
nhận tối đa **4 thư tự động** + thư người gửi bấm gửi lại. Thư tự động đều tôn trọng
`app.order.receiver-notify-email` và gửi **sau commit** (đơn rollback không sinh thư).

| # | Khi nào | Tiêu đề | Có mã mở tủ? | Code |
|---|---|---|---|---|
| 1 | Đơn **thanh toán xong** (chưa bỏ hàng): `payment.completed`, hoặc đơn 0đ ngay lúc tạo | *Bạn sắp nhận kiện hàng {mã} qua tủ Lock.R* | **Không** — PIN lúc này là mã bỏ hàng của người gửi | `OrderPaymentEventListener` / `OrderService.createSend` → `notifyReceiverOrderPaid` |
| 2 | Người gửi bỏ hàng (`INITIALIZED → STORING`) | *Mã mở tủ Lock.R cho đơn {mã}* | Có + hạn lấy | `notifyParcelReadyForReceiver` (§ 7) |
| 3 | Người gửi **đổi PIN** khi hàng đang trong tủ (`STORING`/`RETURNED`, chưa ủy quyền) | *Mã mở tủ mới cho đơn {mã}* | Có (mã mới) | `OrderService.resetPin` |
| 4 | Đơn **đã thanh toán** mà huỷ trước khi bỏ hàng (khách huỷ, tự huỷ vì không bỏ hàng, báo lỗi ô, admin huỷ). Đơn chưa trả tiền huỷ im lặng — người nhận chưa từng được báo | *Đơn {mã} gửi cho bạn đã bị hủy* | Không | `OrderService.transition` → `receiverOrderCanceledEmailBody` |
| 5 | Phí quá hạn của đơn đang chờ lấy (`STORING`) vừa được trả đủ bởi người **không phải** người nhận — người gửi trả thay, hoặc ai đó trả tại kiosk (giao dịch ở kiosk đứng tên người gửi) (F2-G19) | *Phí quá hạn đã được thanh toán — đơn {mã}* (kèm thông báo app `ORDER_PARCEL_READY` tới tài khoản người nhận) | Không (dùng mã đã nhận) | `OrderService.notifyPickupFeePaid` |
| — | Người gửi bấm **"Gửi lại thông tin cho người nhận"** ở chi tiết đơn (sửa được email; nút ẩn khi đơn chưa trả tiền) | như #1 nếu chưa bỏ hàng, như #2 nếu đã vào tủ; chưa trả tiền ⇒ chỉ lưu email (`RECEIVER_EMAIL_SAVED`) | theo trạng thái | `POST /api/orders/{id}/receiver-email`, giới hạn 1 lần/60 s/đơn |

Không gửi email khi đơn hoàn tất (người nhận tự lấy) và khi quá hạn (nhắc quá hạn hiện chỉ trong app).
Người nhận có tài khoản trả phí quá hạn ngay ở *Chi tiết đơn nhận*: `POST /api/orders/incoming/{id}/assess-overtime`
chốt phí (cùng quyền với chi tiết đơn nhận), rồi trả qua `/api/payments/checkout`; `GET /api/orders/incoming/{id}`
trả thêm `overtimeFee`, `amountDue`, `accessBlockReason` (F2-G19).
Đơn đã chuyển về quầy (`EXPIRED`): danh sách và chi tiết đơn nhận trả `storageStage` (`AWAITING_RETRIEVAL` /
`IN_TRANSIT` / `DELIVERED` / `IN_STORAGE`), chi tiết thêm `storagePlace` (quầy). Người nhận trả phí lưu kho qua
`/api/payments/checkout` như trên; trả đủ ⇒ `OrderService.notifyStorageFeePaid` báo bên còn lại (`ORDER_STORAGE_PAID`;
người nhận chưa có tài khoản ⇒ thư tới email trên đơn) (F2-G20).
Người nhận / người lấy hộ có tài khoản tự gửi lại cho mình qua
`POST /api/orders/incoming/{id}/email` (`ReceiverOrderMailService`).

## 8. Trường mới trên đơn

`POST /api/orders/send` nhận `receiverEmail`. Từ 2026-10-31 ([backend #122](https://github.com/LockR-Tech/backend/pull/122)) trường này
**bắt buộc** và phải đúng dạng email: thiếu ⇒ 400 `RECEIVER_EMAIL_REQUIRED`, sai dạng ⇒ 400
`RECEIVER_EMAIL_INVALID`. Cột `orders.receiver_email` vẫn cho phép NULL (migration
`V12__receiver_email.sql`) vì đơn cũ không có email; "Đặt lại" một đơn gửi cũ như thế trả
`RECEIVER_EMAIL_REQUIRED` kèm lời nhắc tạo đơn gửi mới.

## 9. Gửi lại mã / thông tin đơn qua email

| Endpoint | Ai gọi | Việc |
|---|---|---|
| `POST /api/orders/{id}/receiver-email` `{email?}` | Người gửi (chủ đơn SEND, chưa uỷ quyền), đơn `INITIALIZED`/`STORING`/`RETURNED` | Có `email` ⇒ lưu làm email người nhận. Hàng đã trong ô ⇒ gửi lại mã mở tủ (`RECEIVER_EMAIL_SENT`); đã thanh toán, chưa bỏ hàng ⇒ gửi lại thư báo có đơn, không mã (`RECEIVER_EMAIL_SENT`); chưa thanh toán ⇒ chỉ lưu (`RECEIVER_EMAIL_SAVED`, `sentAt` null) — người nhận được báo khi đơn được thanh toán (§ 7a) |
| `POST /api/orders/incoming/{id}/email` (đường `/delegated-to-me/…` đã gỡ — F3-G15) | Người nhận / người lấy hộ có tài khoản | Gửi thông tin đơn tới **email tài khoản** người gọi; kèm mã mở tủ khi hàng đã trong ô. Trả email đã che (`mi***@…`) |

Mỗi đơn tối đa **1 lần/phút** cho mỗi đường. Mỗi lần gửi ghi một dòng lịch sử đơn.

## 10. Việc chưa làm

- Uỷ quyền lấy hộ (`delegate`) đã gỡ 27/11/2026 (F3-G15).
- Đổi nhà cung cấp SMS: thêm một bản cài `SmsSender` và một nhánh trong `SmsChannelConfig`,
  không phải sửa nghiệp vụ.
