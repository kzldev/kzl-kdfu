# Section giới thiệu + cài chứng chỉ (mirror carbon.sep.lol)

Ngày: 02/12/2026 · Bản áp dụng: **Option B — `dfu.kz.ci`** (GitHub Pages) · Cũng đã áp cho bản gốc
(`kzl-kdfu/`, host upstream) để hai bản có cùng giao diện.

## 1. Yêu cầu

> "thêm 1 phần trước cả khi check thiết bị giống với bên carbon sep lol"

Tức là: **trên trang, phần giới thiệu + link cài chứng chỉ phải nằm TRƯỚC ô kiểm tra thiết bị
(`action-card`)**, giống trang `carbon.sep.lol`.

## 2. Trang tham khảo đã đọc thật

- URL: `https://carbon.sep.lol/` — tải HTML gốc về `research/carbon-sep-lol.html` để đối chiếu.
- Trước nút Run của Carbon có đúng 2 phần:
  1. link `<a href="beeg.mobileconfig">Install certs</a>` (link cài profile chứng chỉ),
  2. khối *about*: tên dự án, tác giả upstream, dải iOS hỗ trợ, build id (hash `8a7b36d`).
- Layout Carbon: link cài certs **ở trên**, khối about **ở dưới**, cả hai cùng nằm trong 1 card
  đặt trước card hành động.

## 3. Phần đã thêm vào trang KZL kDFU

Card mới `about-card`, đặt **giữa `header-card` và `action-card`** (tức là trước khi kiểm tra
thiết bị):

| Vị trí trong card | Nội dung | Ghi chú |
|---|---|---|
| Trên cùng | link **"Cài chứng chỉ gốc (Install certs)"** | `href="KZLVN_Root_CA.mobileconfig"` — tương đối, chạy được ở domain gốc lẫn sub-path |
| Giữa | `about-title` = KZL kDFU | |
| Giữa | `about-line` = Carbon (@mineekdev & @staturnzdev) · Lyncis (@staturnzdev) | tôn trọng tác giả upstream |
| Giữa | `about-line` = iOS 7.1 - 9.3.6, 32-bit | dải hỗ trợ thật của payload |
| Giữa | `about-build` = build 2026-12-02 · dfu.kz.ci | build id + host đang chạy |
| Dưới | hint giải thích khi nào cần profile | `data-i18n="installCertsHint"` |

CSS mới (đuôi `css/webkit/universal.css`): `.about-card`, `.cert-install`, `.about-block`,
`.about-title`, `.about-line`, `.about-build` — bám theo phong cách card sẵn có, không dùng
CSS hiện đại (Safari iOS 7).

**Khóa i18n mới:** `installCerts`, `installCertsHint`, `aboutTitle`, `aboutAuthors`,
`aboutSupport`, `aboutBuild` — có đủ **VI** và **EN**, đổi ngôn ngữ bằng nút góc trên.

## 4. Profile `KZLVN_Root_CA.mobileconfig`

Dùng **profile gốc do KZL cung cấp**, không phải `beeg.mobileconfig` của Carbon (file đó không
có trong bộ của Carbon và không lấy được).

| Thuộc tính | Giá trị |
|---|---|
| Kích thước | 78.344 byte |
| SHA-256 | `067cd81a8d01df8d6c62bec613c48e4851281909023cf9f39c5a9c9537579059` |
| Định dạng | CMS SignedData (DER) bọc plist — đúng chuẩn `.mobileconfig` của Apple |
| Số payload | **38**, tất cả `com.apple.security.pkcs1` (cài CA bổ sung) |
| Nội dung | Root CA công khai: DigiCert (Global Root G2/G3, High Assurance EV), GeoTrust (Primary CA G2/G3, Primary CA), Apple WWDR CA G5/G6, Apple WWDR MP CA 1 G1, ISRG… |
| Khóa riêng | **KHÔNG có** — không tồn tại byte `PRIVATE KEY` trong toàn file |

⇒ Profile **không chứa khóa riêng tự ký**, chỉ là tập Root CA công khai ⇒ host công khai
an toàn, không phải backdoor.

**Vì sao cần:** iOS 9.3.6 (và các máy cũ hơn) có kho Root CA đã lỗi thời. Nếu Safari không mở
được trang hoặc báo cảnh báo bảo mật, cài profile này rồi mở lại trang.

## 5. Sửa bug thật phát hiện khi làm section này

Khi đổi ngôn ngữ (VI ⇄ EN) ở trạng thái **thiết bị không tương thích**, `applyLang()` ghi đè
nhãn nút bằng `data-i18n="btnStart"` ⇒ nút hiện "Vào chế độ kDFU" / "Enter kDFU mode" dù máy
không dùng được.

Đã sửa bằng cờ `window.kzlIncompat`:

- `applyLang()`: bỏ qua nút khi `window.kzlBusy || window.kzlIncompat`;
- `toggleLang()`: sau khi đổi ngôn ngữ, nếu `kzlIncompat` thì ghi lại nhãn
  `btnIncompat` + màu nút xám.

Áp dụng cho **cả 2 bản** (Option B và bản gốc). Không đụng tới logic exploit.

## 6. Kiểm chứng

| Hạng mục | Kết quả |
|---|---|
| `ui_test.py` — Option B | **5/5 PASS** (kèm assert mới: có `about-card`, href đúng, profile trả 200 > 70 KB, `about-card` nằm trước `action-card`, i18n EN/VI) |
| `ui_test.py` — bản gốc | 5/5 PASS |
| `verify_manifest.py` | Option B: **17 file** OK · bản gốc: 16 file OK |
| Logic loader (`is32BitIOS`/`getMajorVersion`/`loadExploit`) | **IDENTICAL** với bản gốc |
| `index.html` ES5 thuần (Safari iOS 7) | ✅ không `let/const`, arrow function, template literal |
| Profile | 38 payload CA công khai, không khóa riêng |
| Test máy thật | ⏳ người dùng test sau khi push (section mới không đụng logic exploit) |

## 7. Việc cần làm sau khi bàn giao

1. Push thư mục `kzl-kdfu-option-b/` lên `kzldev/kzl-kdfu` (giữ `.nojekyll`, `CNAME`, giữ
   **Enforce HTTPS = false** vì runtime phải tải qua HTTP cổng 80).
2. Kiểm tra trên máy: `http://dfu.kz.ci/KZLVN_Root_CA.mobileconfig` trả 200, dung lượng ~76 KB.
3. Mở `http://dfu.kz.ci/` → phần mới nằm giữa header và ô kiểm tra thiết bị.
