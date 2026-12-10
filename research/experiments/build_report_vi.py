"""Vietnamese version of the report: same template, same numbers (results/summary.json), figures of ../figures/vi.

    python build_report_vi.py        needs python-docx; keep the structure in step with build_report.py
"""
import json
import sys

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph

from common import HERE, RESULTS
from docx_kit import Writer, delete, set_text
from report_refs import REFS, Cite

S = json.loads((RESULTS / "summary.json").read_text(encoding="utf-8"))
UNIT = json.loads((RESULTS / "unit_tests.json").read_text(encoding="utf-8"))
FIXC = json.loads((RESULTS / "product_fix.json").read_text(encoding="utf-8"))
FIXED_UNIT = UNIT["with candidate fix"]
AFTER_UNIT = UNIT["product after the fix of the PIN rule (backend cd68147)"]
PROD = json.loads((RESULTS / "prod_lockout.json").read_text(encoding="utf-8"))
FL = json.loads((RESULTS / "field_flight.json").read_text(encoding="utf-8"))
API = json.loads((RESULTS / "api_latency.json").read_text(encoding="utf-8"))
JAVA = json.loads((RESULTS / "java_manifest.json").read_text(encoding="utf-8"))
E1M = json.loads((RESULTS / "e1_manifest.json").read_text(encoding="utf-8"))
FIG = HERE.parent / "figures" / "vi"
TEMPLATE = HERE.parent / "SEP490_Research_Component_Report_v2.docx"
OUT = HERE.parent / "Research_Component_Report_LockR_VI.docx"
TITLE = "Tích hợp Drone, Smart Locker IoT và nền tảng Cloud: Những thách thức và giải pháp từ dự án DDSLMS"
TBM = "Chưa đo"

doc = Document(str(TEMPLATE))
body = list(doc.element.body)
cite = Cite()
OK, BAD, MID = "E3F3E6", "FBE0DC", "FFF4D6"
SC = {
    "T1 one valid command": "T1 một lệnh hợp lệ", "T2 same command ID sent 5 times": "T2 cùng mã lệnh gửi 5 lần", "T3 expired command": "T3 lệnh quá hạn",
    "T4 new command, lid already open": "T4 lệnh mới khi nắp đã mở", "T5 resent after restart, position kept": "T5 gửi lại sau khởi động lại, còn vị trí",
    "T6 resent after restart, position lost": "T6 gửi lại sau khởi động lại, mất vị trí", "T7 as T6 but command expired": "T7 như T6 nhưng lệnh đã quá hạn",
    "T8 customer door, same ID 5 times": "T8 cửa ô khách, cùng mã 5 lần",
    "S1 normal opening": "S1 mở bình thường", "S2 slow lid (5 times slower)": "S2 nắp chậm (chậm 5 lần)", "S3 lid stops midway": "S3 nắp dừng giữa chừng",
    "S4 result message lost, command resent": "S4 mất tin kết quả, gửi lại lệnh", "S5 backend update delayed 2 s": "S5 backend cập nhật trễ 2 s",
    "S6 release order delivered 5 times": "S6 lệnh thả đến 5 lần", "S7 forged release order while opening": "S7 lệnh thả giả khi nắp đang mở",
    "N1 normal": "N1 bình thường", "N2 unstable network": "N2 mạng chập chờn", "N3 broker outages": "N3 broker ngừng",
    "N2 connection cut": "N2 đứt kết nối", "N3 broker outage 10 s": "N3 broker ngừng 10 s", "N4 autopilot loss: detection": "N4 mất autopilot: phát hiện",
    "N4 autopilot loss: recovery": "N4 mất autopilot: phục hồi", "N5 bridge restart": "N5 khởi động lại cầu nối",
    "W1 one valid webhook": "W1 một webhook hợp lệ", "W2 same webhook 5 times in sequence": "W2 cùng webhook 5 lần lần lượt",
    "W3 same webhook 5 times at once (record exists)": "W3 cùng webhook 5 bản cùng lúc (đã có bản ghi)", "W4 same webhook 5 times at once (no record yet)": "W4 cùng webhook 5 bản cùng lúc (chưa có bản ghi)",
    "W5 webhook retried after a service restart": "W5 gửi lại sau khi dịch vụ khởi động lại", "W6 wrong API key": "W6 sai khoá API", "W7 no order reference in the content": "W7 nội dung không có mã đơn",
    "W8 two different transfers for one order": "W8 hai lần chuyển khác nhau cho một đơn", "W9 100 replays of one webhook (N4)": "W9 phát lại một webhook 100 lần (N4)",
    "A1 valid token": "A1 token hợp lệ", "A2 token reused": "A2 dùng lại token", "A3 same token, 20 simultaneous": "A3 cùng token, 20 lượt cùng lúc", "A4 expired token": "A4 token quá hạn",
    "A5 lifetime over 600 s": "A5 hạn dài hơn 600 s", "A6 token of another locker": "A6 token của tủ khác", "A7 signed with another key": "A7 ký bằng khoá khác", "A8 one bit changed": "A8 đổi một bit",
    "A9 box number rewritten": "A9 sửa số ô", "A10 random 91 bytes": "A10 91 byte ngẫu nhiên", "A11 wrong length": "A11 sai độ dài", "A12 reused after restart, in lifetime": "A12 dùng lại sau khởi động lại, còn hạn",
    "A13 reused after restart, expired": "A13 dùng lại sau khởi động lại, hết hạn",
    "P1 correct PIN": "P1 PIN đúng", "P2 five wrong PINs": "P2 năm PIN sai", "P3 correct PIN during the lockout": "P3 PIN đúng khi đang khoá", "P4 four wrong PINs then the correct one": "P4 bốn PIN sai rồi PIN đúng",
    "P5 correct PIN after the lock expired": "P5 PIN đúng sau khi hết khoá", "P6 twenty wrong PINs at the same instant": "P6 hai mươi PIN sai cùng lúc",
}


def vn(name):
    return SC.get(name, name)


def P(i):
    return Paragraph(body[i], doc)


# ---------------------------------------------------------------- trang bìa, lịch sử thay đổi
set_text(P(9), "BÁO CÁO ĐỒ ÁN TỐT NGHIỆP")
set_text(P(10), "Báo cáo thành phần nghiên cứu")
set_text(P(20), "– TP. Hồ Chí Minh, 12/2026 –")
toc_heading = next(body[21].iter(qn("w:p")))
for k, t in enumerate(toc_heading.iter(qn("w:t"))):
    t.text = "Mục lục" if k == 0 else ""
set_text(P(23), "I. Lịch sử thay đổi")
rec = Table(body[24], doc)
for c, t in zip(rec.rows[0].cells, ("Ngày", "A*\nM, D", "Phụ trách", "Nội dung thay đổi")):
    set_text(c.paragraphs[0], t)
    for extra in c.paragraphs[1:]:
        delete(extra._element)
first = ("30/11/2026", "A", "Nguyễn Quốc Bảo Huy",
         "Bản đầy đủ đầu tiên: mục 1–6 theo mẫu Research Component của SEP490 và hướng dẫn R3' của GVHD; kết quả phòng thí nghiệm của C1–C5 trên PostgreSQL 16, "
         "hồ sơ thực địa CAB-TU01, các bản sửa đo trước trên bản sao của code, rồi đưa vào sản phẩm ngày 30/11/2026 và đo lại. Bản dịch tiếng Việt của bản tiếng Anh cùng ngày.")
second = ("08/12/2026", "M", "Nguyễn Quốc Bảo Huy",
          "Thêm chuyến giao ngày 04/12/2026 (đơn #251) vào mục 5.2.2 và 5.2.3 từ log production; sửa các câu về chuyến bay thực địa và telemetry "
          "qua mạng di động ở 5.4, 6.3 và 6.5 cho khớp với bản ghi đó.")
third = ("08/12/2026", "M", "Lê Thị Yến Vi",
         "Gộp RQ2 và RQ3 thành một câu hỏi (hướng dẫn yêu cầu 1–2); các yêu cầu mới đo một phần được nêu ở Bảng 23 và mục 6.3 thay cho ô chưa đo; "
         "công việc nghiên cứu nối với WBS 9 của Report 2 và việc dùng AI với Report 2 mục 7; Bảng 24 dẫn tới test case của Report 5; "
         "backend ghi là 10 dịch vụ nghiệp vụ sau API gateway và service discovery.")
fourth = ("09/12/2026", "M", "Trần Kim Nhã",
          "Kiểm tra luồng dò mã PIN ở kiosk (E5d), webhook SePay (E4) và phần cứng thực tế (màn hình kiosk CAB-TU01, hai thanh nắp trượt và drone DRONE-S550-07); đối chiếu khớp với hệ thống đã triển khai.")
fifth = ("09/12/2026", "M", "Trương Nguyễn Thái Bình",
         "Cập nhật thay đổi khoá PIN ngày 09/12/2026 (backend #184: vẫn kiểm mã chậm lại khi đang khoá để mã đúng vẫn mở) ở mục 4.4, 5.2.5 và 6.6; "
         "kiểm tra lại tài liệu tham khảo trên Crossref, arXiv và URL gốc; gắn liên kết bấm mở tab cho mọi DOI, arXiv và URL ở mục Tài liệu tham khảo (kể cả RFC 6455 và RFC 8032); "
         "bổ sung đầy đủ mã commit các bản sửa ở Phụ lục B.")
sixth = ("10/12/2026", "M", "Trương Nguyễn Thái Bình",
         "Bỏ nguồn Zou et al. (2024) (lỗi HTTP 403 / paywall), còn 18 tài liệu đã kiểm chứng; cập nhật mục 3 và Bảng 7 (thêm dòng so sánh C2 hẹn giờ và C5 token Ed25519); "
         "làm rõ ở Bảng 5 và mục 6.3 rằng nắp trượt CAB-TU01 trượt được và drone S550 bay được; cập nhật chú thích Bảng 11, 20, 22 và giải thích cửa sổ token 150 s; "
         "bổ sung ảnh màn hình kiosk, thanh trượt nắp và drone DRONE-S550-07 vào Phụ lục C.")
import copy
while len(rec.rows) < 7:
    rec._tbl.append(copy.deepcopy(rec.rows[-1]._tr))
for i, row in ((1, first), (2, second), (3, third), (4, fourth), (5, fifth), (6, sixth)):
    for c, t in zip(rec.rows[i].cells, row):
        r = c.paragraphs[0].add_run(t)
        r.font.size = Pt(8.5)
for row in list(rec.rows)[7:]:
    delete(row._tr)
for row in rec.rows:
    for c, cm in zip(row.cells, (2.3, 1.3, 3.0, 8.9)):
        c.width = Cm(cm)
for g, cm in zip(rec._tbl.tblGrid.findall(qn("w:gridCol")), (2.3, 1.3, 3.0, 8.9)):
    g.set(qn("w:w"), str(int(cm * 567)))
set_text(P(25), "*A – Thêm   M – Sửa   D – Xoá")
set_text(P(28), f"II. Thành phần nghiên cứu: {TITLE}")
H = {"1": body[30], "2": body[35], "3": body[40], "4": body[44], "5": body[49], "6": body[53], "refs": body[55]}
for k, t in (("1", "1. Giới thiệu nghiên cứu (RC-1)"), ("2", "2. Kế hoạch nghiên cứu (RC-2)"), ("3", "3. Tổng quan tài liệu (RC-3)"), ("4", "4. Phương pháp và thiết kế đánh giá (RC-4)"),
             ("5", "5. Thực nghiệm và kết quả (RC-5)"), ("6", "6. Thảo luận, kết luận và hướng phát triển (RC-6)"), ("refs", "III. Tài liệu tham khảo")):
    set_text(Paragraph(H[k], doc), t)
keep = {id(e) for e in H.values()}
for e in body[29:57]:
    if id(e) not in keep:
        delete(e)
sect = body[57]
for k in ("2", "3", "4", "5", "6"):
    Paragraph(H[k], doc).paragraph_format.space_before = Pt(14)


def writer(before, w=None):
    if w is None:
        w = Writer(doc, before)
        w.labels = {"Figure": "Hình", "Table": "Bảng"}
        return w
    w.anchor = before
    return w


# ================================================================ 1
w = writer(H["2"])
w.para(f"Thành phần này đi theo định hướng nghiên cứu ứng dụng do GVHD đặt ra: không đề xuất thuật toán mới, mà nhận diện các vấn đề tích hợp gặp phải khi xây dựng hệ thống giao hàng bằng drone và tủ thông minh "
       f"(DDSLMS, tên sản phẩm Lock.R), chọn giải pháp từ tài liệu, hiện thực trong sản phẩm và đo. Mục 1–4 là đề cương, đang chờ GVHD xác nhận; mục 5–6 trình bày kết quả có đến ngày 30/11/2026 và chuyến giao thực địa ngày 04/12/2026. "
       f"Yêu cầu nào mới đo được một phần thì Bảng 23 ghi phần đã đo và mục 6.3 nêu phần chưa đo; không ô nào được điền bằng giá trị kỳ vọng. Số thập phân viết bằng dấu chấm như trong dữ liệu gốc.")
w.h3("1.1 Bối cảnh nghiên cứu")
w.para(f"Phương tiện bay không người lái được dùng ngày càng nhiều trong giao kiện; một bài tổng quan năm 2025 trên bảy lĩnh vực thấy số liệu phát thải và chi phí hứa hẹn nhưng cũng chỉ ra _sự thiếu kiểm chứng bằng thực nghiệm_ {cite('mohamed2025')}. "
       f"Tủ nhận hàng bỏ được yêu cầu phải có người ở nhà và được nghiên cứu chủ yếu về vị trí đặt và định tuyến {cite('zhang2025')}. Hai ý tưởng này đã được kết hợp trong bài toán định tuyến xe tải–drone "
       f"trong đó tủ còn là điểm đỗ và đổi pin {cite('liu2026')}. Ở Việt Nam, TP. Hồ Chí Minh bắt đầu thử nghiệm có kiểm soát giao hàng bằng drone tại Khu Công nghệ cao từ tháng 1/2026 {cite('vns2026')}.")
w.para("Trong DDSLMS, một lượt giao cần app của khách, ngân hàng, backend trên đám mây, kỹ thuật viên, drone có máy tính riêng, broker MQTT và một tủ phải mở nắp đúng lúc. Từng phần chạy riêng đều được; cái khó là chúng hỏng độc lập, "
       "có đồng hồ khác nhau, nhận tin trễ, hai lần hoặc không nhận được, trong khi một số tác động là vật lý và không hoàn tác được: kiện hàng rơi lên nắp đóng không phải là một giao dịch có thể làm lại.")
w.h3("1.2 Phát biểu vấn đề")
w.para("Bảng 1 tách các vấn đề đã quan sát trong log của dự án khỏi các rủi ro nhận diện khi thiết kế hoặc kiểm thử.", keep=True)
F = S["field"]
w.table("Các vấn đề thực tế trong DDSLMS", ["ID", "Vấn đề", "Bằng chứng", "Ảnh hưởng"], [
    ["C1", "Lệnh tới tủ đến hơn một lần, đến trễ, hoặc đến khi nắp đã mở",
     f"_Rủi ro (thiết kế)_: MQTT QoS 1 có thể chuyển một PUBLISH nhiều lần {cite('mqtt5')}; backend gửi lại cùng một lệnh nắp tối đa 5 lần. "
     f"_Quan sát_: MARKER_DETECTED lặp ngày 28/10, {F['already_open_answers']} phiên có vị trí ghi nhận đã là mở; 29 lệnh mở mà CAB-TU01 trả lời không cần chạy nắp (nhật ký điều khiển).",
     "Động cơ ép vào cuối ray, mòn, nắp chạy khi đang thao tác kiện (độ tin cậy, an toàn)"],
    ["C2", "Trạng thái nắp ghi nhận khác nắp thật; thả kiện quá sớm",
     f"_Quan sát_ 24–28/10: ở {F['before_opened_without_confirmation']} phiên tủ báo nắp mở sau "
     f"{min(F['before_request_to_opened_s'])}–{max(F['before_request_to_opened_s'])} s mà không có xác nhận nào (chạy hết ray mất khoảng 21 s); ngày 28/10 nắp không chạy và đơn kẹt ở ARRIVED.", "Kiện rơi lên nắp đóng, đơn bị kẹt (an toàn, nhất quán)"],
    ["C3", "Telemetry của drone phải đi từ MAVLink (serial) lên đám mây", "_Rủi ro_: mạng di động, broker khởi động lại, rút autopilot. _Quan sát_ trên bàn thử: MAVLink `disconnected` trong khi Pi của drone vẫn online.", "Người vận hành thấy vị trí cũ như vị trí hiện tại (an toàn, hiệu năng)"],
    ["C4", "Webhook ngân hàng được gửi lại hoặc gửi hai lần", f"_Rủi ro_: nhà cung cấp nêu rõ một giao dịch có thể đến nhiều lần và khuyên dùng mã giao dịch duy nhất {cite('sepay')}.", "Ghi tiền hai lần, lặp sự kiện hoàn tất (nhất quán)"],
    ["C5", "Mở ô trái phép", "_Rủi ro_: dò PIN, phát lại token Bluetooth. _Quan sát_ 25/11 (kiểm thử nghiệm thu): bảy mã sai ở kiosk không làm ô bị khoá.", "Mất kiện hàng (bảo mật)"],
    ["C6", "Trạng thái đến app trễ", "Chỉ là _rủi ro_", "Trải nghiệm kém (hiệu năng)"],
    ["C7", "Gán drone đang bận, pin yếu hoặc đang bảo trì", "_Rủi ro_; đã có quy tắc chấp nhận (BR-11)", "Điều phối không an toàn (an toàn)"],
], [1.0, 4.2, 6.8, 4.0], bold_first=True)
w.h3("1.3 Mục tiêu nghiên cứu")
w.para("**Mục tiêu chung.** Tìm hiểu các thách thức tích hợp thực tế của một hệ thống giao hàng drone–tủ thông minh có thể giải quyết bằng giải pháp phần mềm và IoT sẵn có như thế nào, và các giải pháp đó hiệu quả đến đâu trong thực nghiệm.", after=3)
w.bullets(["O1 – nhận diện các thách thức kỹ thuật chính khi tích hợp drone, tủ và nền tảng đám mây;",
           "O2 – khảo sát và chọn giải pháp phù hợp từ tiêu chuẩn và công trình đã có;",
           "O3 – hiện thực các giải pháp đã chọn trong DDSLMS;",
           "O4 – đánh giá bằng thực nghiệm theo tiêu chí rõ ràng;",
           "O5 – nêu giới hạn và bài học."])
w.h3("1.4 Câu hỏi nghiên cứu")
w.table("Câu hỏi nghiên cứu", ["RQ", "Câu hỏi và các phương án so sánh", "Chỉ số", "Bối cảnh", "Liên kết sản phẩm"], [
    ["RQ1", "Những thách thức kỹ thuật chính khi tích hợp drone, tủ thông minh IoT và nền tảng đám mây là gì?", "Số lượng và bằng chứng của thách thức (quan sát / rủi ro)", "Log, kiểm thử và thiết kế của DDSLMS", "FE-06, FE-08, FE-12, FE-14"],
    ["RQ2", "Giải pháp phần mềm và IoT sẵn có giải quyết chúng thế nào, và đáp ứng tiêu chí về độ tin cậy, bảo mật, hiệu năng đến mức nào? C1: không chặn / mã lệnh / vị trí / hạn lệnh / đủ; C2: hẹn giờ so với thả khi có xác nhận; C3: cầu nối khi có lỗi; C4: kiểm trong code so với chỉ mục duy nhất so với xử lý tuần tự; "
     "C5: khoá PIN và token dùng một lần, trước và sau khi sửa", "Giải pháp truy được tới code; lần chạy thừa, lần thả sớm, tỷ lệ nhận tin, độ trễ, giao dịch trùng, lần mở trái phép", "Code sản phẩm ngày 30/11/2026; chạy phòng thí nghiệm và hồ sơ thực địa CAB-TU01", "ADR-0007, ADR-0008; BR-02, BR-09, BR-11; F-03, F-05, F-07, F-09, F-12; N4, N5"],
], [1.0, 6.4, 3.3, 2.7, 2.6], bold_first=True)
w.h3("1.5 Phạm vi và giới hạn")
w.para("Hướng dẫn yêu cầu 4–5 thách thức tiêu biểu, đo được. Nghiên cứu C1–C5. C6 do nhóm đo trên hệ thống đã triển khai như yêu cầu N3; C7 là kiểm tra ràng buộc, đã có F-11 và các test case TC28-01, TC28-02 của Report 5. Báo cáo không tuyên bố kết quả cho hai mục này.", after=3)
w.table("Phạm vi", ["Trong phạm vi", "Ngoài phạm vi"], [
    ["Xử lý lệnh nắp và đồng bộ nắp–servo", "Thuật toán điều khiển bay hoặc hạ cánh chính xác mới"],
    ["Cầu nối telemetry MAVLink–MQTT", "Bay thật ngoài trời có kiện; mạng quy mô lớn"],
    ["Xử lý webhook ngân hàng (SePay VietQR)", "Xây dựng cổng thanh toán"],
    ["Khoá PIN và token Bluetooth dùng một lần", "Sinh trắc học, phá phần cứng, kiểm thử xâm nhập đầy đủ"],
    ["Thí nghiệm trên code sản phẩm; hồ sơ thực địa của một tủ", "Gán drone tối ưu, chiến lược theo pin (đã bỏ khỏi đăng ký, BM03 số 1–3)"],
], [1, 1])
w.h3("1.6 Đóng góp dự kiến")
w.bullets(["danh sách thách thức tích hợp có bằng chứng của một nguyên mẫu tủ–drone thật;",
           "thiết kế nhiều lớp cho lệnh nắp và quy tắc xác nhận trước khi thả kiện, tác dụng của từng lớp được đo bằng cách bỏ lần lượt;",
           "thí nghiệm chạy lại được kèm dữ liệu thô, gồm cả những trường hợp giải pháp đã hiện thực chưa đủ;",
           "với mỗi trường hợp đó, một bản sửa được đo bằng cùng thí nghiệm rồi đưa vào sản phẩm;",
           "bài học kỹ thuật cho các hệ thống logistics IoT tương tự."])

# ================================================================ 2
w = writer(H["3"], w)
w.h3("2.1 Động lực nghiên cứu")
w.bullets(["**Độ tin cậy** – các thành phần phải phối hợp đúng và phục hồi khi một phần biến mất (C1, C3).",
           "**Bảo mật** – sự kiện thanh toán và việc mở ô vật lý phải chống được phát lại và dò mã (C4, C5).",
           "**Hiệu năng** – độ trễ phải nằm trong yêu cầu N2 và N3 của sản phẩm.",
           "**Nhất quán** – trạng thái phần mềm phải đi theo trạng thái vật lý, không phải ngược lại (C2, C4)."])
w.h3("2.2 Khung nghiên cứu đề xuất")
w.para("Công việc đi theo sáu bước: nhận diện vấn đề, tổng quan tài liệu, chọn giải pháp, hiện thực, đánh giá thực nghiệm, phân tích. Hình 1 cho thấy một vấn đề trở thành kết quả đo được như thế nào.", keep=True)
w.figure(FIG / "fig5-evaluation.png", "Thiết kế đánh giá (lưu đồ)", 15.8)
w.h3("2.3 Ánh xạ vấn đề – giải pháp")
w.table("Ánh xạ vấn đề – giải pháp", ["ID", "Giải pháp có thể dùng", "Chọn cho DDSLMS", "Trọng tâm đánh giá", "Nghiên cứu"], [
    ["C1", "QoS 2; mã lệnh; hạn lệnh; kiểm trạng thái", "QoS 1 + mã lệnh + hạn lệnh + vị trí nắp", "Động cơ chạy lặp", "Có"],
    ["C2", "Trễ cố định; trạng thái đã xác nhận", "Xác nhận trạng thái và đồng bộ sự kiện", "Thứ tự thao tác, thả sớm", "Có"],
    ["C3", "MAVLink trực tiếp qua di động; cổng cầu nối", "Cầu nối MAVLink–MQTT trên Pi của drone", "Nhận tin, độ trễ, phục hồi", "Có"],
    ["C4", "Kiểm trong code; khoá duy nhất; bảng sự kiện đã xử lý", "Kiểm mã giao dịch ngân hàng trong code", "Giao dịch trùng", "Có"],
    ["C5", "PIN có khoá; kiểm trực tuyến; token ký ngoại tuyến", "Khoá PIN + token Ed25519 dùng một lần", "Lần mở trái phép", "Có"],
    ["C6", "Hỏi định kỳ; WebSocket", "STOMP qua WebSocket", "Độ trễ cập nhật", "Không (N3)"],
    ["C7", "Thủ công; kiểm ràng buộc; tối ưu", "Kiểm ràng buộc (rảnh, pin, bảo trì)", "Tính hợp lệ khi gán", "Không (TC28)"],
], [1.0, 4.6, 4.6, 3.6, 1.6], bold_first=True, center=(4,))
w.h3("2.4 Phương pháp nghiên cứu")
w.para("Nghiên cứu kết hợp tổng quan tài liệu, nghiên cứu tình huống kỹ thuật DDSLMS, thiết kế và hiện thực, thí nghiệm có kiểm soát và phân tích so sánh. Chỉ so sánh theo ba cách: **loại bỏ từng lớp** (ablation: cùng code, bỏ một lớp bảo vệ, C1), "
       "**đường cơ sở phản thực tế trên cùng lần chạy** (C2) và **bản sửa** (cùng kịch bản trên sản phẩm sau các bản sửa ngày 30/11/2026). Hồ sơ thực địa chỉ mang tính mô tả; vì firmware và cài đặt thay đổi giữa các phiên nên không tuyên bố cải thiện trước/sau từ hồ sơ này.")
w.table("Kế hoạch nghiên cứu", ["Mục", "Kế hoạch"], [
    ["Hướng tiếp cận", "So sánh bằng thí nghiệm trên code sản phẩm với GPIO, autopilot và dịch vụ ngoài mô phỏng, cộng với log thực địa của một tủ thật."],
    ["Dữ liệu", f"Do thí nghiệm tạo ra (CSV, `docs/research/experiments/results`); {F['sessions']} phiên nắp của CAB-TU01 từ log production (chỉ đọc, không có dữ liệu cá nhân). Chủ sở hữu: nhóm."],
    ["Nguồn lực", "Một laptop (Windows 11, RAM 16 GB), Python 3.12, JDK 21, Maven; tủ CAB-TU01 và drone DRONE-S550-07 cho các phép thử vật lý."],
    ["Công việc nghiên cứu trong R2", "WBS 9 của Report 2 (thêm ngày 08/12/2026): 9.1 tổng quan tài liệu (3 ngày công), 9.2 thiết kế thí nghiệm (3), 9.3 chạy phòng thí nghiệm (3), 9.4 thử vật lý trên CAB-TU01 (4), 9.5 báo cáo Research Component (3)."],
    ["Rủi ro và phương án dự phòng", "Không thể bay ngoài trời (thời tiết hoặc giới hạn bay): dùng quy trình bàn thử (marker trước camera) và log đã ghi. Tủ offline: dùng giàn thử GPIO mô phỏng. Không thử được ngân hàng: gọi bộ xử lý webhook với định dạng đã ghi."],
    ["Kết quả mong đợi và chỉ số thành công", "Thí nghiệm chạy lại được và báo cáo này; mỗi thách thức C1–C5 có một tiêu chí ở Bảng 12, hoặc đạt, hoặc được báo là không đạt kèm nguyên nhân."],
], [3.2, 12.6], bold_first=True)
w.h3("2.5 Kế hoạch và tiến độ")
w.table("Các hoạt động", ["Hoạt động", "Kết quả mong đợi", "Tình trạng ngày 30/11/2026"], [
    ["Tổng quan tài liệu", "Công trình liên quan và so sánh giải pháp (mục 3)", "Xong; còn năm bài phải đọc toàn văn (đánh dấu †)"],
    ["Phân tích vấn đề", "Danh sách thách thức tích hợp (Bảng 1 và 10)", "Xong"],
    ["Thiết kế và hiện thực giải pháp", "Giải pháp trong sản phẩm (mục 4.4)", "Xong cho C1–C5"],
    ["Thử nghiệm", "Test case và dữ liệu thô", "Xong phòng thí nghiệm, các bản sửa (triển khai 30/11/2026) và hồ sơ thực địa; dự kiến lặp lại vật lý trên CAB-TU01"],
    ["Phân tích kết quả và viết báo cáo", "Bảng, biểu đồ, phát hiện", "Bản này; bản cuối nằm trong Report 7"],
], [4, 6, 6])

# ================================================================ 3
w = writer(H["4"], w)
n_full = sum(1 for k, (r, _) in REFS.items() if r == "full")
n_abs = sum(1 for k, (r, _) in REFS.items() if r == "abstract")
n_doc = sum(1 for k, (r, _) in REFS.items() if r == "doc")
w.para(f"**Cách tìm tài liệu.** Xuất phát từ mười hai công trình GVHD gợi ý; thông tin thư mục được kiểm trong Crossref và OpenAlex. Tìm thêm bằng các từ khoá _drone parcel locker_, _MQTT QoS duplicate_, _idempotent webhook_, _drone fleet battery assignment_ (2013–2026). "
       f"Tiêu chí chọn: nói trực tiếp về một trong C1–C7 và mở được toàn văn hoặc tóm tắt. Trích dẫn {n_full + n_abs} công trình học thuật và {n_doc} tiêu chuẩn, tài liệu chính thức hoặc tin tức. {n_full} công trình học thuật được xem toàn văn; {n_abs} công trình chỉ mở được tóm tắt, "
       f"đánh dấu † cho tới khi một thành viên đọc. Ba công trình được gợi ý nhưng không truy cập hoặc không mở được (Zou và cộng sự 2024; Longo và Redondi 2023; Shu và cộng sự 2026) không được trích.")
w.h3("3.1 Hệ thống giao hàng bằng drone")
w.para(f"Bài tổng quan của Mohamed và Mohamed {cite('mohamed2025')} bao quát khía cạnh môi trường, kinh tế, xã hội, chính sách, định tuyến, sạc và năng lượng, và nêu thiếu kiểm chứng thực nghiệm là một khoảng trống. Raivi và cộng sự {cite('raivi2023')} chia định tuyến drone thành lập quỹ đạo, "
       f"sạc và bảo mật, trong đó bảo mật chủ yếu bàn về bảo vệ dữ liệu giao hàng bằng blockchain; tương tác với thiết bị nhận không được xét. Gán đội bay dưới giới hạn năng lượng được Talamali và cộng sự {cite('talamali2025')} nghiên cứu: UAV tự quyết định theo mức pin, khối lượng kiện và "
       f"quãng đường cho kết quả tốt hơn ngưỡng cố định trong mô phỏng. DDSLMS dùng ngưỡng cố định (pin trên 20 %, BR-11); đây là kiểm tra ràng buộc, không phải tối ưu.")
w.h3("3.2 Hệ thống tủ thông minh IoT")
w.para(f"Zhang và Demir {cite('zhang2025')} thấy tài liệu về tủ tập trung vào vị trí và định tuyến, và kêu gọi nghiên cứu thực nghiệm về tích hợp với các hệ thống logistics đô thị khác. Hai công trình của một nhóm Bồ Đào Nha gần với bài toán của chúng tôi hơn: so sánh các đường truyền giữa điện thoại, tủ và máy chủ "
       f"về tiện lợi, độ tin cậy, bảo mật và chi phí phần cứng {cite('silva2025')}, và nền chạy serverless ở biên cho tủ ít tài nguyên {cite('seleiro2025')}, trả lời trung bình 79 ms so với 51 ms của dịch vụ Spring nhưng tốn ít bộ nhớ hơn khi có dưới bảy dịch vụ. DDSLMS có cùng ba bên và thêm "
       f"một đường ngoại tuyến (Bluetooth), trong đó quyền mở nằm ở token có chữ ký chứ không ở mạng.")
w.h3("3.3 Tích hợp IoT và đám mây")
w.para(f"MQTT có ba mức: nhiều nhất một lần, ít nhất một lần và đúng một lần giữa client và broker {cite('mqtt5')}. Thí nghiệm cho thấy cái giá: subscriber QoS 0 có độ trễ thấp nhất; QoS 1 hợp với ứng dụng cần nhận tin _và xử lý được tin trùng_; QoS 2 chỉ nên dùng khi không chấp nhận cả mất lẫn trùng "
       f"{cite('puthiyidam2024')}; mất tin và độ trễ đã được phân tích cho ba mức QoS và nhiều kích thước tin {cite('lee2013')}. Cổng xử lý dữ liệu thiết bị trước khi lên đám mây là mẫu IoT thường gặp; một tổng quan 67 bài phân loại các cổng từ thụ động tới hoàn toàn tự động {cite('beniwal2022')}. "
       f"MAVLink cung cấp tin gọn có mã kiểm và số thứ tự ở phía phương tiện {cite('mavlink')}. Với phía dùng, WebSocket cho kênh hai chiều trên một kết nối TCP mà vòng đời phải được quản lý {cite('rfc6455')}.")
w.h3("3.4 Độ tin cậy và bảo mật hệ thống")
w.para(f"Juluri và Nune {cite('juluri2023')} cho rằng hiệu ứng nghiệp vụ đúng một lần nên xây trên đường truyền ít nhất một lần bằng cách khử trùng ở bên nhận, với sổ khoá và thời gian lưu. Desai {cite('desai2026')} bổ sung rằng gửi lại, giao diện luỹ đẳng, điểm kiểm và đối soát chống những lỗi khác nhau và đều cần. "
       f"Nhà cung cấp thanh toán đưa ra cùng lời khuyên ở dạng cụ thể: lưu mã giao dịch trong cột UNIQUE {cite('sepay')}. Với truy cập ngoại tuyến, chữ ký Ed25519 cho phép thiết bị chỉ giữ khoá công khai kiểm được token {cite('rfc8032')}; muốn dùng một lần thì bên kiểm vẫn phải nhớ.")
w.h3("3.5 So sánh các giải pháp đã có")
w.table("Các cách tiếp cận cho từng vấn đề", ["Cách tiếp cận", "Cách hoạt động", "Kết quả công bố", "Điểm mạnh", "Hạn chế với bài toán này", "Nguồn"], [
    ["QoS 2 (C1)", "Bắt tay bốn bước, mỗi chặng chuyển một lần", "Chỉ nên dùng khi không chấp nhận cả mất lẫn trùng", "Đường truyền không sinh tin trùng", "Không chặn việc ứng dụng gửi lại hoặc lệnh trễ", cite("mqtt5", "puthiyidam2024")],
    ["QoS 1 + bên nhận luỹ đẳng (C1)", "Thiết bị nhớ mã lệnh", "QoS 1 nên dùng khi xử lý được tin trùng", "Chịu được gửi lại; tin nhỏ", "Phải định nghĩa bộ nhớ và thời gian lưu; mất khi khởi động lại", cite("puthiyidam2024", "juluri2023")],
    ["Thả theo hẹn giờ cố định (C2)", "Thả sau một khoảng trễ cố định (1.2 × hành trình danh định)", "— (đối chứng trong E2)", "Đơn giản; không cần kênh phản hồi", "Thả sớm khi nắp chạy chậm hoặc dừng giữa chừng", "—"],
    ["Xác nhận trạng thái (C2)", "Chỉ làm sau khi thiết bị báo trạng thái", "Khái niệm điểm kiểm giữa các chặng", "Không phụ thuộc thời gian", "Chỉ tốt bằng cảm biến đứng sau báo cáo", cite("desai2026")],
    ["Cổng cầu nối (C3)", "Máy tính đi kèm dịch và chuyển tiếp", "Phân loại 67 công trình về cổng", "Autopilot không lên mạng và chỉ bị đọc", "Thêm một máy tính có thể hỏng", cite("beniwal2022", "mavlink")],
    ["Kiểm rồi ghi (C4)", "Tra mã, rồi ghi", "—", "Đơn giản; đúng với gửi lại lần lượt", "Tranh chấp giữa hai yêu cầu cùng lúc", cite("desai2026")],
    ["Khoá duy nhất (C4)", "CSDL từ chối mã thứ hai", "Trung vị khoảng 1 ms cho sổ khoá", "Đúng khi chạy song song", "Tác động trước khi commit cũng phải được bảo vệ", cite("juluri2023", "sepay")],
    ["Đường điện thoại–tủ–máy chủ (C5)", "Thử nhiều chiến lược truyền", "Đánh đổi theo môi trường", "Chọn theo chi phí và kết nối", "Uỷ quyền ngoại tuyến không phải kiểu token của chúng tôi", cite("silva2025")],
    ["Token ký ngoại tuyến (C5)", "Token Ed25519 kiểm bằng khoá công khai khi mất mạng; nhớ nonce đã dùng", "Đặc tả RFC 8032", "Chạy ngoại tuyến; lộ khoá công khai không làm giả được token", "Dùng một lần đòi hỏi lưu nonce bền vững qua khởi động lại", cite("rfc8032")],
    ["Gán theo ngưỡng (C7)", "Cho bay khi pin trên mức cố định", "Kém hơn cách đấu giá có học trong mô phỏng", "Đơn giản, giải thích được", "Không xét năng lượng", cite("talamali2025")],
], [2.6, 3.0, 2.8, 2.5, 3.3, 1.6], size=8.5, bold_first=True, center=(5,))
w.table("Ma trận tài liệu († chỉ đọc tóm tắt)", ["Nguồn", "Bài toán", "Cách tiếp cận", "Đánh giá", "Hạn chế (với chúng tôi)", "Liên quan"], [
    [cite.mark("mohamed2025"), "UAV chặng cuối", "Tổng quan bảy lĩnh vực", "Tổng hợp tài liệu", "Nêu thiếu kiểm chứng thực nghiệm; không có tích hợp thiết bị", "Động lực"],
    [cite.mark("liu2026"), "Xe tải–drone có tủ, vùng cấm bay", "Heuristic học tăng cường", "Dữ liệu mô phỏng", "Giả định tủ chứa không giới hạn", "Tủ là nút của drone"],
    [cite.mark("raivi2023"), "Định tuyến drone", "Tổng quan: quỹ đạo, sạc, bảo mật", "So sánh thuật toán", "Không xét thiết bị nhận", "C3, C5"],
    [cite.mark("talamali2025"), "Gán dưới giới hạn năng lượng", "Đấu giá + học trực tuyến", "Mô phỏng, 20 lần chạy", "Một kho; không có tủ", "C7"],
    [cite.mark("zhang2025"), "Tủ nhận hàng", "Tổng quan hệ thống", "PRISMA", "Ít bằng chứng về tích hợp và AI", "C2, C5"],
    [cite.mark("silva2025"), "Điện thoại–tủ–máy chủ", "Chiến lược truyền", "Hiện thực và thử", "Chưa đọc toàn văn", "C5"],
    [cite.mark("seleiro2025"), "Nền chạy ở biên của tủ", "Hàm serverless (faasd)", "Bộ nhớ và độ trễ so với dịch vụ Spring", "Nguyên mẫu, chưa gắn vào tủ thật", "Kiến trúc"],
    [cite.mark("beniwal2022"), "Cổng IoT", "Tổng quan hệ thống", "67 trên 2,347 bài", "Không riêng cho drone", "C3"],
    [cite.mark("puthiyidam2024"), "Hiệu năng MQTT", "QoS, kích thước, số client", "Broker Raspberry Pi 3, client ESP32", "Chỉ độ trễ; không có cơ cấu chấp hành", "C1, C3"],
    [cite.mark("lee2013"), "Mất tin và trễ của MQTT", "QoS 0–2, kích thước tin", "Bắt gói", "Mạng năm 2013", "C1, C3"],
    [cite.mark("juluri2023"), "Chuyển tin trùng", "Luỹ đẳng ngữ nghĩa ở bên nhận", "Phân tích", "Không có tác động vật lý", "C1, C4"],
    [cite.mark("desai2026"), "Xử lý sự kiện", "Gửi lại theo chặng, luỹ đẳng", "Khái niệm, không có số đo", "Tác giả tự nêu", "C1, C2, C4"],
], [1.2, 2.8, 3.3, 3.0, 3.6, 2.1], size=8.5, center=(0,))
w.h3("3.6 Khoảng trống và lý do chọn giải pháp")
w.para("**Điều đã rõ.** Mức bảo đảm của đường truyền, luỹ đẳng ở bên nhận, mã giao dịch duy nhất, cổng và token ký đều được hiểu rõ khi xét riêng; mạng lưới tủ–drone đã từng được thiết kế. **Khoảng trống.** Trong các công trình đã xem, thiết bị nhận được đơn giản hoá (ví dụ tủ chứa không giới hạn) hoặc hiệu ứng luỹ đẳng "
       "là một lần ghi CSDL. Chúng tôi không thấy số đo về điều xảy ra khi hiệu ứng là một động cơ và một servo, bộ điều khiển khởi động lại, và xác nhận chỉ là số bước. Đây là nhận định về các công trình liệt kê ở trên, không phải tuyên bố về tính mới. "
       "Vì vậy DDSLMS thử nghiệm việc chọn, kết hợp và giới hạn của các giải pháp đã biết trên một nguyên mẫu đầu–cuối.")

# ================================================================ 4
w = writer(H["5"], w)
w.h3("4.1 Kiến trúc tổng thể")
w.para("Hình 2–5 thể hiện hệ thống như đã hiện thực ngày 30/11/2026 (Report 4 mục 1.1, 3.14–3.17); nhãn C1–C5 đánh dấu nơi mỗi thách thức xảy ra.", keep=True)
w.figure(FIG / "fig1-architecture.png", "Kiến trúc tổng thể: thành phần và đường truyền", 15.9)
w.figure(FIG / "fig2-workflow.png", "Quy trình giao bằng drone từ đặt đơn tới nhận hàng", 15.9)
w.figure(FIG / "fig3-sequence.png", "Trình tự mở nắp và thả kiện", 15.0)
w.figure(FIG / "fig4-states.png", "Trạng thái của đơn, chặng giao và drone (các chuyển chính)", 15.9)
w.h3("4.2 Thành phần phần cứng và phần mềm")
w.table("Các thành phần thực tế", ["Thành phần", "Phần cứng / công nghệ", "Chức năng"], [
    ["Drone", "Khung S550, Pixhawk 6C chạy ArduPilot", "Bay; nguồn telemetry (DDSLMS chỉ đọc)"],
    ["Cổng trên drone", "Raspberry Pi 5, Python, pymavlink, paho-mqtt, camera Pi, servo MG996R", "Cầu nối MAVLink–MQTT, nhận ArUco, thả kiện"],
    ["Tủ CAB-TU01", "Raspberry Pi 5, relay 8 kênh với 7 khoá điện, hai nắp trượt (Nema 17, TB6600); không nối công tắc hành trình, vị trí nắp tính theo số bước", "Điều khiển ô và nắp, mở bằng Bluetooth, chạy kiosk"],
    ["Truyền thông", "MQTT (QoS 0 telemetry, QoS 1 lệnh và sự kiện), HTTPS REST, STOMP qua WebSocket, Bluetooth LE", "Liên lạc thiết bị và phía dùng"],
    ["Backend", "Java 21, Spring Boot 3.5, 10 dịch vụ nghiệp vụ sau API gateway và service discovery, RabbitMQ; Azure VM, Docker Compose", "Nghiệp vụ, API, điều phối thiết bị"],
    ["Cơ sở dữ liệu", "PostgreSQL 16, mỗi dịch vụ một CSDL", "Lưu trữ"],
    ["Phía dùng", "App Flutter; web quản trị và kiosk React", "Tương tác của khách, kỹ thuật viên, quản trị viên"],
], [2.7, 8.2, 5.0], bold_first=True)
w.h3("4.3 Nhận diện thách thức nghiên cứu")
w.table("Thách thức: điều kiện, nguyên nhân và ảnh hưởng", ["ID", "Thành phần", "Xảy ra khi", "Nguyên nhân gốc", "Ảnh hưởng", "Giải pháp"], [
    ["C1", "MQTT / nắp", "Mất ACK, broker hoặc tủ nối lại, người vận hành bấm lại", "Đường truyền ít nhất một lần cộng việc ứng dụng gửi lại (_xác nhận trong code_)", "Động cơ chạy lặp", "Mã lệnh, hạn lệnh, vị trí"],
    ["C2", "Nắp / servo", "Tủ trả lời trước khi hoặc khi không chạy", "Trạng thái do phần mềm báo, không phải cơ cấu (_xác nhận trong log và bằng mắt, 28/10_)", "Thả lên nắp đóng", "Yêu cầu xác nhận"],
    ["C3", "Drone / đám mây", "Đứt mạng, broker khởi động lại, rút autopilot", "Các liên kết độc lập, không chung đồng hồ (_giả thuyết, thử ở E3_)", "Mất hoặc cũ vị trí", "Cầu nối có cờ dữ liệu cũ"],
    ["C4", "Thanh toán", "Gửi lại, gửi tay, hai webhook trên một địa chỉ", "Tra cứu và ghi không nguyên tử (_xác nhận ở E4_)", "Ghi hai lần", "Xử lý luỹ đẳng"],
    ["C5", "Mở ô", "Dò mã, phát lại, token giả", "Bí mật chung 6 chữ số; token đi qua sóng (_thiết kế_)", "Mở trái phép", "Khoá PIN; token ký dùng một lần"],
], [0.9, 2.0, 3.5, 4.2, 2.6, 2.7], size=8.5, bold_first=True)
w.h3("4.4 Giải pháp đề xuất và hiện thực")
w.para("**C1 – lệnh nắp luỹ đẳng** (`iot/services/locker_service.py`, `_run_drone_lid`). Backend tạo một `commandId` cho mỗi phiên và gửi lại nguyên vẹn; tủ trả lời từ bộ nhớ thay vì chạy. Mã lệnh giữ trong RAM 3,600 s (`DRONE_LID_COMMAND_MEMORY_S`); chúng **mất khi bộ điều khiển khởi động lại**. "
       "Vị trí nắp ghi trong file nên còn sau khởi động lại; lệnh mở cũ hơn `expiresAt` (600 s từ lúc mở phiên) bị từ chối. Cửa ô khách (relay) nằm ngoài lớp chặn này.", after=3)
w.code("""khi nhận lệnh (action, commandId, expiresAt):
    nếu commandId đã có trong bộ nhớ:            # chặn 1: danh tính
        gửi kết quả đã lưu, duplicate = true; dừng
    nếu action = open và đã quá expiresAt:       # chặn 2: còn hạn
        gửi FAILED COMMAND_EXPIRED; dừng
    nếu nắp đã ở vị trí đích:                    # chặn 3: trạng thái
        gửi SUCCESS alreadyInPosition; dừng
    gửi ACCEPTED; chạy động cơ đúng số bước còn thiếu
    gửi SUCCESS + lidConfirmation (LIMIT_SWITCH | STEP_COUNT) hoặc FAILED; ghi nhớ""")
w.para("**C2 – thả sau khi có xác nhận** (`order-service/DroneLockerCommunicationService`, `iot/drone-iot/lockr_drone/delivery.py`, `release.py`). Lệnh thả chỉ gửi khi kết quả SUCCESS có `lidConfirmation` là LIMIT_SWITCH hoặc STEP_COUNT; kết quả không có, hoặc là BYPASS, được ghi LID_UNVERIFIED. "
       "Lệnh tới drone mang chữ ký HMAC-SHA256; tin không có hoặc sai chữ ký bị bỏ. Drone thả đúng một lần mỗi phiên: máy trạng thái bỏ qua LID_OPENED lặp.")
w.para("**C3 – cầu nối MAVLink–MQTT** (`iot/drone-iot`). Bộ đọc chỉ-đọc trên máy tính đi kèm xin năm loại tin ở 2 Hz và gửi mỗi giây một tin JSON có chữ ký ở QoS 0. Giá trị cũ không được gửi lại sau khi mất mạng; mỗi nhóm mang tuổi và cờ `stale`, và `link.mavlink` thành `heartbeat_lost` sau 5 s im lặng. "
       "Tự nối lại (chờ 1–30 s), có trạng thái online/offline lưu trên broker và Last Will.")
w.para("**C4 – xử lý webhook** (`payment-service/PaymentService.handleSepayWebhook`). So khoá API trong thời gian không đổi; tra mã giao dịch ngân hàng; mã đã biết thì trả kết quả đã lưu; nếu chưa, hoàn tất thanh toán và phát sự kiện, tất cả trong một giao dịch CSDL. Cột `reference_transaction_id` không có ràng buộc duy nhất; từ 30/11/2026 các bản của cùng một giao dịch ngân hàng chờ nhau (bên dưới).")
w.para("**C5 – kiểm soát mở ô.** _PIN_ (`iot-service/IotService.verifyAccess`): mỗi ô một bộ đếm trong CSDL; năm mã sai phải khoá ô 15 phút (BR-09). Mã được tra ở order-service qua Feign client có bộ ngắt mạch; lần tra thất bại không phải câu trả lời 4xx được coi là sự cố và không bị đếm. Bản đầu chỉ nhìn ngoại lệ ngoài cùng; bản triển khai ngày 30/11/2026 (backend `cd68147`) sửa chỗ này và thêm giới hạn theo nơi gọi (bên dưới). Từ 09/12/2026 (backend #184) mã vẫn được kiểm trong lúc ô hoặc nơi gọi đang khoá, nhưng chậm lại (bên dưới). _Bluetooth_ "
       "(`iot/services/ble_open_token.py`): token 91 byte gồm tủ, ô, người dùng, hạn (120 s) và nonce, ký Ed25519; tủ chỉ giữ khoá công khai, chạy ngoại tuyến và nhớ nonce đã dùng tới khi hết hạn (bản đầu trong RAM, từ 30/11/2026 trên đĩa).")
w.para(f"**Các bản sửa.** Chỗ nào thí nghiệm cho thấy lỗ hổng, một thay đổi được viết và đo trước trên bản sao của code (`candidate_fix.py`, `java/apply_candidate_fix.py`), rồi đưa vào sản phẩm ngày {FIXC['date']} (iot `{FIXC['iot']}`, backend `{FIXC['backend_pin']}` và `{FIXC['backend_webhook']}`) và đo lại. Bảng mô tả bản đang chạy trong sản phẩm.", after=3, keep=True)
w.table("Các bản sửa đưa vào sản phẩm (30/11/2026 và 09/12/2026)", ["ID", "Lỗ hổng", "Thay đổi"], [
    ["C1", "Mất bộ nhớ lệnh khi khởi động lại; cửa ô khách không kiểm mã lệnh", "Mã của lệnh nắp và lệnh cửa được ghi ra file trước khi cơ cấu chạy, kèm kết quả khi có. Lệnh nhận trước khi khởi động lại không bao giờ chạy lần nữa; nếu không biết vị trí nắp thì trả FAILED (POSITION_UNKNOWN), nên không kiện nào bị thả theo phỏng đoán. Không ghi được file thì bộ điều khiển vẫn nhớ trong RAM."],
    ["C4", "Tra và ghi không nguyên tử; sự kiện gửi trước commit", "Mỗi mã giao dịch ngân hàng một khoá CSDL suốt giao dịch (`pg_advisory_xact_lock`) và sự kiện phát sau commit. Bản trong phòng thí nghiệm thêm chỉ mục duy nhất làm lớp chặn thứ hai; sản phẩm bỏ phần này để không có migration nào chạm vào các thanh toán đã có."],
    ["C5 PIN", "Mã sai bị coi là sự cố; bộ đếm không nguyên tử; mã gõ ở kiosk không gắn với ô nào nên không đếm theo ô được", "Tìm câu trả lời 4xx trong cả chuỗi nguyên nhân; một câu lệnh nguyên tử vừa đếm vừa đặt khoá; giới hạn theo địa chỉ nơi gọi (cùng cấu hình admin: 5 mã sai rồi 15 phút) cho mọi lối vào nhận mã. Bản trong phòng thí nghiệm thì xếp tuần tự từng ô bằng khoá CSDL. Từ 09/12/2026 khoá không còn từ chối mọi mã: vẫn kiểm từng mã một, sau mỗi mã sai phải đợi 20 giây, mã sai gia hạn khoá, nên mã đúng vẫn mở được ô."],
    ["C5 token", "Quên token đã dùng khi khởi động lại", "Ghi nonce ra đĩa trước khi mở ô; không ghi được thì từ chối token."],
], [1.5, 4.6, 9.8], bold_first=True)
w.h3("4.5 Thiết kế thí nghiệm")
w.table("Thiết kế đánh giá", ["Mục", "Nội dung"], [
    ["Câu hỏi nghiên cứu", "RQ2 (phương án ở Bảng 2)"],
    ["Phương án (phiên bản, tham số)", f"Code sản phẩm bản đầu: iot `{E1M['iot_commit']}`, backend `{JAVA['backend_commit']}`; sau khi sửa: iot `{FIXC['iot']}`, backend `{FIXC['backend_pin']}` (PIN) và `{FIXC['backend_webhook']}` (webhook). C1: FULL, NO_ID, NO_POSITION, NO_EXPIRY, NONE. C2: thả khi có xác nhận; hẹn giờ = 1.2 × hành trình danh nghĩa. C4: hiện tại; chỉ thêm chỉ mục duy nhất; sau khi sửa. C1 và C5: thêm phương án sau bản sửa ở mục 4.4."],
    ["Đường cơ sở", "C1: NONE (không chặn). C2: hẹn giờ. C4: hiện tại. C3, C5: tiêu chí rõ ràng bên dưới."],
    ["Chỉ số (tên, công thức, đơn vị)", "Lần chạy thừa = số lần chạy − số mong đợi; tỷ lệ đúng trình tự = lần đúng / số lần; tỷ lệ nhận = số thứ tự nhận được khác nhau / số đã tạo; độ trễ = lúc đến − `observedAt` (ms), trung bình và P95; thời gian phục hồi (s); bản ghi trùng = bản ghi hoàn tất − giao dịch ngân hàng; lần mở trái phép = lần mở − số cho phép; mã sai đã thử = mã sai chưa gặp khoá."],
    ["Dữ liệu hoặc kịch bản", "E1 tám kịch bản, E2 bảy, E3 năm, E4 chín, E5 mười ba + sáu + một + ba (Bảng 13–14 và 16–22; Bảng 15 là chuyến giao thực địa ngày 04/12/2026). Kết quả mong đợi ghi trong từng bảng."],
    ["Tách tập tinh chỉnh / đánh giá", "Không tinh chỉnh tham số: dùng mặc định của sản phẩm. Kịch bản và hành vi mong đợi được viết thành code trước khi chạy; các lần gỡ lỗi 1–2 lượt đã được xem trước khi viết bảng này rồi bị ghi đè. Các tiêu chí dưới đây chưa được GVHD xác nhận trước khi chạy; nếu thay đổi, mọi thứ chạy lại được."],
    ["Môi trường (máy, phiên bản, số lần chạy)", f"Laptop Windows 11, Python {E1M['python']}, JDK 21; mạng loopback; GPIO, autopilot, order-service và RabbitMQ mô phỏng; {JAVA['database'].replace('local container', 'container trên máy')} cho E4 và E5b–E5d. 30 lần mỗi ô (E1, E2, E4), 100 (E5), 300 s hoặc 5–10 sự kiện (E3)."],
    ["Tiêu chí kết luận (gắn NFR)", "C1: 0 lần chạy thừa ở T1–T4, là các kịch bản trong hướng dẫn của GVHD (T5–T8 thêm vào và báo cáo riêng từng cái). C2: 0 lần thả sớm, 100 % đúng trình tự (hướng dẫn 5.2.2). C3 (đề xuất): tỷ lệ nhận ≥ 0.99 khi bình thường, khoảng cách ≤ 2 s, mọi lần mất đều phục hồi. C4: N4 và không giao dịch nào ghi hai lần (hướng dẫn 5.2.4). C5: N5, khoá sau 5 PIN sai, 100 % token dùng lại bị từ chối."],
    ["Đe doạ tính hợp lệ và cách giảm", "Cơ cấu chấp hành mô phỏng: thêm hồ sơ thực địa CAB-TU01. Ở E2 backend được thay bằng relay: phần điều phối Java có unit test riêng. Broker chạy trong tiến trình thay cho Mosquitto, mạng loopback: số độ trễ chỉ mô tả phần mềm. Kết quả lần chạy đầu trên H2 (giữ ở `results/h2`) khác hẳn PostgreSQL và không dùng. Người viết các bản sửa cũng là người viết phép thử, và chúng được merge khi chưa có người thứ hai duyệt."],
], [3.6, 12.3], bold_first=True)
w.h3("4.6 Phương pháp thu thập dữ liệu")
w.para("Mỗi thí nghiệm ghi một dòng CSV cho mỗi lần chạy và một manifest gồm commit của repo sản phẩm, phiên bản thư viện và trình thông dịch, mã băm của mọi script; `run_all.sh` chạy lại tất cả. Ở E1–E5 mọi mốc thời gian đến từ một máy nên không cần đồng bộ đồng hồ. "
       "Hồ sơ thực địa lấy thời gian từ log máy chủ (một đồng hồ, độ phân giải 10 ms); chỉ thời điểm servo mở đến từ máy tính trên drone, đồng bộ NTP, nên khoảng cách giữa nắp và servo được nêu kèm lưu ý đó, còn thứ tự sự kiện chỉ kiểm trên đồng hồ máy chủ. Với chuyến giao ngày 04/12/2026, mốc thời gian mà tủ và drone ghi trong tin của chúng "
       "cũng được dùng; độ trễ từ thiết bị tới máy chủ gồm cả độ lệch giữa hai đồng hồ.")

# ================================================================ 5
w = writer(H["6"], w)
w.h3("5.1 Giới thiệu")
w.para("Các thí nghiệm đánh giá giải pháp ở mục 4.4 theo thiết kế ở mục 4.5; cách dựng mô tả trong từng phần. Thay đổi so với thiết kế: thêm hồ sơ thực địa vào E2; thêm phương án chỉ mục duy nhất vào E4 sau khi lần chạy đầu cho thấy trùng; thêm E5c sau khi đối chiếu với kiểm thử nghiệm thu ngày 25/11 thấy bản giả dùng trong E5b che mất đường đi bị lỗi của sản phẩm; "
       "chạy lại E4 và E5b trên PostgreSQL 16; viết bản sửa cho mọi lỗ hổng tìm thấy và, sau khi chúng lên production ngày 30/11/2026, chạy lại E1, E4 và E5a–E5c trên sản phẩm và thêm E5d (dò mã ở kiosk, nơi mã không gắn với ô).", after=3)
w.para("Kết quả trình bày trước, diễn giải sau. Số đếm ghi đúng như quan sát; với 30 lần chạy, _0 trên 30_ vẫn cho phép tỷ lệ thật tới khoảng 11 % (cận trên Wilson 95 %), với 100 lần là khoảng 4 %.")
w.h3("5.2 Các thí nghiệm")

# ---- C1
w.h4("5.2.1 Lệnh tủ bị lặp (C1)")
w.para("**A. Vấn đề.** Lệnh nắp có thể đến hai lần, đến trễ, hoặc đến khi nắp đã mở; động cơ không được chạy lại. **B. Nguyên nhân gốc.** Đường truyền ít nhất một lần và ứng dụng gửi lại (xác nhận trong code và unit test); tác động lên động cơ của từng đường là giả thuyết cho tới thí nghiệm này. "
       "**C. Giải pháp.** Kiểm danh tính, hạn lệnh và trạng thái ngay tại tủ. **D. Hiện thực.** Mục 4.4, mã giả.", after=3)
w.para("**E. Cách dựng.** `LockerService` và `LidController` của sản phẩm chạy trên chân giả ghi lại mọi xung bước; một client đóng vai backend gửi lệnh QoS 1 qua broker. Một lần chạy động cơ là một chuyển động có ít nhất một xung. Mỗi ô của Bảng 13 có 30 lần chạy.", keep=True)
E1 = S["e1"]
names = {"FULL": "Sản phẩm", "NO_ID": "Bỏ mã lệnh", "NO_POSITION": "Bỏ vị trí", "NO_EXPIRY": "Bỏ hạn lệnh", "NONE": "Không chặn", "FIXED": "Sau khi sửa"}
expect = {"T1": "1 lần chạy", "T2": "1", "T3": "0 (từ chối)", "T4": "1 (chỉ lần đầu)", "T5": "1", "T6": "1", "T7": "1", "T8": "1 xung relay"}
rows = []
for sc, v in E1.items():
    row = [vn(sc), expect[sc[:2]]]
    for k in names:
        row.append(f"{v[k]['runs_with_extra']}/{v[k]['runs']}" if k in v else "–")
    rows.append(row)


def e1_shade(ri, ci, v):
    if ci < 2 or v == "–":
        return None
    return OK if v.startswith("0/") else BAD


w.table("E1 – số lượt có ít nhất một lần chạy thừa (30 lượt mỗi ô)", ["Kịch bản", "Mong đợi mỗi lượt"] + list(names.values()), rows,
        [4.8, 2.2, 1.5, 1.6, 1.8, 1.7, 1.5, 1.7], size=8.5, shade=e1_shade, center=(1, 2, 3, 4, 5, 6, 7))
f1, f6, f8 = E1["T1 one valid command"]["FIXED"], E1["T6 resent after restart, position lost"]["FIXED"], E1["T8 customer door, same ID 5 times"]["FIXED"]
t1, t2, t3, t8 = E1["T1 one valid command"]["FULL"], E1["T2 same command ID sent 5 times"]["FULL"], E1["T3 expired command"]["FULL"], E1["T8 customer door, same ID 5 times"]["FULL"]
t6, t7 = E1["T6 resent after restart, position lost"]["FULL"], E1["T7 as T6 but command expired"]["FULL"]
core = S["e1_core"]
w.para(f"**F. Kết quả.** Ở bốn kịch bản T1–T4 của hướng dẫn, sản phẩm nhận {sum(E1[k]['FULL']['received'] for k in E1 if k[:2] in ('T1', 'T2', 'T3', 'T4'))} lệnh và có {core['FULL']['runs_with_extra']} lần chạy thừa trong {core['FULL']['runs']} lượt; không có lớp chặn nào thì {core['NONE']['runs_with_extra']} trên {core['NONE']['runs']} lượt bị thừa. "
       f"Trong các kịch bản thêm, T5 ({E1['T5 resent after restart, position kept']['FULL']['runs_with_extra']}/30) và T7 ({t7['runs_with_extra']}/30) không có, T6 ({t6['runs_with_extra']}/{t6['runs']}) và T8 ({t8['runs_with_extra']}/{t8['runs']}) thất bại. "
       f"Câu trả lời cho một lệnh đơn đến sau {t1['p50_ms']} ms (trung vị; P95 {t1['p95_ms']} ms, có chương trình khác chạy trên laptop), câu từ chối lệnh quá hạn sau {t3['p50_ms']} ms (P95 {t3['p95_ms']} ms); ở T2 câu trả lời cuối phải đợi nắp chạy ({t2['p50_ms']} ms trên ray thu nhỏ). "
       f"Sau khi sửa, T6 lỗi {f6['runs_with_extra']}/{f6['runs']} và T8 lỗi {f8['runs_with_extra']}/{f8['runs']} lượt; các kịch bản khác giữ {sum(E1[k]['FIXED']['runs_with_extra'] for k in E1 if k[:2] not in ('T6', 'T8'))}, và câu trả lời cho một lệnh đơn mất {f1['p50_ms']} ms (trung vị, P95 {f1['p95_ms']} ms) vì lệnh được ghi ra đĩa trước.")
w.para("**G. Phân tích.** Tiêu chí (T1–T4) đạt. Việc bỏ từng lớp cho thấy mỗi lớp làm gì: bỏ kiểm vị trí thì T4 và T5 lỗi, bỏ hạn lệnh thì T3 và T7 lỗi; chỉ bỏ mã lệnh thì không kịch bản nào lỗi vì kiểm vị trí che đi, còn T2 khi bỏ kiểm vị trí vẫn đạt nhờ mã lệnh. Hai lớp hỗ trợ nhau. Còn hai giới hạn. "
       "_T6_: sau khởi động lại **và** mất vị trí, động cơ chạy thêm một lần nếu lệnh còn hạn; hạn lệnh chặn khoảng này (T7). _T8_: cửa ô khách không kiểm mã lệnh nên năm bản cho năm xung relay; khoá chỉ nhả thêm lần nữa, nhưng hành vi nên thống nhất. "
       "Cả hai hết khi bộ nhớ sống qua khởi động lại, đã thêm vào sản phẩm ngày 30/11/2026; giá phải trả là hai lần ghi file mỗi lệnh và, ở T6, một đơn phải do kỹ thuật viên xử lý thay vì tự thử lại.")

# ---- C2
w.h4("5.2.2 Đồng bộ mở nắp và thả kiện (C2)")
E2, T = S["e2"], S["e2_total"]
w.para("**A. Vấn đề.** Chỉ được thả kiện khi nắp đã mở. **B. Nguyên nhân gốc.** Trước 04/11 tủ có thể trả lời thành công mà không chạy; xác nhận bằng log và bằng mắt ngày 28/10 (không có `lidConfirmation`, nắp đứng yên), suy ra từ thời gian với các phiên 24/10. "
       "**C. Giải pháp.** Chỉ thả sau kết quả có xác nhận phần cứng, qua kênh có chữ ký, nhiều nhất một lần. **D. Hiện thực.** Mục 4.4, Hình 4.", after=3)
w.para("**E. Cách dựng.** Code tủ, `DeliveryTracker`, `ServoReleaser` và client MQTT có chữ ký của drone là của sản phẩm; backend Java được thay bằng relay theo đúng hợp đồng. Vòng lặp của drone chạy mỗi 1 s như sản phẩm. Trên mỗi lượt, thời điểm thả của thiết kế hẹn giờ (1.2 × hành trình danh nghĩa sau lệnh) cũng được đánh giá.", keep=True)
rows = []
for sc, v in E2.items():
    rows.append([vn(sc), f"{v['expected']}", f"{v['releases']}", f"{v['premature']}", f"{v['correct']}/{v['runs']}", f"{v['timer_premature']}/{v['runs']}",
                 "–" if v["gap_p50"] is None else f"{v['gap_min']} / {v['gap_p50']} / {v['gap_max']}", f"{v['motor_activations']}/{v['open_commands']}"])
w.table("E2 – hành vi thả (30 lượt mỗi kịch bản)", ["Kịch bản", "Số lần thả mong đợi", "Số lần thả", "Thả sớm", "Đúng trình tự", "Hẹn giờ sẽ thả sớm", "Mở hết → servo, s (nhỏ nhất / trung vị / lớn nhất)", "Chạy động cơ / lệnh mở"],
        rows, [3.9, 1.6, 1.5, 1.6, 1.5, 1.9, 2.9, 2.1], size=8.5, center=(1, 2, 3, 4, 5, 6, 7))
w.figure(FIG / "fig6-e2-gap.png", "E2 – thời gian từ lúc nắp mở hết tới lúc servo mở", 13.2)
fs = F["opened_to_servo_s"]
w.para(f"**F. Kết quả.** {T['premature']} lần thả sớm trong {T['runs']} lượt; đúng trình tự {T['correct']}/{T['runs']}. Thiết kế hẹn giờ sẽ thả sớm ở {T['timer_premature']}/{T['runs']} lượt: mọi lượt có nắp chậm (S2, S7) hoặc nắp dừng (S3), và {E2['S1 normal opening']['timer_premature'] + E2['S5 backend update delayed 2 s']['timer_premature']} lượt ở tốc độ bình thường vì thời gian chạy thay đổi. "
       f"Ở S4 lệnh gửi lại không làm động cơ chạy nữa. _Hồ sơ thực địa_ (Hình 7): từ 04/11 đến 29/11/2026 CAB-TU01 hoàn tất {F['from_2026_11_04_completed']} trên {F['from_2026_11_04']} phiên nắp, tất cả có xác nhận STEP_COUNT và đúng trình tự theo đồng hồ máy chủ; ở {F['servo_sessions']} phiên, servo thật thả kiện sau khi nắp được báo mở {fs['min']}–{fs['max']} s (trung vị {fs['median']} s). "
       f"Ở tốc độ cuối, chạy hết 36 vòng mất {F['full_travel_at_final_speed']['median_s']} s từ yêu cầu tới xác nhận (n = {F['full_travel_at_final_speed']['n']}, {F['full_travel_at_final_speed']['min_s']}–{F['full_travel_at_final_speed']['max_s']} s); {F['already_open_answers']} phiên (04/11, thử nắp không có kiện) được trả lời ngay vì vị trí ghi nhận đã là mở, dù ở hai phiên chuyển động cuối trong nhật ký là đóng hết, "
       f"nên nắp đã bị di chuyển ngoài nhật ký này hoặc bản ghi sai; và {F['from_2026_11_04'] - F['full_travel_at_final_speed']['n'] - F['already_open_answers']} phiên dùng tốc độ thử khác hoặc chạy một phần.")
w.figure(FIG / "fig10-field.png", "Hồ sơ thực địa – các phiên nắp của CAB-TU01", 13.4)
c2s, dd, st_ = FL["cabinet_to_server_s"], FL["drone_to_server_s"], FL["simulated_stages"]
cs = next(c for c in FL["cabinet_sessions"] if c["order_mode"] == "DEMO") if len(FL["cabinet_sessions"]) == 1 else None
assert cs, "câu ở 5.4 và 6.3 giả định mọi phiên tại tủ đều thuộc đơn trình diễn"
FD = f"{FL['date'][8:10]}/{FL['date'][5:7]}/{FL['date'][:4]}"
w.para(f"_Chuyến giao ngày {FD}_ (Bảng 15): trên production, đơn #{FL['order_id']} đưa một kiện {FL['parcel_g']} g bằng drone {FL['drone']} tới CAB-TU01. "
       f"Camera của drone thấy mã #1 ở khoảng cách {FL['marker']['distance_m']:.2f} m và máy chủ gửi lệnh mở {FL['marker_to_open_command_s']} s sau đó. Tủ nhận lệnh {FL['command_to_accepted_device_s']} s sau khi lệnh được gửi và "
       f"báo nắp mở hết {FL['lid_open_travel_device_s']} s sau đó ({FL['revolutions']:.0f} vòng, {FL['confirmation']}), nhưng hai tin trả lời này chỉ tới máy chủ {c2s['LID_OPEN_ACCEPTED']:.1f} s và {c2s['LID_OPENED']:.1f} s sau khi tủ gửi, "
       f"trong lúc máy chủ gửi lại lệnh {FL['open_commands'] - 1} lần. Máy chủ ra lệnh thả khi ghi nhận nắp mở, và servo mở {FL['server_open_to_servo_s']} s sau bản ghi đó "
       f"({FL['release_order_to_servo_s']} s sau lệnh thả), nằm trong khoảng của các phiên servo trước; theo đồng hồ của tủ, lúc đó nắp đã mở được {FL['device_open_to_servo_s']:.1f} s. "
       f"Kiện được thả sau khi nắp mở trên cả hai đồng hồ, {FL['marker_to_servo_s']:.1f} s sau khi thấy mã. Tin từ drone tới máy chủ "
       f"{dd['min']}–{dd['max']} s sau mốc thời gian của nó (trung vị {dd['median']} s, n = {dd['n']}). Đơn này là đơn trình diễn (DEMO): các chặng từ phóng tới tiếp cận do bộ mô phỏng của máy chủ đẩy "
       f"{st_[0]['after_launch_s']:.0f}–{st_[-1]['after_launch_s']:.0f} s sau lệnh phóng, không phải do drone, và không điểm nào trong {FL['track_points']} điểm đường bay của đơn đến từ drone (mục 5.2.3).", keep=True)
fl_label = {
    "launch": "Lệnh phóng",
    "simulated stages": "Chặng rời trạm / đang bay / tiếp cận, mô phỏng (+" + " / +".join(f"{s['after_launch_s']:.1f}" for s in st_) + " s)",
    "marker": f"Thấy mã #1 ({FL['marker']['distance_m']:.2f} m, {FL['marker']['stable_frames']} khung ổn định)",
    "open command": f"Lệnh mở nắp (lần đầu trong {FL['open_commands']})",
    "cabinet accepted": "Tủ nhận lệnh, nắp đang chạy",
    "lid fully open": f"Nắp mở hết ({FL['revolutions']:.0f} vòng, {FL['confirmation']})",
    "release ordered": "Lệnh thả",
    "servo opened": "Servo mở (thời điểm gửi kèm tin hoàn tất)",
    "close command": f"Lệnh đóng nắp (lần đầu trong {FL['close_commands']})",
    "lid closed": "Nắp đóng",
    "box opened for the receiver": "Mở ô cho người nhận",
}
fl_by = {"server": "Máy chủ", "server simulator": "Bộ mô phỏng của máy chủ", "drone": "Drone", "cabinet": "Tủ"}
w.table(f"Chuyến giao thực địa ngày {FD} (đơn #{FL['order_id']}): dòng thời gian theo đồng hồ máy chủ và đồng hồ thiết bị (UTC+7)",
        ["Bước", "Bên ghi", "Giờ thiết bị", "Giờ máy chủ", "Thiết bị → máy chủ, s"],
        [[fl_label[r["step"]], fl_by[r["recorded_by"]], r["device"] or "–", r["server"], "–" if r["delay_s"] is None else f"{r['delay_s']:.2f}"] for r in FL["timeline"]],
        [6.4, 2.4, 2.4, 2.4, 2.4], size=8.5, center=(2, 3, 4),
        shade=lambda ri, ci, v: MID if ci == 4 and v != "–" and float(v) > 10 else None)
w.para(f"**G. Phân tích.** Tiêu chí đạt trong phòng thí nghiệm và trong hồ sơ thực địa. Đợi xác nhận tốn tối đa khoảng một chu kỳ vòng lặp (1 s) cộng thời gian tin khi bình thường, nhỏ so với 21 s hành trình; mất kết quả (S4) hoặc backend chậm (S5) làm việc thả trễ đi nhưng không bao giờ sớm lên. Sáu phiên trước 04/11 cho thấy vì sao cần xác nhận: "
       f"{F['before_opened_without_confirmation']} phiên báo nắp mở trong dưới 0.8 s và {F['before_2026_11_04']['LID_OPEN_FAILED']} phiên thất bại. Vì backend nay bỏ kết quả không có xác nhận nên báo cáo như vậy không còn thả kiện ({UNIT['DroneLockerCommunicationServiceTest']} unit test của phần điều phối đều đạt). Giới hạn còn lại: "
       f"**STEP_COUNT chứng minh động cơ đã được ra lệnh, không chứng minh nắp đã chạy**; nắp bị kẹt hoặc động cơ trượt bước vẫn bị báo là mở cho tới khi nối công tắc hành trình. Chuyến giao ngày {FD} là một trường hợp S5 ngoài thực địa: tin trả lời của tủ tới trễ khoảng "
       f"{c2s['LID_OPENED']:.0f} s, làm việc thả trễ đúng chừng đó và không làm nó sớm lên; nguyên nhân tin tới trễ không được ghi lại.")

# ---- C3
w.h4("5.2.3 Tích hợp telemetry của drone (C3)")
N, R3 = S["e3"], S["e3_recovery"]
w.para("**A. Vấn đề.** Vị trí và pin phải lên đám mây kịp thời và không được trông như dữ liệu hiện tại khi đã cũ. **B. Nguyên nhân gốc.** Ba liên kết hỏng độc lập (autopilot–Pi, Pi–broker, broker–đám mây); là giả thuyết được thử ở đây. **C. Giải pháp.** Cầu nối chỉ đọc, QoS 0, không dồn tin, mỗi tin mang tuổi và cờ cũ, tự nối lại. **D. Hiện thực.** Mục 4.4.", after=3)
w.para("**E. Cách dựng.** `drone-iot/main.py` chạy nguyên vẹn như tiến trình con; autopilot giả gửi MAVLink 2 qua UDP; subscriber trên cùng đồng hồ nhận tin; ở N2 một proxy TCP thêm 50–300 ms mỗi gói mỗi chiều và cắt kết nối mỗi 20–40 s.", keep=True)
rows = [[vn(k), v["produced"], v["received"], f"{float(v['delivery_ratio']) * 100:.1f} %", v["lat_mean_ms"], v["lat_p95_ms"], v["interval_mean_s"], v["interval_max_s"]] for k, v in N.items()]
w.table("E3 – nhận telemetry", ["Kịch bản", "Đã tạo", "Nhận", "Tỷ lệ nhận", "Trễ trung bình, ms", "Trễ P95, ms", "Khoảng cách trung bình, s", "Khoảng cách lớn nhất, s"], rows,
        [3.2, 1.5, 1.5, 1.8, 1.9, 1.9, 2.1, 2.1], center=(1, 2, 3, 4, 5, 6, 7))
rows = [[vn(k), v["events"], v["recovered"], v["min"], v["p50"], v["max"]] for k, v in R3.items()]
w.table("E3 – thời gian phát hiện và phục hồi", ["Sự kiện", "Số lần", "Phục hồi", "Nhỏ nhất, s", "Trung vị, s", "Lớn nhất, s"], rows, [5.2, 1.8, 2.0, 1.8, 1.9, 1.8], center=(1, 2, 3, 4, 5))
w.figure(FIG / "fig7-e3-recovery.png", "E3 – thời gian phát hiện và phục hồi", 13.0)
n1, n2 = N["N1 normal"], N["N2 unstable network"]
w.para(f"**F. Kết quả.** Bình thường: nhận {n1['received']} trên {n1['produced']} tin, trễ trung bình {n1['lat_mean_ms']} ms, P95 {n1['lat_p95_ms']} ms, khoảng cách {n1['interval_mean_s']} s. Mạng chập chờn: tỷ lệ nhận {float(n2['delivery_ratio']) * 100:.1f} %, trễ P95 {n2['lat_p95_ms']} ms. "
       f"Cả {sum(v['events'] for v in R3.values())} sự kiện đều phục hồi; lâu nhất {max(v['max'] for v in R3.values())} s.")
w.para("**G. Phân tích.** Tiêu chí đạt trong điều kiện đã thử. Chỉ mất tin trong lúc không có kết nối vì tin không được dồn lại: sau khi mất mạng, người vận hành thấy vị trí mới thay vì hàng đợi cũ. Khoảng cách khoảng 1 s ngắn hơn mức 3–5 s trong đăng ký ban đầu. Mất autopilot được phát hiện bằng quy tắc nhịp tim 5 s, và giá trị cuối được đánh dấu cũ thay vì lặp lại như hiện tại. "
       "Các số này không có sóng vô tuyến, bắt tay TLS hay broker thật.")
ta = FL["track_all"][0]
w.para(f"_Hồ sơ thực địa._ Trong chuyến giao ngày {FD} (Bảng 15), tin sự kiện của drone tới máy chủ {dd['min']}–{dd['max']} s sau mốc thời gian của nó (trung vị {dd['median']} s, n = {dd['n']}, "
       f"hai đồng hồ đồng bộ NTP). Không có telemetry vị trí nào của chuyến đó được lưu: đơn là đơn trình diễn, với loại đơn này máy chủ đẩy các chặng bay bằng bộ mô phỏng và không ghi telemetry của drone, "
       f"và cả {FL['track_points']} điểm đường bay của đơn đều do bộ mô phỏng tạo. Trong toàn bộ cơ sở dữ liệu production, {FL['track_all_from_drone']} trên {sum(t['n'] for t in FL['track_all'])} điểm đường bay đã lưu "
       f"({ta['orders']} đơn, {ta['first'][8:10]}/{ta['first'][5:7]} đến {ta['last'][8:10]}/{ta['last'][5:7]}/{ta['last'][:4]}) đến từ drone. Vì vậy tỷ lệ nhận, độ trễ và thời gian phục hồi của telemetry qua mạng di động **không được đo trong nghiên cứu này** (mục 6.3); "
       f"chúng cần một đơn không phải đơn trình diễn.")

# ---- C4
w.h4("5.2.4 Webhook thanh toán bị lặp (C4)")
A, U, X = S["e4"]["as built"], S["e4"]["unique index"], S["e4"]["after the fix"]
w.para("**A. Vấn đề.** Một lần chuyển khoản phải được ghi một lần, dù được báo bao nhiêu lần. **B. Nguyên nhân gốc.** Nhà cung cấp có ghi việc gửi lại; việc tra và ghi không nguyên tử là giả thuyết, được W3 và W4 xác nhận. **C. Giải pháp.** Tra mã giao dịch ngân hàng; các phương án có chỉ mục duy nhất và xử lý tuần tự. **D. Hiện thực.** Mục 4.4.", after=3)
w.para("**E. Cách dựng.** `PaymentService`, `SepayService` và repository JPA thật chạy trên PostgreSQL 16; order-service và RabbitMQ được thay bằng bản giả; đếm sự kiện hoàn tất. “Cùng lúc” là năm luồng được thả bởi một chốt. Phương án thứ nhất chỉ thêm chỉ mục duy nhất trên `reference_transaction_id`, phương án thứ hai là sản phẩm sau khi sửa (không có chỉ mục đó).", keep=True)
rows = []
for sc, v in sorted(A.items()):
    u, x = U[sc], X[sc]
    rows.append([vn(sc), v["requests"], v["expected"]] + [f"{k['runs_dup_records']}/{k['runs']}" for k in (v, u, x)] + [f"{k['runs_dup_events']}/{k['runs']}" for k in (v, u, x)] + [x["errors"] if sc[:2] in ("W6", "W7") else f"{v['errors']} / {u['errors']} / {x['errors']}"])


def e4_shade(ri, ci, v):
    if ci not in (3, 4, 5, 6, 7, 8):
        return None
    return OK if str(v).startswith("0/") else BAD


w.table("E4 – xử lý webhook trên PostgreSQL 16: số lượt bị trùng (hiện tại, có chỉ mục duy nhất, sau khi sửa)", ["Kịch bản", "Yêu cầu", "Giao dịch", "Tiền, hiện tại", "Tiền, chỉ mục", "Tiền, sau sửa", "Sự kiện, hiện tại", "Sự kiện, chỉ mục", "Sự kiện, sau sửa", "Trả lời lỗi"],
        rows, [4.3, 1.4, 1.4, 1.3, 1.3, 1.3, 1.4, 1.4, 1.4, 1.9], size=8, shade=e4_shade, center=(1, 2, 3, 4, 5, 6, 7, 8, 9))
w.figure(FIG / "fig8-e4-duplicates.png", "E4 – webhook phát lại bị ghi hơn một lần", 14.2)
w3, w4 = A["W3 same webhook 5 times at once (record exists)"], A["W4 same webhook 5 times at once (no record yet)"]
u3, u4 = U["W3 same webhook 5 times at once (record exists)"], U["W4 same webhook 5 times at once (no record yet)"]
x3, x4 = X["W3 same webhook 5 times at once (record exists)"], X["W4 same webhook 5 times at once (no record yet)"]
w.para(f"**F. Kết quả.** Phát lại lần lượt, gửi lại sau khi dịch vụ khởi động lại và 100 lần phát lại một webhook (N4) đều cho 0 trùng ở mọi phương án; sai khoá và không có mã đơn thì không ghi gì; hai lần chuyển khác nhau cho một đơn đều được ghi, đúng yêu cầu. "
       f"Các bản **cùng lúc** ở code hiện tại: khi đã có bản ghi thanh toán (W3), tiền bị ghi hai lần ở {w3['runs_dup_records']}/30 lượt và sự kiện hoàn tất gửi hơn một lần ở {w3['runs_dup_events']}/30; khi chưa có (W4) là {w4['runs_dup_records']}/30 và {w4['runs_dup_events']}/30, nhưng {w4['errors']} trên {w4['requests']} yêu cầu kết thúc bằng lỗi. "
       f"Với chỉ mục duy nhất, không lượt nào ghi tiền hai lần ({u3['runs_dup_records']}/30 và {u4['runs_dup_records']}/30) và sự kiện vẫn lặp ở {u3['runs_dup_events']}/30 và {u4['runs_dup_events']}/30 lượt. Sau khi sửa, tiền là {x3['runs_dup_records'] + x4['runs_dup_records']}/60 và sự kiện là {x3['runs_dup_events'] + x4['runs_dup_events']}/60, có {x3['errors'] + x4['errors']} trả lời lỗi. "
       f"Số đếm của các lượt cùng lúc phụ thuộc thời điểm luồng. Trên production, tới 30/11/2026 có 29 giao dịch ngân hàng SePay (không tính thanh toán giả lập và dữ liệu demo), không giao dịch nào ghi hai lần.")
w.para("**G. Phân tích.** N4 như đã viết (phát lại) đạt; tiêu chí mạnh hơn “không giao dịch nào ghi hai lần” **không đạt khi đến cùng lúc**. Nguyên nhân: tra và ghi là hai bước riêng ở mức cô lập READ COMMITTED, đúng kiểu tranh chấp của cách kiểm-rồi-ghi. "
       "Triệu chứng thường gặp là sự kiện lặp, vì mọi bản cùng cập nhật một dòng và mỗi bản gửi sự kiện trước commit; bản ghi trùng cần một bản đến sau thấy bản đầu đã hoàn tất và tưởng đó là lần chuyển thứ hai. "
       "Chỉ mục duy nhất bỏ được bản ghi trùng nhưng không bỏ được sự kiện lặp, và các bản thua nhận lỗi. Xử lý lần lượt các bản của cùng một giao dịch ngân hàng bỏ được cả ba mà không có lỗi, nên nhà cung cấp không phải gửi lại; đây là bản đang chạy trong sản phẩm. "
       "Lần chạy đầu trên H2 cho bản ghi trùng ở 38 trên 60 lượt: CSDL khác cho kết quả khác, và tranh chấp phải đo trên đúng CSDL của sản phẩm.")

# ---- C5
w.h4("5.2.5 Bảo mật mở ô (C5)")
B, Q, BF, QF = S["e5a"], S["e5b"], S["e5a_fixed"], S["e5b_fixed"]
w.para("**A. Vấn đề.** Chỉ người có quyền được mở ô. **B. Nguyên nhân gốc.** PIN 6 chữ số có thể bị dò; tin vô tuyến có thể bị ghi và phát lại (phân tích thiết kế). **C. Giải pháp.** Khoá sau năm mã sai; token ký, sống ngắn, dùng một lần. **D. Hiện thực.** Mục 4.4.", after=3)
w.para("**E. Cách dựng.** Bộ kiểm của tủ kiểm token ký bằng khoá Ed25519 dùng tạm (100 lượt mỗi kịch bản); `IotService.verifyAccess` chạy với PostgreSQL 16 (100 ô mỗi kịch bản, giới hạn 5, khoá 15 phút). Ở E5b việc tra đơn là bản giả ném lỗi 404 trần; ở E5c là Feign client thật của sản phẩm có bộ ngắt mạch, được trả lời bởi máy chủ HTTP trả 400 như order-service. E5d gửi mã sai như kiosk (chỉ có mã) qua cùng client và đếm số mã tới được order-service. E5b–E5d được chạy lại trên sản phẩm sau khi sửa (backend `cd68147`).", keep=True)
rows = [[vn(k), v["attempts"], v["allowed"], v["opened"], v["unauthorised"], BF[k]["unauthorised"], ", ".join(c for c in v["codes"] if c != "ACCEPTED") or "–"] for k, v in B.items()]
w.table("E5a – token mở bằng Bluetooth", ["Kịch bản", "Số lượt", "Cho phép", "Đã mở, hiện tại", "Trái phép, hiện tại", "Trái phép, bản sửa", "Mã từ chối"], rows, [5.0, 1.5, 1.5, 1.6, 1.8, 1.8, 3.2], size=8.5,
        shade=lambda ri, ci, v: (OK if v == 0 else BAD) if ci in (4, 5) else None, center=(1, 2, 3, 4, 5))
rows = [[vn(k), v["attempts"], f"{v['accepted']} / {v['allowed']}", f"{v['runs_locked']}/{v['runs']}", f"{QF[k]['runs_locked']}/{QF[k]['runs']}", f"{v['tried_min']} / {v['tried_mean']} / {v['tried_max']}",
         f"{QF[k]['tried_min']} / {QF[k]['tried_mean']} / {QF[k]['tried_max']}", v["errors"]] for k, v in Q.items()]
w.table("E5b – quy tắc PIN trên PostgreSQL 16 (tra đơn bằng bản giả; bản sửa 30/11/2026)", ["Kịch bản", "Số lượt", "Đã mở / cho phép", "Ô bị khoá, hiện tại", "Ô bị khoá, sau khi sửa", "Mã sai đã thử, hiện tại (nhỏ / trung bình / lớn)", "Mã sai đã thử, sau khi sửa", "Lỗi CSDL, hiện tại"], rows,
        [4.4, 1.4, 1.8, 1.6, 1.6, 2.3, 1.8, 1.5], size=8.5, center=(1, 2, 3, 4, 5, 6, 7))
C = S["e5c"]
label_c = {"circuit breaker on (product)": "Bật bộ ngắt mạch (cài đặt sản phẩm)", "circuit breaker off (control)": "Tắt bộ ngắt mạch (đối chứng)", "product fix": "Sau bản sửa trong sản phẩm, bật bộ ngắt mạch"}
w.table("E5c – bảy mã sai lần lượt qua client thật của sản phẩm (100 ô)", ["Phương án", "Mã sai", "Đã đếm", "Ô bị khoá", "Mã đúng sau đó vẫn mở"],
        [[label_c[k], v["wrong_codes"], v["counted"], f"{v['locked']}/{v['runs']}", f"{v['right_after']}/{v['runs']}"] for k, v in C.items()],
        [6.0, 2.3, 2.3, 2.4, 3.2], size=8.5, center=(1, 2, 3, 4), shade=lambda ri, ci, v: (BAD if v.startswith("0/") else OK) if ci == 3 else None)
on = C["circuit breaker on (product)"]
off = C["circuit breaker off (control)"]
fx = C["product fix"]
D0, D1 = S["e5d"], S["e5d_fixed"]
fmt_c = lambda v: str(v["checked_min"]) if v["checked_min"] == v["checked_max"] else f"{v['checked_min']}–{v['checked_max']}"
label_d = {"K1 kiosk 20 wrong codes in a row": "K1 kiosk 20 mã sai liên tiếp", "K2 another box number after each code": "K2 đổi số ô sau mỗi mã", "K3 20 wrong codes at the same time": "K3 20 mã sai cùng lúc"}
w.table("E5d – mã sai gửi như kiosk (chỉ có mã) qua client thật của sản phẩm, 100 lượt mỗi kịch bản (bản sửa 30/11/2026)", ["Kịch bản", "Mã mỗi lượt", "Mã được tra, trước khi sửa", "Nơi gọi bị chặn, trước", "Mã được tra, sau khi sửa", "Nơi gọi bị chặn, sau", "Nơi khác vẫn được phục vụ, sau"],
        [[label_d[k], v["sent"], fmt_c(v), f"{v['stopped']}/{v['runs']}", fmt_c(D1[k]), f"{D1[k]['stopped']}/{D1[k]['runs']}", f"{D1[k]['other_served']}/{D1[k]['runs']}"] for k, v in D0.items()],
        [4.6, 1.5, 2.0, 1.9, 2.0, 1.9, 2.0], size=8.5, center=(1, 2, 3, 4, 5, 6), shade=lambda ri, ci, v: (OK if str(v).startswith("100/") else BAD) if ci in (3, 5) else None)
d1_stop, d1_other = sum(v["stopped"] for v in D1.values()), sum(v["other_served"] for v in D1.values())
q6, b12 = QF["P6 twenty wrong PINs at the same instant"], BF["A12 reused after restart, in lifetime"]
a12 = B["A12 reused after restart, in lifetime"]
p6 = Q["P6 twenty wrong PINs at the same instant"]
tot_b = {k: sum(v[k] for s, v in B.items() if not s.startswith("A12")) for k in ("attempts", "unauthorised")}
w.para(f"**F. Kết quả.** _Token:_ {tot_b['unauthorised']} lần mở trái phép trong {tot_b['attempts']} lượt của A1–A11 và A13, gồm cả 20 lượt đưa cùng một token cùng lúc. A12: sau khởi động lại khi token còn hạn, token được nhận lại ở {a12['unauthorised']}/{a12['runs']} lượt với code hiện tại và {b12['unauthorised']}/{b12['runs']} sau khi sửa; "
       f"khi đó kiểm một token hợp lệ mất {BF['A1 valid token']['p50_ms']} ms thay vì {B['A1 valid token']['p50_ms']} ms (trung vị, đĩa laptop). "
       f"_Riêng quy tắc PIN (E5b):_ khi lần lượt, 5 mã sai khoá ô ở {Q['P2 five wrong PINs']['runs_locked']}/100 lượt, mã đúng bị từ chối trong lúc khoá ({Q['P3 correct PIN during the lockout']['accepted']} lần mở) và được nhận sau đó. Với 20 mã sai cùng lúc, code hiện tại khoá ô ở {p6['runs_locked']}/100 đợt: {p6['errors']} trên {p6['attempts']} lượt kết thúc bằng lỗi CSDL, "
       f"số còn lại được trả lời là sai, nên cả {p6['tried_max']} mã đều được thử; sau khi sửa, {q6['tried_mean']:.0f} mã được trả lời là sai, mã thứ năm khoá ô và {q6['runs_locked']}/100 đợt bị khoá, không có lỗi. "
       f"_Đường đi của sản phẩm (E5c):_ **không mã nào trong {on['wrong_codes']} mã sai được đếm và {on['locked']}/{on['runs']} ô bị khoá**; tắt bộ ngắt mạch là {off['locked']}/{off['runs']}, sau bản sửa trong sản phẩm là {fx['locked']}/{fx['runs']}. Không mã sai nào mở được ô ở bất kỳ phương án nào. "
       f"_Kiosk (E5d):_ trước khi sửa mọi mã đều được tra và không nơi gọi nào bị chặn; sau khi sửa mỗi lượt đúng năm mã tới order-service và nơi gọi bị chặn ở {d1_stop}/300 lượt, kể cả khi đổi số ô sau mỗi mã (K2) hay hai mươi mã đến cùng lúc (K3), còn nơi gọi khác vẫn được phục vụ ở {d1_other}/300. "
       f"_Hệ thống đã triển khai (30/11/2026):_ {PROD['wrong_codes']} mã bịa ở một tủ demo: {PROD['answered_wrong']} mã được trả lời là sai, mã thứ {PROD['stopped_at']} làm nơi gọi bị chặn 15 phút; gửi kèm header địa chỉ giả vẫn bị chặn ({PROD['forged_still_stopped']}/{PROD['forged_address_headers']}). "
       f"Kiểm thử nghiệm thu ngày 25/11/2026 trên hệ thống đã triển khai khớp với dòng sản phẩm: bảy mã sai, không khoá, và mã đúng mở được ô.")
w.para("**G. Phân tích.** N5 đạt với việc dùng lại token khi bộ điều khiển đang chạy. Khoá PIN **không đạt ở bản đầu**: bộ ngắt mạch bọc câu trả lời 4xx của order-service trong `NoFallbackAvailableException`; `isOrderLookupUnavailable` chỉ nhìn ngoại lệ ngoài cùng, coi mọi mã sai là sự cố, không đếm và trả lời hệ thống đang bận. "
       "Quy tắc tự nó đúng khi lần lượt (E5b) nhưng không bao giờ được chạm tới, và bộ đếm được đọc rồi ghi không có khoá. Bản sửa triển khai ngày 30/11/2026 tìm trong cả chuỗi nguyên nhân, đếm bằng một câu lệnh nguyên tử và thêm giới hạn theo nơi gọi, vì mã gõ ở kiosk không gắn với ô nào; nó đạt N5 ở mọi kịch bản PIN trong phòng thí nghiệm và trên hệ thống đã triển khai. "
       "Giới hạn của nó: các nơi gọi dùng chung một địa chỉ thì dùng chung năm lần thử; giới hạn được giữ trong bộ nhớ của một instance iot-service; kẻ tấn công có nhiều địa chỉ vẫn có năm lần thử cho mỗi địa chỉ mỗi 15 phút. Bản triển khai ngày 30/11/2026 còn từ chối cả mã đúng trong lúc chặn, nên ai gõ năm mã sai là chặn người khách tiếp theo ở kiosk đó 15 phút; từ 09/12/2026 (backend #184) mã vẫn được kiểm trong lúc chặn, từng mã một và đợi 20 giây sau mỗi mã sai, nên mã đúng mở được ô ngay, đổi lại mỗi địa chỉ có thể thử thêm tối đa ba mã mỗi phút trong lúc chặn (kiểm bằng unit test; E5d chưa đo lại). "
       "Lỗ hổng thứ hai, cũng đã sửa ngày 30/11/2026: token đã dùng được nhớ trong RAM nên khởi động lại trong 150 s (hạn 120 s cộng sai số đồng hồ 30 s) mở lại cửa sổ cho một token bị bắt; nay token được ghi ra đĩa trước khi mở ô. Phát hiện chỉ áp dụng cho các kịch bản đã thử; lớp vô tuyến chưa được khảo sát.")

# ---- 5.3
w.h3("5.3 Đánh giá hiệu năng tổng thể")
g = A["W9 100 replays of one webhook (N4)"]
L, AV = S["latency"], S["availability"]
w.table("Kết quả so với yêu cầu", ["Yêu cầu", "Mục tiêu (nguồn)", "Kết quả thực tế", "Đánh giá"], [
    ["Thời gian trả lời API", "P95 đọc ≤ 1 s ở 100 phiên (N1); đăng ký ban đầu: P95 < 300 ms", f"P95 {API['p95_ms']:.0f} ms, trung vị {API['p50_ms']:.0f} ms ({API['n']} GET lần lượt, một client qua Internet, {API['date']}); tải 100 phiên: không đo trong nghiên cứu này (6.3)", "Một phần: một client"],
    ["Độ trễ cập nhật thời gian thực", "P95 ≤ 2 s (N3)", f"Chỉ phía máy chủ: trung vị {L['status_to_notification']['p50_s'] * 1000:.0f} ms, P95 {L['status_to_notification']['p95_s'] * 1000:.0f} ms từ lúc đổi trạng thái tới bản ghi thông báo (n = {L['status_to_notification']['n']}, thực địa); chặng tới điện thoại: không đo trong nghiên cứu này (6.3)", "Một phần: phía máy chủ"],
    ["Khoảng cách telemetry", "3–5 s (đăng ký ban đầu)", f"Trung bình {n1['interval_mean_s']} s, lớn nhất {n1['interval_max_s']} s (phòng thí nghiệm)", "Đạt (phòng thí nghiệm)"],
    ["Độ sẵn sàng", "≥ 99 % mỗi tháng (N6); ban đầu: > 95 %", f"{AV['ok']} trên {AV['n']} lần thăm dò có trả lời, mỗi phút một lần ngày 30/11/2026; cả tháng: không đo trong nghiên cứu này (6.3)", "Một phần: mẫu ngắn"],
    ["Mở cửa sau PIN / nút Mở", "≤ 5 s ở 95 % của 50 lần (N2)", f"Chỉ chặng cuối: trung vị {L['relay_to_result']['p50_s']:.2f} s, P95 {L['relay_to_result']['p95_s']:.2f} s từ lúc relay chạy tới khi ghi kết quả (n = {L['relay_to_result']['n']}, thực địa); cả chuỗi từ lúc nhập mã tới khi ô mở: không đo trong nghiên cứu này (6.3)", "Một phần: chặng cuối"],
    ["Xác nhận lệnh nắp", "≤ 5 s (đề xuất)", f"Trung vị {F['request_to_accepted_s']['median']} s, P95 {F['request_to_accepted_s']['p95']} s (n = {F['request_to_accepted_s']['n']}, thực địa)", "Đạt (thực địa)"],
    ["Nắp mở hết", "Chưa thống nhất mục tiêu", f"Trung vị {F['full_travel_at_final_speed']['median_s']} s (n = {F['full_travel_at_final_speed']['n']}, thực địa)", "Ghi nhận"],
    ["Webhook lặp", "0 trên 100 lần phát lại (N4)", f"{g['dup_records']} trên 100; cùng lúc: tiền {w3['runs_dup_records'] + w4['runs_dup_records']}, sự kiện {w3['runs_dup_events'] + w4['runs_dup_events']} trên 60 lượt ở bản đầu; sau khi sửa: {x3['runs_dup_records'] + x4['runs_dup_records']} và {x3['runs_dup_events'] + x4['runs_dup_events']}", "Đạt (sau khi sửa)"],
    ["Lệnh nắp lặp", "Không chạy lặp (đề xuất)", f"{core['FULL']['runs_with_extra']} trên {core['FULL']['runs']} lượt (T1–T4); T6 và T8 sau khi sửa: {f6['runs_with_extra']}/30 và {f8['runs_with_extra']}/30", "Đạt (sau khi sửa)"],
    ["Khoá PIN", "Khoá sau 5 mã sai (N5)", f"Bản đầu {on['locked']}/{on['runs']} ô bị khoá qua client của sản phẩm; sau bản sửa ngày 30/11/2026 {fx['locked']}/{fx['runs']}, nơi gọi ở kiosk bị chặn sau 5 mã ở {d1_stop}/300 lượt; hệ thống đã triển khai: chặn ở mã thứ {PROD['stopped_at']}", "Đạt (sau khi sửa)"],
    ["Dùng lại token Bluetooth", "100 % bị từ chối (N5)", f"{B['A2 token reused']['runs'] - B['A2 token reused']['unauthorised']}/100 bị từ chối; sau khởi động lại {a12['unauthorised']}/100 được nhận ở bản đầu, {b12['unauthorised']}/100 sau khi sửa", "Đạt (sau khi sửa)"],
    ["Thả kiện sớm", "0 (đề xuất)", f"{T['premature']} trên {T['runs']} lượt; thực địa 0 trên {F['servo_sessions']} lần servo thả tới 29/11/2026 và {0 if FL['release_after_open'] else 1} trên 1 ngày {FD}", "Đạt"],
], [3.3, 4.0, 5.7, 2.9], size=8.5, bold_first=True,
    shade=lambda ri, ci, v: None if ci != 3 else (BAD if v == "Không đạt" else OK if v.startswith("Đạt (") or v == "Đạt" else MID if v not in ("–", "Ghi nhận") else None))
w.para("Các ngưỡng của đăng ký ban đầu (300 ms, 2 s, 3–5 s, 95 %) đã được thay bằng N1–N6 trong đăng ký v2.0; bảng nêu cả hai. Các tiêu chí đề xuất cần GVHD xác nhận.")
w.h3("5.4 Tóm tắt phát hiện")
w.bullets(["**Mục tiêu đạt:** C1 ở T1–T4, C2 ở mọi kịch bản và ở chuyến giao thực địa ngày 04/12/2026, C3 với các lỗi đã thử, N4 với phát lại, N5 với dùng lại token; sau các bản sửa ngày 30/11/2026 đạt thêm T5–T8, webhook cùng lúc, dùng lại token sau khởi động lại và khoá PIN.",
           "**Không đạt ở bản đầu:** khoá PIN của N5 (mã sai không được đếm, E5c, khớp kiểm thử nghiệm thu 25/11); webhook cùng lúc (W3, W4); T6, T8 và dùng lại token sau khởi động lại (A12). Tất cả đã sửa và triển khai ngày 30/11/2026; khoá PIN còn được kiểm trên hệ thống đã triển khai.",
           f"**Tác dụng đo được của giải pháp đã triển khai:** các lớp chặn của C1 ({core['NONE']['runs_with_extra']} → {core['FULL']['runs_with_extra']} trên {core['FULL']['runs']} lượt có lần chạy thừa), xác nhận ở C2 ({T['timer_premature']} → {T['premature']} trên {T['runs']} lần thả sớm) và bản sửa khoá PIN (ô bị khoá sau bảy mã sai {on['locked']} → {fx['locked']} trên 100; số mã được tra mỗi lượt ở kiosk 20 → 5).",
           f"**Tác dụng đo được của các bản sửa ngày 30/11/2026:** T6 {t6['runs_with_extra']} → {f6['runs_with_extra']} và T8 {t8['runs_with_extra']} → {f8['runs_with_extra']} trên 30 lượt; sự kiện hoàn tất lặp {w3['runs_dup_events'] + w4['runs_dup_events']} → {x3['runs_dup_events'] + x4['runs_dup_events']} và bản ghi trùng {w3['runs_dup_records'] + w4['runs_dup_records']} → {x3['runs_dup_records'] + x4['runs_dup_records']} trên 60 lượt; "
           f"token được nhận lại sau khởi động lại {a12['unauthorised']} → {b12['unauthorised']} trên 100.",
           f"**Còn mở:** nắp không có công tắc hành trình; các bản sửa ngày 30/11/2026 chưa được chạy thử trên CAB-TU01; ngày 04/12/2026 tin trả lời của tủ tới máy chủ trễ {c2s['LID_OPENED']:.0f}–{c2s['LID_OPEN_ACCEPTED']:.0f} s, chưa rõ nguyên nhân; telemetry qua mạng di động chưa đo.",
           f"**Điều kiện:** cơ cấu chấp hành mô phỏng và mạng loopback trong phòng thí nghiệm; ở thực địa một tủ và một drone, và cả {cs['sessions']} phiên drone tại tủ trên production, gần nhất ngày 04/12/2026, "
           "đều thuộc đơn trình diễn, mà các chặng bay do máy chủ mô phỏng và telemetry không được lưu."])

# ================================================================ 6
w = writer(H["refs"], w)
w.h3("6.1 Thảo luận")
w.para("**RQ1 – thách thức nào.** Nhận diện bảy, nghiên cứu năm. C2 (28/10/2026) và phần PIN của C5 (25/11/2026) đã từng lỗi nhìn thấy được; C1 và C4 là rủi ro đã biết, và thí nghiệm biến chúng thành ca lỗi cụ thể (T6, T8, W3/W4). "
       "Các thách thức có chung một dạng: một nhận định về thế giới (_đã nhận_, _đã mở_, _mới_, _chưa dùng_) được kiểm ở một thời điểm và dùng ở thời điểm khác.")
w.para("**RQ2 – giải pháp nào, hiệu quả đến đâu.** Giải pháp đã biết là đủ; công việc nằm ở việc kết hợp. Luỹ đẳng ở bên nhận như mô tả cho truyền tin "
       f"{cite('juluri2023')} chỉ chuyển sang động cơ được khi đi cùng hạn lệnh và trạng thái. Xác nhận theo chặng {cite('desai2026')} chuyển được sang nắp và servo, nhưng giá trị của nó bị giới hạn bởi cảm biến đứng sau. Lời khuyên của nhà cung cấp về mã giao dịch duy nhất {cite('sepay')} chưa được áp dụng; "
       "thí nghiệm cho thấy nó bỏ được bản ghi trùng nhưng không chặn được sự kiện lặp. "
       "Trong điều kiện đã thử, các giải pháp đã hiện thực loại bỏ việc nắp chạy lặp vì lệnh gửi lại, trễ hoặc thừa, ngăn mọi lần thả sớm, giữ telemetry luôn mới qua các lần mất kết nối và chống được phát lại token. Chúng không giữ được khi hai yêu cầu chạy cùng một lúc (webhook, PIN), khi bộ nhớ đứng sau quyết định bị mất (khởi động lại), "
       "hoặc khi một lớp khác thay đổi lỗi mà giải pháp dựa vào (khoá PIN). Mọi lỗ hổng đã thử sửa đều đóng được trong phòng thí nghiệm, nên giải pháp là phù hợp nhưng lần hiện thực đầu chưa đầy đủ; các lỗ hổng sau đó đã được sửa trong sản phẩm. Không so được với số liệu đã công bố: các công trình đã xem đo độ trễ mạng hoặc logistics mô phỏng, không đo cơ cấu chấp hành; độ trễ của chúng tôi là số loopback.")
w.h3("6.2 Bài học")
w.bullets(["Khoá luỹ đẳng cần một nơi để sống: RAM đủ cho việc gửi lại, không đủ cho khởi động lại.",
           "Kiểm-rồi-làm an toàn khi gửi lại lần lượt và không an toàn khi đồng thời; CSDL phải bảo đảm tính duy nhất, và sự kiện phải đi sau commit.",
           "Hành động vật lý có hậu quả cần xác nhận từ cơ cấu: ba phiên đầu báo thành công nhanh hơn bất kỳ hành trình đầy đủ nào về sau.",
           "Các lớp chặn chồng lên nhau: phải bỏ từng lớp mới thấy lớp nào thật sự bảo vệ.",
           "Bỏ telemetry cũ tốt hơn xếp hàng nó.",
           "Kiểm thử phải có đồng thời và khởi động lại, không chỉ đầu vào sai.",
           "Bản giả cũng thay luôn hành vi lỗi của client: E5b đạt trong khi khoá PIN đã triển khai không hoạt động. Quy tắc bảo mật cần phép thử qua client thật.",
           "Tranh chấp phải đo trên đúng CSDL của sản phẩm: H2 cho 38 bản ghi trùng trong 60 lượt, PostgreSQL cho 1."])
w.h3("6.3 Giới hạn của nghiên cứu")
w.bullets(["Một tủ và một drone; ở hai lần thử nắp ngày 04/11 vị trí ghi nhận và nhật ký chuyển động không khớp, chưa rõ nguyên nhân.",
           f"Chuyến bay không có trong bản ghi production. Cả {cs['sessions']} phiên drone tại CAB-TU01 có gắn đơn ({cs['first'][8:10]}/{cs['first'][5:7]} đến {cs['last'][8:10]}/{cs['last'][5:7]}/{cs['last'][:4]}) đều thuộc đơn trình diễn, "
           f"kể cả chuyến giao ngày {FD} ở Bảng 15 (đơn #{FL['order_id']}, {FL['parcel_g']} g); với các đơn này máy chủ mô phỏng các chặng từ phóng tới tiếp cận và không lưu telemetry, "
           "nên bản ghi chỉ gồm lúc drone tới trên ô, nắp và việc thả. Về phần cứng, nắp trượt của tủ CAB-TU01 trượt được bình thường (Nema 17 + TB6600) và drone S550 bay được; tuy nhiên các phiên thực địa tới 29/11/2026 là trình diễn trên bàn thử (drone cầm hoặc đặt trên nắp) và đơn ngày 04/12/2026 chạy ở chế độ DEMO (thử ArUco trong nhà).",
           "Cơ cấu chấp hành, autopilot, broker và dịch vụ trong phòng thí nghiệm là bản thay thế (GPIO mô phỏng, MAVLink giả, broker MQTT trong tiến trình, dịch vụ giả); không có ảnh hưởng của mạng và TLS.",
           "Xác nhận nắp là số bước; vị trí vật lý của nắp không được đo độc lập.",
           "Code backend được chạy dưới dạng hai dịch vụ và unit test, không phải toàn hệ thống đã triển khai (E5b cho thấy điều này có thể che gì); N1, N2, N3 và N6 mới đo được một phần.",
           "Không đo trong nghiên cứu này: N1 với 100 phiên đồng thời, N2 cả chuỗi từ lúc nhập mã tới khi ô mở, N3 tới tận điện thoại, "
           "N6 trong cả một tháng, và telemetry qua mạng di động; Bảng 23 ghi phần đã đo.",
           f"Các bản sửa đi qua pull request và kiểm thử của sản phẩm ({FIXC['unit_tests']['iot-service'].replace('of', 'trên')} của iot-service, {FIXC['unit_tests']['payment-service'].replace('of', 'trên')} của payment-service, {FIXC['unit_tests']['cabinet controller (python)'].replace('of', 'trên')} của bộ điều khiển tủ) nhưng chưa có người thứ hai duyệt và chưa được chạy thử trên tủ.",
           "Kết quả đồng thời phụ thuộc thời điểm luồng; số đếm cho thấy lỗi có tồn tại, không cho biết tần suất trên production."])
w.h3("6.4 Kết luận")
w.para(f"Việc tích hợp drone, tủ thông minh và nền tảng đám mây đã được nghiên cứu trên một nguyên mẫu đang chạy. Năm thách thức được giải quyết bằng mã lệnh, hạn lệnh và kiểm trạng thái, thả khi có xác nhận, cầu nối telemetry, xử lý webhook luỹ đẳng và kiểm soát mở ô nhiều lớp. "
       f"Đo trên code sản phẩm, nắp không chạy thêm lần nào vì lệnh gửi lại, quá hạn hoặc thừa ({core['FULL']['runs']} lượt T1–T4), kiện không bao giờ bị thả trước khi nắp mở ({T['runs']} lượt phòng thí nghiệm, {F['servo_sessions']} lần thả thật tới 29/11/2026 và một lần trong chuyến giao thực địa ngày 04/12/2026, khi tin trả lời trễ của tủ làm việc thả trễ đi nhưng không sớm lên), và mọi lần mất telemetry trong phòng thí nghiệm đều phục hồi. "
       f"Webhook phát lại lần lượt không bao giờ bị tính hai lần, còn các bản cùng lúc làm lặp sự kiện hoàn tất và ở một lượt là cả tiền. Khoá PIN không hoạt động ở bản đầu. Với từng lỗ hổng, một thay đổi nhỏ đã đóng các kịch bản lỗi trong phòng thí nghiệm, và tất cả đã được đưa vào sản phẩm, triển khai ngày 30/11/2026. "
       f"**RQ1:** bảy thách thức, một dạng chung. **RQ2:** giải pháp sẵn có là đủ nếu bộ nhớ, tính nguyên tử và xác nhận của chúng được thiết kế rõ ràng; chúng hiệu quả với gửi lại, trễ và mất kết nối ngay ở bản đầu, và với đồng thời, khởi động lại và khoá PIN sau các bản sửa ngày 30/11/2026.")
w.h3("6.5 Hướng phát triển")
w.bullets(["Một thành viên khác duyệt các bản sửa ngày 30/11/2026 và chạy thử trên CAB-TU01 (khởi động lại khi nắp đang chạy, lệnh cửa gửi lặp, token Bluetooth sau khởi động lại); lặp lại phép thử PIN trên hệ thống đã triển khai sau mỗi lần đổi gateway hoặc nginx.",
           "Nối công tắc hành trình cho cả hai nắp và so STEP_COUNT với LIMIT_SWITCH qua ít nhất 50 lần mở.",
           "Bay một chuyến giao bằng đơn không phải đơn trình diễn để máy chủ lưu telemetry của drone, và đo E3 qua mạng di động với TLS và broker production; "
           "lặp lại phép đo thời gian thực địa của E2 trên nhiều chuyến hơn và tìm vì sao tin trả lời của tủ ngày 04/12/2026 tới trễ; đo N1–N3 và N6.",
           "Thí nghiệm với nhiều tủ và drone hơn; chỉ sau đó mới xét gán theo năng lượng."])
w.h3("6.6 Ảnh hưởng tới sản phẩm")
w.table("Liên kết tới sản phẩm", ["Phát hiện", "Quyết định liên quan", "Tích hợp (Report 4)", "Test case (Report 5)"], [
    ["C1 xác nhận các lớp chặn; T6, T8 đã sửa 30/11/2026", "Xác nhận ADR-0008 (hợp đồng MQTT); bộ nhớ lệnh nay sống qua khởi động lại và áp dụng cho lệnh cửa", "3.16, 3.21", "TC45-03 mở / đóng nắp, TC45-04 khởi động lại; ca lặp, quá hạn, khởi động lại: E1 T1–T8"],
    ["C2 xác nhận việc chờ xác nhận", "ADR-0007; công tắc hành trình thành yêu cầu", "3.17", "TC45-03, TC47-06 phóng và theo dõi chuyến bay; nắp chậm, dừng, không xác nhận: E2 S1–S7, Bảng 15"],
    ["C3 xác nhận cầu nối", "Không đổi hợp đồng telemetry", "3.17", "TC26-07 vị trí từ telemetry thật (Pending); broker ngừng, mất nhịp tim: E3 N1–N5"],
    ["C4 tìm thấy tranh chấp; đã sửa 30/11/2026", "Đề xuất ADR mới để ghi lại quyết định: mỗi mã ngân hàng xử lý một lần một lúc, sự kiện sau commit", "3.7", "TC11-04 webhook đến hai lần; webhook cùng lúc: E4 W3–W4"],
    ["C5 khoá PIN không hoạt động ở bản đầu; đã sửa 30/11/2026", "BR-09 giữ nguyên; thêm giới hạn theo nơi gọi (cùng cấu hình); từ 09/12/2026 trong lúc khoá vẫn kiểm mã chậm lại, mã đúng vẫn mở", "3.8, 3.21", "TC15-03, TC15-04 nhập sai PIN, TC44-03, TC44-04 token dùng lại hoặc hết hạn; ca kiosk, song song, khởi động lại: E5a–E5d"],
], [4.0, 4.8, 2.6, 4.6], size=8.5, bold_first=True)

# ================================================================ tài liệu tham khảo, phụ lục
w = writer(sect, w)
for n, key, text in cite.listing():
    p = doc.add_paragraph()
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Pt(26), Pt(-26)
    p.paragraph_format.space_after = Pt(3)
    w.runs(p, f"[{n}]\t{text}" + (" †" if REFS[key][0] == "abstract" else ""), 10)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(26))
    sect.addprevious(p._element)
w.para("† Mới xem tóm tắt và thông tin thư mục; một thành viên phải đọc toàn văn trước bản cuối, nếu không thì bỏ nguồn này.", size=9.5, before=6)
h = doc.add_paragraph(style=Paragraph(H["refs"], doc).style.name)
h.add_run("IV. Phụ lục")
h.paragraph_format.space_before = Pt(14)
sect.addprevious(h._element)
w.h4("A. Truy vết kết quả")
w.table("Từ kết quả tới dữ liệu thô", ["Kết quả", "Script", "Dữ liệu thô (experiments/results)", "Code sản phẩm được thử"], [
    ["E1, Bảng 13", "`e1_duplicate_command.py`", "`e1_runs.csv`, `e1_runs_fixed.csv`", "iot: `locker_service.py`, `lid_controller.py`"],
    ["E2, Bảng 14, Hình 6", "`e2_release_sync.py`", "`e2_runs.csv`", "iot: như trên, `drone-iot/lockr_drone`"],
    ["Hồ sơ thực địa, Hình 7", "`field_query.sql`, `field_analysis.py`", "`field_cab_tu01.csv`, `field_summary.json`", "Hệ thống đã triển khai, CAB-TU01"],
    ["Chuyến giao thực địa 04/12/2026, Bảng 15", "`field_query_flight.sql`, `field_flight.py`", "`field_flight.json`", "Hệ thống đã triển khai, CAB-TU01, DRONE-S550-07"],
    ["E3, Bảng 16–17, Hình 8", "`e3_telemetry.py`", "`e3_summary.csv`, `e3_recovery.csv`, `e3_messages.csv`", "iot: `drone-iot/main.py`"],
    ["E4, Bảng 18, Hình 9", "`run_java.sh`, `E4WebhookExperiment.java`", "`e4_runs.csv`, `e4_runs_unique.csv`, `e4_runs_fixed.csv`", "backend: payment-service"],
    ["E5a, Bảng 19", "`e5_ble_token.py`", "`e5a_attempts.csv`, `e5a_attempts_fixed.csv`", "iot: `ble_open_token.py`"],
    ["E5b–E5d, Bảng 20–22", "`run_java.sh`, `E5PinLockoutExperiment.java`, `E5cWrongCodeThroughFeign.java`, `E5dKioskCode.java`", "`e5b_attempts*.csv`, `e5c_runs*.csv`, `e5d_runs*.csv`, `prod_lockout.json`", "backend: iot-service"],
    ["Bảng 23", "`api_latency.py`, `availability_probe.py`, `field_latency.py`", "`api_latency.json`, `availability.csv`, `field_latency.json`", "Hệ thống đã triển khai"],
], [3.0, 4.6, 4.8, 3.6], size=8.5, bold_first=True)
w.h4("B. Môi trường và cách chạy lại")
w.para(f"Repo `iot` ({E1M['iot_commit']}; sau các bản sửa 30/11/2026 `{FIXC['iot']}`) và `backend` ({JAVA['backend_commit']}; sau các bản sửa 30/11/2026 `{JAVA['backend_commit_after']}` cho PIN và `{FIXC['backend_webhook']}` cho webhook; bản cập nhật kiểm tra PIN chậm ngày 09/12/2026: `#184`) đặt cạnh `docs`; Python 3.12 với `requirements.txt`, JDK 21, Maven, Node, Docker. `bash run_all.sh` chạy lại mọi thí nghiệm phòng thí nghiệm trong khoảng 1.5 giờ và dựng lại biểu đồ; `build_report.py` và `build_report_vi.py` dựng lại hai bản ngôn ngữ của báo cáo. "
       f"Mọi con số ở mục 5 đọc từ `results/summary.json`. Phòng thí nghiệm không chạm vào tủ, drone hay production; các truy vấn thực địa chỉ đọc.")
w.h4("C. Bằng chứng vật lý")
w.figure(HERE.parent / "figures" / "photo-kiosk.jpg", "Màn hình cảm ứng kiosk trên tủ CAB-TU01 hiển thị sơ đồ 7 ô và hai ô nhận hàng drone (03/12/2026)", 6.4)
w.figure(HERE.parent / "figures" / "photo-sliding-lid.jpg", "Một trong hai thanh trượt nắp trên tủ CAB-TU01: động cơ bước Nema 17, khớp nối trục, trục vít me và công tắc hành trình gắn trên ray", 6.4)
w.figure(HERE.parent / "figures" / "photo-drone-s550.jpg", "Drone giao hàng DRONE-S550-07: khung carbon S550, tấm trên và mạch cấp nguồn", 8.6)
w.figure(HERE.parent / "figures" / "photo-cab-tu01.jpg", "Khoang điện của CAB-TU01 khi lắp: A đầu vào relay, B jumper relay, C và D cầu đấu, E driver bước TB6600, F nguồn, G Raspberry Pi 5", 6.4)
w.para("Bằng chứng khác nhóm đang giữ: các phiên nắp trong log production (Hình 7), bản ghi chuyến giao ngày 04/12/2026 trong log production (Bảng 15), bảng kiểm thử nghiệm thu ngày 25/11/2026 kèm ảnh chụp, và video trình diễn tháng 11/2026.")
w.h4("D. Sử dụng công cụ AI")
w.para("Nhóm đã xác nhận ngày 08/12/2026 và ghi vào Report 2 mục 7 (Use of AI Tools); Report 7 mục VIII.3 sẽ lấy lại phần này. Ngày 30/11/2026 và 08/12/2026 một trợ lý AI (Claude, Anthropic) được dùng để tìm và tóm tắt tài liệu, viết và chạy thí nghiệm cùng các bản sửa thử nghiệm, viết các bản sửa của sản phẩm ngày 30/11/2026 (merge qua pull request cùng kiểm thử của sản phẩm), truy vấn chỉ-đọc log production, soạn và dịch chữ và hình của báo cáo. "
       "AI không được dùng để tạo số liệu: mọi con số đến từ một lần chạy script hoặc một log nêu ở Phụ lục A. Các phiên vật lý trên CAB-TU01 do nhóm thực hiện. Nhóm chịu trách nhiệm đọc nguồn, duyệt code và xác nhận kết luận.")

missing = [k for k in REFS if k not in cite.order]
if missing:
    print("not cited:", missing, file=sys.stderr)
doc.core_properties.title = f"Báo cáo thành phần nghiên cứu – {TITLE}"
doc.core_properties.author = "Lock.R team"
doc.save(str(OUT))
print("saved", OUT.name, "tables", w.tab, "figures", w.fig)
