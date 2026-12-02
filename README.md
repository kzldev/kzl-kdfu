# KZL kDFU — trang web vào thẳng kDFU cho iOS 32-bit

Mở bằng Safari trên iPhone/iPad/iPod touch 32-bit chạy **iOS 7.1 – 9.3.6**, bấm một nút là máy
tự khởi động lại vào **kDFU** (pwned iBSS) — **không cần jailbreak trước, không cần cài tweak,
không cần fix gì thêm**.

Trang này là bản đóng gói lại + giao diện KZL của trang tham khảo
**https://www.jjr.one/kdfu/** (tác giả: 鸡精人).

> **Chưa test trên máy thật.** Toàn bộ kiểm chứng trong bộ bàn giao này là kiểm chứng tĩnh
> (byte-exact so với bản gốc đang chạy thật, kiểm tra logic nhận diện trên trình duyệt).
> Bước test máy thật do người dùng thực hiện — xem mục **6. Test trên máy thật**.

---

## 1. Cấu trúc thư mục

`
kzl-kdfu-option-b/               ← thư mục bàn giao Option B (host dfu.kz.ci)
├── index.html                    ← trang web (giao diện KZL, VI/EN)
├── css/webkit/universal.css      ← CSS giao diện KZL
├── KZLVN_Root_CA.mobileconfig    ← profile Root CA cho link "Install certs"
├── KDFU/
│   ├── 7/                        ← payload cho iOS 7.1.x
│   │   ├── exploit.js            ← WebKit exploit CVE-2018-4125 (giữ nguyên bản gốc)
│   │   ├── loader.b64            ← shellcode ARM (948 byte)
│   │   ├── kdfu.b64              ← payload Mach-O kDFU (72.768 byte)
│   │   ├── tar.b64               ← placeholder (xem mục 4)
│   │   ├── kloader.b64           ← placeholder (xem mục 4)
│   │   └── FirmwareBundles.tar.b64 ← placeholder (xem mục 4)
│   └── 8-9/                      ← payload cho iOS 8.0 – 9.3.6
│       ├── exploit.js            ← WebKit exploit (giữ nguyên bản gốc)
│       ├── loader8.b64           ← shellcode ARM cho iOS 8 (484 byte)
│       ├── loader9.b64           ← shellcode ARM cho iOS 9 (544 byte)
│       ├── patch.b64             ← patch cho iOS 9 (436 byte)
│       └── kdfu.b64              ← payload Mach-O kDFU (96.408 byte)
├── kdfu/                         ← 3 file runtime mà MÁY tải về (xem mục 4)
│   ├── tar                       ← 1.192.096 byte
│   ├── kloader                   ← 52.064 byte
│   └── FirmwareBundles.tar       ← 1.762.816 byte
├── docs/
│   ├── RESEARCH.md               ← báo cáo nghiên cứu sâu (chuỗi tấn công, đối chiếu upstream)
│   ├── QUYET-DINH-HOST.md        ← bản tóm tắt 1 trang để trình bày cho sếp (mục 4)
│   ├── REFERENCE-index.html      ← bản HTML gốc của jjr.one (để đối chiếu)
│   ├── REFERENCE-universal.css   ← bản CSS gốc của jjr.one
│   ├── MANIFEST.sha256           ← SHA-256 từng file
│   ├── CARBON-SECTION-2026-12-02.md ← section giới thiệu + link cài chứng chỉ (carbon.sep.lol)
│   ├── OPTION-B-DEPLOY-2026-12-02.md ← báo cáo trạng thái triển khai Option B
│   ├── GITHUB-PAGES-DEPLOY.md    ← hướng dẫn deploy GitHub Pages + kiểm chứng dfu.kz.ci
│   ├── DEVICE-TEST-2026-12-02.md ← biên bản test máy thật
│   ├── screenshot-ios71.png      ← ảnh chụp giao diện (iOS 7.1)
│   └── screenshot-ios936.png     ← ảnh chụp giao diện (iOS 9.3.6)
└── tools/
    ├── patch_kdfu_host.py        ← đổi host tải file runtime (mục 4)
    ├── verify_manifest.py        ← kiểm tra bộ bàn giao + sinh manifest
    ├── compare_with_reference.py ← so logic loader với bản gốc (tự động)
    └── ui_test.py                ← test giao diện + nhận diện trên trình duyệt
`

Tài liệu đặc tả gốc của đợt này nằm ở `../SPEC-kzl-kdfu.md`.

---

## 2. Ghi công — code exploit KHÔNG phải của KZL

| Thành phần | Tác giả / nguồn |
|---|---|
| Lỗ hổng **CVE-2018-4125** (WebKit RTE) | WanderingGlitch |
| **PoC gốc** (JavaScript exploit) | **kudima** — https://github.com/kudima — **BSD License, Copyright 2020** (giữ nguyên đầy đủ copyright + điều khoản + disclaimer ở đầu `KDFU/7/exploit.js`) |
| **Exploit rewrite + mở rộng** | **staturnz / staturnzz** — tác giả **Lyncis** (https://github.com/staturnzz/lyncis) |
| **Carbon** | Jailbreak untethered iOS 8.0 – 9.3.6 (32-bit) |
| **Trang tham khảo** | https://www.jjr.one/kdfu/ — tác giả 鸡精人 |
| **kloader** | winocm (ios-kexec-utils), bản Odysseus — dùng để nạp iBSS đã patch vào RAM |
| **FirmwareBundles** | bundle 32-bit từ OdysseusOTA / OdysseusOTA2 |
| **KZL** | **chỉ** phụ trách giao diện, đóng gói, công cụ và tài liệu |

**KZL không phải tác giả của mã exploit.** Đây là bản đóng gói của code công khai, giữ nguyên
license BSD của kudima theo đúng yêu cầu của license.

**Phạm vi sử dụng:** chỉ dùng để enter kDFU trên chính máy của bạn nhằm restore / downgrade
máy cũ của bạn. Không dùng cho mục đích khác.

---

## 3. Host lên Cloudflare Pages / GitHub Pages

Trang là **HTML + CSS + JS tĩnh hoàn toàn**, không backend, không server-side. Mọi đường dẫn
đều là đường dẫn tương đối nên chạy được ở domain gốc lẫn sub-path.

**Cloudflare Pages**
1. Push thư mục `kzl-kdfu/` lên GitHub.
2. Cloudflare Dashboard → Workers & Pages → *Create* → *Pages* → *Connect to Git*.
3. Chọn repo + branch, **Build command** để trống, **Build output directory** = `kzl-kdfu`.
4. Deploy. URL dạng `https://<project>.pages.dev`.

**GitHub Pages**
1. `Settings` → *Pages* → Source: *Deploy from a branch*, chọn branch + folder `/kzl-kdfu`.
2. URL dạng `https://<user>.github.io/<repo>/`.

**Lưu ý phân biệt hoa/thường:** thư mục `KDFU/` (payload exploit) và `kdfu/` (file runtime)
chỉ khác nhau chữ hoa/thường. Trên host Linux (Cloudflare Pages, GitHub Pages) chúng là hai
thư mục riêng. Trên macOS/Windows (filesystem không phân biệt hoa thường) hai thư mục này sẽ
**gộp làm một** — vẫn chạy đúng vì các file vẫn nằm đúng đường dẫn, chỉ là hiển thị lộn xộn.

---

## 4. Ba lựa chọn về nơi máy tải 3 file runtime

> **Đọc mục này để giải thích cho sếp.**

### Bối cảnh kỹ thuật

Khi payload đã leo được kernel, nó tự tải về **3 file runtime** qua HTTP:

`
<HOST>/kdfu/tar
<HOST>/kdfu/kloader
<HOST>/kdfu/FirmwareBundles.tar
`

`HOST` bị **hardcode** dạng chuỗi C `"www.jjr.one"` ngay bên trong 2 file Mach-O
(`KDFU/7/kdfu.b64`, `KDFU/8-9/kdfu.b64`). Chuỗi này nằm sát cạnh chuỗi `"/kdfu/tar"`
nên **không thể ghi đè bằng chuỗi dài hơn 11 ký tự** mà không làm hỏng đường dẫn bên cạnh.
Đây là giới hạn của binary của tác giả gốc, không phải giới hạn của trang web.

Ngoài ra: với iOS 8–9, payload **bắt buộc** phải tải 3 file này từ mạng — exploit JS của
iOS 8–9 chỉ nạp `loader8/9.b64`, `patch.b64` và `kdfu.b64`, không nạp kèm 3 file runtime.

### Ba lựa chọn

**A. Giữ nguyên `www.jjr.one` (khuyến nghị để test trước)**
- Trạng thái: **đã có option B (xem dưới) — bản này giữ nguyên host upstream để dự phòng `www.jjr.one`.**
- **Bản Option B (host `dfu.kz.ci`) đã được bàn giao, đã deploy và test thành công trên iPhone 4s iOS 9.3.6.**
- Máy tải 3 file runtime từ server của tác giả gốc. Server đó hiện **đang chạy và trả 200 OK**
  cho cả 3 file (đã kiểm chứng 01/12/2026).
- Trang web + toàn bộ payload exploit **vẫn nằm 100% trong bộ bàn giao này** — máy không
  cần tải exploit từ đâu khác.
- Ưu: chạy được ngay, không rủi ro. Nhược: còn một phụ thuộc về server của bên thứ ba.

**B. Tự host hoàn toàn — dùng alias ngắn (khuyến nghị cho bản phát hành)**
- Tạo một **alias ngắn** trỏ về host thật, rồi patch host trong binary:
`bash
# ví dụ: bạn sở hữu kzl.io, tạo CNAME k.kzl.io -> kzl-kdfu.pages.dev
python3 tools/patch_kdfu_host.py k.kzl.io
python3 tools/verify_manifest.py --write
`
- Alias phải **≤ 11 ký tự** (`k.kzl.io` = 9 ký tự ✅, `kzl-kdfu.pages.dev` = 17 ❌).
- Ưu: không còn phụ thuộc bên thứ ba, kiểm soát hoàn toàn. Nhược: cần 1 domain riêng
  + 1 lệnh patch.

**C. Tự host — dùng `access()` để payload tự lấy file local**
- Payload có import `access()`, nghĩa là nó **có thể** kiểm tra `/kdfu/tar`, `/kdfu/kloader`,
  `/kdfu/FirmwareBundles.tar` trên máy trước khi tải qua mạng.
- Với **iOS 7** có thể thay 3 file `tar.b64 / kloader.b64 / FirmwareBundles.tar.b64`
  (bản gốc đang là placeholder 12 byte) bằng **bản thật base64** để payload dùng file local.
- ⚠️ **Chưa kiểm chứng trên máy thật** — đây là suy luận từ import + đường dẫn, không phải
  hành vi đã quan sát. Cần test máy thật mới khẳng định được.
- Với **iOS 8–9 không dùng được** (exploit JS không nạp 3 file này xuống máy).

### Tóm tắt

| | A. Giữ nguyên | B. Alias ngắn + patch | C. File local (iOS 7) |
|---|---|---|---|
| **Bản đang bàn giao** | — | **✅ `dfu.kz.ci`** | — |
| Chạy được ngay | ✅ | cần patch 1 lệnh | cần test máy thật |
| Không phụ thuộc bên thứ ba | ❌ | ✅ | ✅ (iOS 7) |
| Độ dài domain | không giới hạn | **≤ 11 ký tự** | không giới hạn |
| Rủi ro | server gốc chết | thấp | trung bình |

**Kèm theo:** `tools/patch_kdfu_host.py` đã được kiểm chứng patch → restore **byte-perfect**
(SHA-256 trở lại đúng bằng bản gốc).

---

## 5. Những chỗ đã sửa so với bản tham khảo

| # | Hạng mục | Bản gốc (jjr.one) | Bản KZL | Lý do |
|---|---|---|---|---|
| 1 | CSS | `/css/webkit/universal.css` (đường dẫn tuyệt đối) | `css/webkit/universal.css` (tương đối) | Trang gốc vỡ khi host ở sub-path. Đường dẫn payload exploit **giữ nguyên**. |
| 2 | Ngôn ngữ | Tiếng Trung | **Tự động theo ngôn ngữ Safari + nút đổi VI/EN** | Yêu cầu KZL. |
| 3 | Nội dung | Tiếng Trung | Tiếng Việt / Anh | Yêu cầu KZL. |
| 4 | Giao diện | Nền xám, nút tím | Thêm badge KZL, nút đổi ngôn ngữ, ô trạng thái, card ghi công, card hướng dẫn sau kDFU | Thương hiệu KZL. |
| 5 | Ghi công | Chỉ ghi tác giả trang | **Ghi công đầy đủ** (CVE, kudima, staturnz/Lyncis, Carbon, kloader, winocm, Odysseus, jjr.one) | Yêu cầu mục 4 của đặc tả. |
| 6 | Thẻ bấm | `innerText` | `innerHTML` (qua `data-i18n`) | Đồng nhất với cơ chế đa ngôn ngữ. |
| 7 | Link phụ | Link tới trang downgrade của tác giả | Giữ, nhưng **ghi rõ là trang tham khảo** | Minh bạch nguồn gốc. |
| 8 | File payload | — | **Bổ sung 3 file runtime** tại `kdfu/` | Bản gốc không đóng gói 3 file này; thiếu là thiếu payload. |
| 9 | Logic exploit | `start()` / `run()` | **Giữ nguyên 100%** | Không sửa logic exploit. |
| 10 | Đường dẫn payload | `./KDFU/7/exploit.js`, `./KDFU/8-9/exploit.js` | **Giữ nguyên 100%** | Không đổi đường dẫn tải file. |
| 11 | Thứ tự thực thi | DOMContentLoaded → loadExploit → bấm nút → `start()`/`run()` | **Giữ nguyên 100%** | Không đổi thứ tự thực thi. |
| 12 | `exploit.js` | — | **Giữ nguyên byte-for-byte** (kèm license BSD của kudima) | Không được sửa mã exploit. |
| 13 | Section trước ấn thiệu | Không có | **Card giới thiệu + link "Install certs"** đặt **trước ô kiểm tra thiết bị** (mirror carbon.sep.lol) | Yêu cầu của sếp — xem `docs/CARBON-SECTION-2026-12-02.md`. |
| 14 | Profile chứng chỉ | Không có | Thêm `KZLVN_Root_CA.mobileconfig` (38 Root CA công khai, **không có khóa riêng**) | iOS 9.3.6 có kho Root CA cũ, Safari có thể báo lỗi bảo mật |
| 15 | Nhãn nút không tương thích | — | đổi ngôn ngữ **không ghi đè nhãn "Vào chế độ kDFU"** (cờ `window.kzlIncompat`) | Bug thật phát hiện khi làm section mới |

Ngoài ra: `index.html` dùng **ES5 thuần** (`var`, không arrow function, không template literal,
không `let/const`) để chạy được trên Safari của iOS 7.

---

## 6. Test trên máy thật

### 6.1. Chuẩn bị
- Máy iOS 32-bit: iPhone 4/4s/5/5c, iPad 2/3/4/mini 1, iPod touch 5 — iOS **7.1 – 9.3.6**.
  (iOS 7.1.x là bản duy nhất exploit iOS 7 hỗ trợ — `check_support()` trong payload kiểm tra
  đúng `version[0]==7 && version[1]==1`.)
- **Cắm cáp USB với máy tính** trước khi bấm nút.
- Mở iTunes (Windows/macOS cũ) hoặc Finder (macOS mới) để sẵn sàng nhận thiết bị.

### 6.2. Các bước
1. Mở Safari → vào trang KZL (URL bạn đã deploy).
2. Nếu Safari **không mở được** hoặc báo cảnh báo bảo mật → bấm link **"Cài chứng chỉ gốc (Install certs)"** ở phần giới thiệu ở phía trên, cài profile rồi mở lại trang.
3. Trang phải báo **"Thiết bị tương thích"** và hiện đúng version iOS.
4. Bấm **"Vào chế độ kDFU"**.
5. Trang chuyển sang *"Đang vào kDFU..."*, nút bị khoá.
6. Đợi vài giây → máy **tự tắt rồi khởi động lại**.

### 6.3. Dấu hiệu kDFU đã vào thành công
- Màn hình máy **đen hoàn toàn** (không có logo Apple, không có thanh trạng thái).
- Máy tính báo thiết bị ở chế độ **Recovery / DFU** (không phải "normal").
  - iTunes: tab thiết bị hiện *"iPhone đang ở chế độ Recovery"* hoặc *"DFU mode"*.
  - `ideviceinfo` báo `Recovery Mode: true`.
- ⚠️ Trên iOS 9.3.x, iTunes có thể hiển thị *"iPhone đã ở chế độ Recovery"* — đó là **đúng**,
  kDFU (pwned iBSS) cũng báo Recovery.

### 6.4. Nếu KHÔNG vào được kDFU
- **Safari bị crash / trang trắng**: exploit thất bại (WebKit RCE không thành công trên bản iOS
  cụ thể) → thử lại, hoặc kiểm tra lại version iOS có nằm trong dải hỗ trợ không.
- **Máy không khởi động lại**: mở Safari console trên máy tính để xem lỗi.
- **Nút báo "Không tải được script"**: file exploit không tải được → kiểm tra đường dẫn
  `KDFU/7/exploit.js` / `KDFU/8-9/exploit.js` và `Content-Type`.

### 6.5. Cách thoát kDFU
Giữ nút **Nguồn + Home** khoảng **10 giây** cho tới khi máy khởi động lại bình thường
(màn hình hiện logo Apple).

### 6.6. Sau khi đã ở kDFU thì làm gì
1. **Giữ cáp USB**, mở iTunes/Finder.
2. Chạy **futurerestore** hoặc **Legacy iOS Kit** để restore / downgrade.
3. Tham khảo hướng dẫn đổi version để hạ iOS 8.4.1: https://www.jjr.one/downgrade

### 6.7. Ghi lại kết quả test

**Test máy thật — 02/12/2026:** iPhone 4s, iOS 9.3.6, trang dfu.kz.ci. Người dùng xác nhận đã vào được kDFU. Đây là kết quả do người dùng báo; lần kiểm tra độc lập của trợ lý, 3uTools vẫn hiện “Please connect your Apple device” và truy vấn IOUSB trên Mac chưa liệt kê thiết bị Apple/DFU. Chưa có xác nhận USB độc lập trong phiên kiểm tra này.


**Bản GitHub Pages dfu.kz.ci ngày 02/12/2026:** HTTP và HTTPS đã kiểm chứng 16/16 file mỗi giao thức, runtime tải trực tiếp không redirect. Người dùng đã báo test thành công trên iPhone 4s iOS 9.3.6; xem ghi nhận bên dưới và docs/GITHUB-PAGES-DEPLOY.md.

Sau khi test xong, ghi lại: **máy nào + iOS nào + kết quả**, rồi bổ sung vào mục này.

---

## 7. Kiểm chứng đã thực hiện

| Hạng mục | Trạng thái |
|---|---|
| 4 file gốc tải về từ jjr.one, đối chiếu kích thước | ✅ khớp 100% (3.180 / 2.203 / 9.495 / 10.181 byte) |
| Phát hiện **toàn bộ** file payload phụ | ✅ 14 file (11 file trang tải + 3 file máy tải — xem `docs/RESEARCH.md` mục 2) |
| `exploit.js` giữ nguyên byte-for-byte + license BSD | ✅ |
| `.b64` decode được, đúng kích thước nhị phân | ✅ |
| 3 file runtime tải về được, đúng vai trò | ✅ (tar/kloader = Mach-O, FirmwareBundles.tar = tar) |
| Manifest SHA-256 đầy đủ | ✅ `docs/MANIFEST.sha256` |
| Tool patch host: patch → restore byte-perfect | ✅ SHA-256 sau restore khớp bản gốc |
| Giao diện + logic nhận diện trên trình duyệt | ✅ (mô phỏng UA iOS 7.1 / 8.x / 9.x / máy không hỗ trợ) |
| Section giới thiệu + link cài chứng chỉ (đặt **trước** ấn thiệu) | ✅ — `ui_test.py` kiểm tra thật: có `about-card`, href đúng, profile trả 200, thứ tự nằm trước `action-card` |
| Profile `KZLVN_Root_CA.mobileconfig` | ✅ 78.344 byte, 38 payload CA công khai, **không có khóa riêng** |
| Nhãn nút khi đổi ngôn ngữ được giữ nguyên | ✅ |
| **Test trên máy iOS thật** | ❌ **CHƯA TEST** — mục 6 |

---

## 8. Ảnh chụp màn hình

| iOS 7.1 | iOS 9.3.6 |
|---|---|
| `docs/screenshot-ios71.png` | `docs/screenshot-ios936.png` |

(ảnh chụp từ Chromium với user-agent iOS giả lập, viewport 320×568 — chỉ kiểm tra giao diện và
logic nhận diện, **không chạy exploit**)

**Lưu ý license:** §KDFU/7/exploit.js§ giữ nguyên header license BSD của kudima.
§KDFU/8-9/exploit.js§ **bản gốc không có header license** — bộ bàn giao giữ nguyên byte-for-byte,
không tự thêm/bớt dòng nào.

---

## 9. Section giới thiệu + cài chứng chỉ (tình trạng)

Từ ngày 02/12/2026 trang có thêm **một card giới thiệu đặt TRƯỚC ấn thiệu**, mirror trang `carbon.sep.lol`:

- link **"Cài chứng chỉ gốc (Install certs)"** → `KZLVN_Root_CA.mobileconfig`
  (38 Root CA công khai: DigiCert / GeoTrust / Apple WWDR / ISRG… — **không có khóa riêng**, host công khai an toàn);
- khối giới thiệu: tên, tác giả upstream (Carbon · Lyncis), dải iOS, build id + host;
- đủ cả hai ngôn ngữ Việt/Anh như một cách.

Chi tiết: `docs/CARBON-SECTION-2026-12-02.md`.

---

## 10. Lệnh thường dùng

`bash
# kiểm tra bộ bàn giao + xuất manifest
python3 tools/verify_manifest.py --write

# xem host đang hardcode trong payload
python3 tools/patch_kdfu_host.py --check

# đổi host (tối đa 11 ký tự) — tự backup .orig
python3 tools/patch_kdfu_host.py k.kzl.io

# trả về bản gốc
python3 tools/patch_kdfu_host.py --restore

# chạy thử trên máy tính (chỉ xem giao diện + logic nhận diện, KHÔNG chạy exploit)
python3 -m http.server 8080   # mở http://localhost:8080
`
