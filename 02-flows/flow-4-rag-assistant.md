# L4 — Trợ lý RAG hỏi đáp tài liệu nội bộ

| Tiến độ | Rà soát | Sơ đồ |
|---|---|---|
| **100 %** (8 / 8) | 2026-10-10 · backend [#23](https://github.com/LockR-Tech/backend/pull/23), [#50](https://github.com/LockR-Tech/backend/pull/50) · frontend [#16](https://github.com/LockR-Tech/frontend/pull/16), [#35](https://github.com/LockR-Tech/frontend/pull/35) · mobile [#21](https://github.com/LockR-Tech/mobile/pull/21) — chạy thật trên production từ 2026-10-07 | [Kiến trúc](../diagrams/pdf/architecture.pdf) (khối `assistant`) |

Viết tắt: `AS` = `backend/assistant-service/src/main/java/com/huynqb/laundrylocker/assistant`. Quyết định công nghệ: [ADR-0006](../adr/0006-tro-ly-rag-claude-voyage-pgvector-rieng.md).

## 1. Mục tiêu nghiệp vụ

Nạp tài liệu nội bộ (hướng dẫn sử dụng, quy trình vận hành, chính sách) để người dùng đặt câu hỏi bằng tiếng Việt và nhận câu trả lời **dựa trên tài liệu, có trích nguồn**. Câu hỏi ngoài phạm vi phải được từ chối. Tài liệu vận hành chỉ hiện cho vai trò nhân viên. ADMIN quản lý kho tài liệu.

## 2. Checklist

| # | Hạng mục | Bằng chứng | Verdict | Còn thiếu |
|---|---|---|---|---|
| F4.01 | Nạp tài liệu (PDF/DOCX/MD) | `POST /api/admin/knowledge/documents` (multipart, ≤ 20 MB, MD/TXT/HTML/PDF/DOCX) `AS/controller/KnowledgeAdminController.java:36`; đọc tài liệu `AS/knowledge/DocumentParser.java:72` (DOCX bằng zip + StAX, tắt DTD `:167`); nạp cả bộ `backend/scripts/sync_knowledge.py` | **DONE** | — |
| F4.02 | Chia đoạn + embedding + vector store | Đoạn ~2000 ký tự, chồng lấn 200 `AS/knowledge/TextChunker.java:13-14`; job nền PENDING → INDEXING → READY/FAILED `AS/knowledge/KnowledgeIndexer.java:51`; Voyage `voyage-4` 1024 chiều `AS/provider/VoyageEmbeddingProvider.java:64,94`; `vector(1024)` + HNSW cosine `assistant-service/src/main/resources/db/migration/V1__assistant_schema.sql:37,42`; container `pgvector/pgvector:pg16` `backend/docker-compose.yml:390-391` | **DONE** | — |
| F4.03 | Truy xuất + LLM trả lời có trích nguồn | Top-k theo cosine, **lọc vai trò trước rồi so khoảng cách chính xác** (F4-G11 — để HNSW chạy trước thì nó chỉ trả ~40 đoạn gần nhất rồi mới lọc, kho nhiều tài liệu nội bộ là khách mất kết quả) `AS/knowledge/ChunkRepository.java:41`; Claude, mỗi đoạn một document block bật Citations `AS/provider/ClaudeAnswerGenerator.java:99,122`; stop_reason refusal ⇒ từ chối lịch sự `:80` | **DONE** | — |
| F4.04 | API hỏi đáp qua gateway | `POST /api/assistant/ask` `AS/controller/AssistantController.java:27`; route `backend/api-gateway/src/main/resources/application.yml:79` (`/api/assistant/**` cần JWT, `/api/admin/knowledge/**` chỉ ADMIN) | **DONE** | — |
| F4.05 | Giao diện hỏi đáp (mobile/web) | App: route `/assistant`, `/assistant/history` `mobile/lib/core/routing/app_router.dart:104-105`; màn hỏi đáp `mobile/lib/features/assistant/presentation/pages/assistant_chat_page.dart:18`, nguồn trích dẫn `…/widgets/assistant_sources.dart:9`; lối vào "Trợ giúp" `mobile/lib/features/profile/presentation/pages/profile_page.dart:447`, nút trên trang KTV tủ/KTV drone; request hỏi chờ riêng 120 s | **DONE** | ~~Web admin chỉ xem lại hội thoại, không có ô hỏi~~ — F4-G12 thêm tab **Hỏi trợ lý** ([frontend #145](https://github.com/LockR-Tech/frontend/pull/145)) |
| F4.06 | ADMIN quản lý kho tài liệu | API `AS/controller/KnowledgeAdminController.java`; web `/admin/knowledge` `frontend/fe/src/routes/routes-config.tsx:371`, trang `frontend/fe/src/pages/Admin/knowledge/index.tsx:33` (tài liệu, hội thoại, đánh giá), API slice `frontend/fe/src/stores/apis/admin/knowledge.ts`; xem nội dung tài liệu — file gốc `GET …/documents/{id}/file` và các đoạn đã đánh chỉ mục `GET …/documents/{id}/chunks` (backend #50), giao diện `frontend/fe/src/pages/Admin/knowledge/DocumentDetailSheet.tsx` (frontend #35); cấu hình trợ lý là tab `assistant` ở `/admin/settings` | **DONE** | — |
| F4.07 | Phân quyền tài liệu theo vai trò + lịch sử hội thoại | Lọc `allowed_roles && vai trò người hỏi` `AS/knowledge/ChunkRepository.java:51` (ADMIN đọc tất cả); hội thoại + tin nhắn + citations `AS/chat/AssistantService.java:70` | **DONE** | — |
| F4.08 | Guardrail + bộ đánh giá | Dưới ngưỡng ⇒ "tài liệu chưa đề cập", không gọi LLM `AS/chat/AssistantService.java:38,114`; giới hạn câu/giờ `:85`; ngưỡng/top-k/giới hạn chỉnh trên admin `AS/settings/AssistantSettingsCatalog.java:29`; 27 câu đánh giá `backend/scripts/knowledge/eval-cases.json`, `POST /api/admin/knowledge/eval` `AS/eval/EvalService.java:107`. **Đã chạy trên production 2026-10-07** (10 tài liệu, 89 đoạn): ngưỡng 35 % đạt 27/27 — trúng tài liệu 22/22 (điểm thấp nhất 0,407), từ chối đúng 5/5 (điểm cao nhất 0,345); giữ 35 % | **DONE** | — |
| F4.09 | Trả lời theo **đơn hàng thật** của người hỏi | Nhận câu hỏi về đơn (không phân biệt dấu, mã `ORD-…`, câu nối tiếp) `AS/query/OrderIntent.java`; tải đơn đã tạo + đơn người khác gửi cho người hỏi qua order-service với `X-User-Id` từ gateway, tên tủ/ô qua locker-service `AS/orders/OrderContextService.java`; tài liệu "Đơn hàng của bạn" không chứa PIN/QR/mã lấy hàng, email, ghi chú, SĐT chỉ 3 số cuối `AS/orders/OrderDocumentFormatter.java`; có tài liệu đơn thì không chặn ở ngưỡng truy xuất `AS/chat/AssistantService.java`; bật/tắt `app.assistant.order-context-enabled` ([backend #68](https://github.com/LockR-Tech/backend/pull/68)) | **DONE** | Dữ liệu đơn gửi tới Anthropic khi trả lời — ghi vào chính sách quyền riêng tư (F4-G10) |
| F4.10 | Hiểu tiếng Việt **không dấu** | Nhận câu không dấu `AS/query/VietnameseText.java`; thêm dấu bằng một lần gọi Claude, chỉ nhận khi chỉ khác dấu và giữ nguyên số/mã `AS/provider/ClaudeDiacriticsRestorer.java`, dùng cho truy xuất + nhận ý định + trả lời, bộ đánh giá dùng cùng bước `AS/query/QuestionPreparer.java`; 4 câu không dấu trong `eval-cases.json`; bật/tắt `app.assistant.restore-diacritics` (backend #68) | **DONE** | — |

**Điểm:** DONE 8 × 1 = 8 / 8 = **100 %**.

## 3. Luồng chạy

```
Nạp:   Admin web → POST /api/admin/knowledge/documents (file + vai trò được đọc)
         → kb_documents(PENDING) → job nền (mỗi 5 s) nhận tài liệu → đọc MD/TXT/HTML/PDF/DOCX
         → chia đoạn theo mục (~2000 ký tự, chồng lấn 200) → Voyage embed (input_type=document)
         → kb_chunks(vector 1024) → READY   (thiếu EMBEDDING_API_KEY ⇒ chờ ở PENDING)
Hỏi:   App/Web → POST /api/assistant/ask (JWT → X-User-Id, X-User-Roles)
         → quá số câu/giờ ⇒ 429
         → embed câu hỏi (kèm câu hỏi trước nếu đang trong hội thoại) → top-k theo cosine, lọc vai trò
         → không đoạn nào ≥ ngưỡng ⇒ "Tài liệu hiện có chưa đề cập…" (refused, KHÔNG gọi LLM)
         → có ⇒ Claude (document block + Citations, lịch sử N lượt) → lưu hội thoại → trả lời + nguồn
F4-G12 (2026-12-05): body kèm `role` = vai trò đang dùng (chỉ nhận nếu JWT có vai trò đó;
         không gửi ⇒ lọc tài liệu như cũ). Lọc tài liệu = ALL + vai trò đó (ADMIN đọc tất cả).
         Claude được thêm công cụ CHỈ-ĐỌC của đúng vai trò đó (khách 28, KTV tủ 25, KTV drone 24, admin 67 — F4-G13):
         mỗi công cụ gọi đúng API GET mà app/web của vai trò đó đang dùng, thẳng tới service qua Eureka
         với X-User-Id = người hỏi, X-User-Roles = chỉ vai trò đang dùng → service tự lọc như với app
         → bỏ PIN/mã/QR/token/link/toạ độ/số tài khoản, SĐT còn 3 số cuối, email che, giờ đổi sang giờ VN;
           mã số sau "PIN/OTP/mã …" và SĐT nằm trong câu chữ (thông báo, ghi chú) cũng bị che
         → tối đa 3 lượt gọi công cụ (`app.assistant.live-data-max-rounds`), có dữ liệu thì luôn gọi Claude
         → nguồn thêm "Dữ liệu hệ thống lúc HH:mm dd/MM/yyyy"; tắt bằng `app.assistant.live-data-enabled`
```

Bảng (Flyway V1, DB `assistant_db` ở container riêng): `kb_documents(allowed_roles text[], checksum unique, content bytea, status…)` · `kb_chunks(embedding vector(1024), HNSW cosine)` · `assistant_conversations` · `assistant_messages(citations jsonb, refused, top_score, model, tokens)` · `eval_cases` · `system_settings` (scope `assistant`).

Thiếu `ANTHROPIC_API_KEY`/`EMBEDDING_API_KEY` ⇒ service vẫn khởi động, `GET /api/assistant/status` trả `configured=false` (kèm `embeddingConfigured`, `chatConfigured`), hỏi đáp trả 503. Nạp khoá: [runbook § 11b](../04-engineering/cau-hinh-dich-vu-ngoai.md).

Tìm kiếm dùng mọi đoạn đang có, không lọc theo trạng thái tài liệu: đánh chỉ mục lại thay đoạn trong một transaction nên tài liệu đang chờ/đang đánh chỉ mục lại (hoặc lỗi khi đánh lại) vẫn trả lời bằng đoạn cũ.

## 4. Bộ tài liệu chuẩn (`backend/scripts/knowledge/manifest.json`)

Danh sách, vai trò được đọc và nguồn của từng tài liệu nằm ở `manifest.json` (47 tài liệu từ F4-G11; 51 tài liệu + 165 câu đánh giá từ 2026-12-05 ([backend #174](https://github.com/LockR-Tech/backend/pull/174)), chờ nạp lên production); nạp bằng `backend/scripts/sync_knowledge.py` (thay `seed-knowledge.sh`): `check` kiểm bộ tài liệu, `build --out` xuất ra file, `sync` liệt kê khác biệt với máy chủ, `sync --apply` nạp thật (bản mới READY rồi mới gỡ bản cũ, tài liệu không đổi giữ nguyên, tài liệu ngoài danh sách không đụng), `--eval` thay bộ câu đánh giá và chấm luôn. Đăng nhập admin + 2FA ngay lúc chạy, không lưu. Nội dung repo anh em đọc từ `origin/main`.

| Nhóm | Vai trò được đọc | Nguồn |
|---|---|---|
| Hướng dẫn khách theo chủ đề: tổng quan, tài khoản, thuê & gửi, nhận hàng & mở ô, kiosk, drone, VietQR, hoàn tiền, điểm & ưu đãi, trạng thái & thông báo, báo sự cố, lỗi thường gặp, hỏi đáp | Tất cả | `backend/scripts/knowledge/*.md` |
| Bảng giá và thời hạn đang áp dụng | Tất cả | **Sinh tự động** từ quy tắc công khai đang chạy (`GET /api/settings/{scope}/public`); công thức chép từ `OrderRules` |
| Từng màn hình: app khách, kiosk, app KTV tủ, app KTV drone, 7 phần web admin | Theo vai trò | **Sinh tự động** từ bộ hướng dẫn trên màn hình (F3-G13) — nhóm mới chưa xếp tài liệu thì `check` báo lỗi |
| Danh mục quy tắc nghiệp vụ | ADMIN | **Sinh tự động** từ `GET /api/admin/settings/{scope}` lúc nạp |
| Chính sách quyền riêng tư · Xóa dữ liệu · Điều khoản | Tất cả | `legal/*.html`, `mobile/assets/markdown/terms_of_service.md` |
| Quy trình KTV tủ · KTV drone · bảo trì, sự cố · xử lý tại hiện trường | KTV tương ứng · ADMIN | `backend/scripts/knowledge/*.md` |
| Vận hành hằng ngày, hoàn tiền & đối soát, tủ & lắp đặt, drone & sự cố, báo cáo & khuyến mãi, cấu hình & kho tri thức | ADMIN | `backend/scripts/knowledge/*-admin.md` |
| Tổng quan, kiến trúc, tóm tắt luồng, luồng L1–L4, phát hành | ADMIN | `docs/` |

Tài liệu luồng L1–L4 và tóm tắt nghiệp vụ trước đây mở cho KTV, nay chỉ ADMIN: đó là tài liệu kỹ thuật (bằng chứng, gap), KTV đã có quy trình riêng.

**Viết tài liệu:** mỗi mục `##` là một đoạn truy xuất — tiêu đề viết như câu người ta hỏi, tự đủ nghĩa, ≤ 2.000 ký tự. Số admin chỉnh được thì trỏ sang "Bảng giá và thời hạn đang áp dụng", không chép. **Khi nào nạp lại:** đổi giá / quy tắc, đổi màn hình (hướng dẫn F3-G13 đổi), đổi điều khoản, đổi quy trình.

**Hạn mức Voyage:** tài khoản chưa gắn phương thức thanh toán chỉ được 3 request + 10K token/phút; bộ nhúng chia lô và chờ khi 429 (backend #68). Nạp cả bộ (~800 nghìn ký tự) mất khoảng 40–70 phút và dùng chung hạn mức với câu hỏi của người dùng ⇒ nạp lúc ít người. Gắn phương thức thanh toán ở dashboard Voyage để bỏ giới hạn.

**Không nạp** FAQ của landing page (`frontend/landingPage/…/FAQSection.tsx`, `lockr/LockrFAQSection.tsx`): có gói giá (miễn phí 3 lượt/tháng, 499.000đ/tháng), cam kết bảo hiểm/đền bù và mô tả bảo mật không khớp sản phẩm thật — trợ lý sẽ nói sai với khách. Sửa nội dung FAQ trước nếu muốn nạp.

## 5. Gap để đạt 100 %

| ID | Việc | Ở đâu | Mục checklist |
|---|---|---|---|
| ~~F4-G01 → F4-G08~~ | Hạ tầng pgvector, `assistant-service`, nạp tài liệu, hỏi đáp, gateway, seed, trang Kho tri thức, màn hình trợ lý — **đã làm** (backend #23, frontend #16, mobile #21) | — | F4.01 → F4.07 |
| ~~F4-G09~~ | **Đã làm 2026-10-07:** nạp khoá Anthropic + Voyage trên VM, seed 10 tài liệu + 27 câu, chạy bộ đánh giá: 27/27 ở ngưỡng 35 % (giữ nguyên — xem F4.08). Lưu ý vận hành: khoá Voyage chưa gắn thẻ ⇒ 3 request/phút, 10K token/phút (nạp nhiều tài liệu liền nhau sẽ lỗi 429 — đánh chỉ mục lại từng tài liệu, cách nhau ~1 phút); `seed-knowledge.sh` chạy trong Git Bash trên Windows làm hỏng dấu tiêu đề (curl nhận tham số qua code page ANSI) | — | F4.08 |
| **F4-G11** | Kho tri thức đủ nội dung: 47 tài liệu theo vai trò, phần màn hình / bảng giá / danh mục quy tắc sinh tự động, 128 câu đánh giá, công cụ nạp `sync_knowledge.py`. **Còn lại:** chạy nạp trên production, chấm lại và chỉnh ngưỡng / số đoạn theo kết quả. **Bổ sung 2026-12-05 (đã merge, [backend #174](https://github.com/LockR-Tech/backend/pull/174); chờ nạp):** 4 tài liệu hỏi nhanh theo vai trò (khách, KTV tủ, KTV drone, admin) viết theo cách người dùng hỏi thật, cập nhật theo F3-G17 / F3-G19 / F3-G20 / F1-G18 — 51 tài liệu, 165 câu đánh giá | `backend/scripts/knowledge`, `backend/scripts/sync_knowledge.py` | F4.01, F4.03, F4.08 |
| **F4-G12** | **Trợ lý trả lời theo vai trò đang dùng và đọc dữ liệu hệ thống** (**đã lên production 2026-12-05** — [backend #174](https://github.com/LockR-Tech/backend/pull/174), [mobile #165](https://github.com/LockR-Tech/mobile/pull/165), [frontend #145](https://github.com/LockR-Tech/frontend/pull/145)). App gửi vai trò đang chọn; công cụ chỉ-đọc theo vai trò (đơn, thanh toán, chi tiêu, hoàn tiền, mã giảm giá, điểm, thông báo, đánh giá, khiếu nại, phiếu sự cố, tủ, ô trống của khách; phiếu, tủ, lịch kiểm tra, ca trực, hiệu suất của KTV tủ; đơn drone, chuyến bay, thời tiết, đội drone của KTV drone; bảng điều khiển, tìm đơn, doanh thu, người dùng, tủ, drone, thanh toán, hoàn tiền, nhật ký… của admin). Mỗi công cụ ứng với một tiền tố gateway của đúng vai trò — test `LiveDataServiceTest.everyToolStaysInsideItsRolesApiPrefixes` chặn vượt quyền; khách không có công cụ tra theo id. Đối chiếu 2026-12-05: cả 132 công cụ khớp đúng API GET đang có ở đúng service (đường dẫn, tham số, header bắt buộc); các API của khách đều lọc theo `X-User-Id`, API theo id của khách chỉ dùng loại service tự chặn người không phải chủ. Phủ mọi API đọc mà màn hình của vai trò dùng, **trừ** có chủ ý: ảnh / camera, toạ độ đường bay, tài khoản ngân hàng, trang thanh toán SePay, hội thoại của người khác với trợ lý, màn hình thao tác (ứng viên ghép bộ điều khiển, phân bổ trạm, xem trước đổi điểm) và API trùng / bản cũ. Web admin có tab **Hỏi trợ lý** ở Kho tri thức (hướng dẫn `admin-knowledge-ask`). **Còn lại:** nạp lại kho tri thức (F4-G11); thử thật bằng tài khoản 4 vai trò; bổ sung chính sách quyền riêng tư (F4-G10) vì Anthropic nhận thêm dữ liệu hệ thống (đã che); đo thời gian trả lời thật (tối đa 4 lần gọi mô hình, app chờ 120 s); test container chỉ chạy trên CI | `assistant-service/…/data/*`, `…/provider/ClaudeAnswerGenerator.java`, `…/chat/ActiveRole.java`, `mobile/lib/features/assistant`, `frontend/fe/src/pages/Admin/knowledge/AskTab.tsx` | F4.03, F4.05, F4.07, F4.09 |
| **F4-G13** | **Trợ lý đọc đủ quy tắc và dữ liệu mới của từng vai trò; sửa câu trượt của kho tri thức.** Rà lại sau F4-G12 (so mọi API GET mà màn hình app / web đang dùng với danh sách công cụ): còn thiếu toàn bộ cấu hình nghiệp vụ (khách chỉ đọc được nhóm `order`, `payment`; KTV và admin không đọc được nhóm nào — VD "cửa ô mở bao lâu thì báo", "ngưỡng trợ lý") và các API mới từ F1-G23 / F3-G30. Thêm 10 công cụ chỉ-đọc (144): **khách** `public_rules` (quy tắc công khai theo nhóm `locker`, `iot`, `loyalty`, `store`, `auth`, `assistant`…), `my_drone_weather` (thời tiết tuyến bay đơn drone của mình, service tự chặn người không phải người gửi / nhận); **KTV tủ** `ktv_rules`, `ktv_returning_drones` (drone đang bay về trạm mình phụ trách), `ktv_cabinet` thêm `view=network` (Wi-Fi tủ: mạng đang dùng, sóng, mạng đã lưu + ưu tiên); **KTV drone** `drone_rules`; **admin** `admin_settings` (mọi quy tắc của một nhóm, cả loại không công khai), `admin_settings_audits` (ai đổi gì, lúc nào), `admin_cabinet` (Wi-Fi / bảng điều khiển / sơ đồ chân / nhật ký của tủ — như trang Điều khiển tủ), `admin_locker_installation`, `admin_drone_sessions`, `admin_drone_history` thêm `view=device`. Mỗi nhóm cấu hình nằm ở service riêng (`app.settings.scope`) nên công cụ cấu hình chọn service theo `scope` trong danh sách cố định (`DataTool.SETTINGS_BY_SCOPE`); test `LiveDataServiceTest` thêm tiền tố công khai `/api/settings/` cho KTV, `/api/locker-technician/cabinet/` cho admin. Vẫn loại có chủ ý như F4-G12 (ảnh / camera, đường bay, tài khoản ngân hàng, màn thao tác). **Kho tri thức:** sau lần nạp 2026-12-12 (51 tài liệu, 162/172) sửa 3 câu trượt do nội dung — thêm mục "Vì sao mở thử ô bị báo ô đang giữ hàng?" (`huong-dan-ktv-tu.md`), "Đơn ghi Chờ bỏ đồ nghĩa là gì?" (`trang-thai-don-va-thong-bao.md`), đổi tiêu đề mục trao trả đồ lưu kho theo câu hỏi (`quy-trinh-duyet-hoan-tien-va-doi-soat-admin.md`), câu "ngoài ca" không dấu chấm theo tài liệu hỏi nhanh KTV tủ. 7 câu còn lại là câu khách hỏi việc của KTV / admin có điểm 0,38–0,50 vượt ngưỡng 35 %; tài liệu khách không chứa thông tin đó nên trợ lý thật vẫn không trả lời — để ngưỡng nguyên, xem lại sau khi nạp. **Còn lại:** merge, nạp lại kho, chấm lại; thử bằng tài khoản 4 vai trò | `assistant-service/…/data/{DataTool,DataToolCatalog,LiveDataService}.java`, `LiveDataServiceTest`; `backend/scripts/knowledge/` | F4.03, F4.05 |
| **F4-G10** | Nội dung: sửa FAQ landing page cho khớp sản phẩm rồi nạp; cập nhật chính sách quyền riêng tư nêu việc câu hỏi — và dữ liệu đơn của người hỏi khi hỏi về đơn (F4.09) — được gửi tới Anthropic/Voyage — và sau F4-G12 là kết quả tra dữ liệu theo vai trò (đã bỏ mã, che SĐT/email) — (**phần chính sách đã viết** ở [mobile #121](https://github.com/LockR-Tech/mobile/pull/121) + [legal #2](https://github.com/LockR-Tech/legal/pull/2), PR mở; sau khi merge phải **nạp lại** 2 tài liệu Điều khoản + Chính sách vào kho tri thức; FAQ landing còn nguyên) | `frontend/landingPage/…`, `legal/privacy-policy.html` | — |
