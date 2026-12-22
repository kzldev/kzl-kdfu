# KZL Toolkit — kDFU & Aquila

Trang tĩnh tiếng Việt / tiếng Anh cho hai công cụ iOS 32-bit, chia thành hai tab trên cùng một trang:

| Tab | Công cụ | Dải iOS | Cách chạy |
| --- | --- | --- | --- |
| **kDFU** | đưa máy vào DFU đã pwn để restore / downgrade | 7.1 - 9.3.6 | chỉ cần Safari trên máy |
| **Jailbreak** | Aquila — jailbreak untethered | 4.3 - 7.1.2 | cần Mac/Windows + cáp USB |

KZL phụ trách giao diện, đóng gói, hướng dẫn và công cụ kiểm tra cho cả hai; mã exploit và binary đều của upstream (xem mục ghi công).

## Tương thích và kiểm chứng

Dự án nhắm tới iPhone, iPad và iPod touch **32-bit** chạy **iOS 7.1–9.3.6**. Dải phiên bản này mô tả phạm vi dự án. Kết quả kiểm tra thiết bị thật hiện có trong repo là **iPhone 4s, iOS 9.3.6**, do người dùng ghi nhận ngày **02/12/2026**. Phiên kiểm tra chưa có xác nhận độc lập qua USB. [Biên bản thiết bị thật](docs/DEVICE-TEST-2026-12-02.md)

| Tài liệu | Nội dung |
| --- | --- |
| [Giới thiệu cho người dùng](docs/GIOI-THIEU-NGUOI-DUNG.md) | Hướng dẫn 3 bước, FAQ, xử lý khi không được |
| [Chức năng mới 22/12/2026](docs/TOOLKIT-2026-12-22.md) | Hai tab, nút hành động chính, bản sao Lyncis/Carbon |
| [Ảnh chụp màn hình](#7-ảnh-chụp-màn-hình) | Giao diện trên kích thước màn hình iOS đời cũ |
| [Kiểm chứng](#6-kiểm-chứng-đã-thực-hiện) | Phạm vi kiểm tra tệp và giao diện |
| [Ghi công](#2-ghi-công-và-giấy-phép) | Nguồn upstream và giấy phép của từng thành phần |
| [Báo lỗi](https://github.com/kzldev/kzl-kdfu/issues) | Phiên bản iOS, mẫu thiết bị và mô tả sự cố |

Khi báo sự cố, hãy ghi phiên bản iOS đầy đủ và cho biết kết quả đến từ máy thật hay môi trường giả lập. Che số sê-ri và thông tin tài khoản nếu đính kèm ảnh.

## 1. Cấu trúc thư mục

```
kzl-kdfu/
├── index.html                         ← trang web 2 tab kDFU / Jailbreak (VI/EN)
├── css/webkit/universal.css           ← CSS giao diện KZL
├── downloads/aquila/                  ← bản phát hành Aquila chính thức + SHA256SUMS.txt
├── jailbreak/lyncis/                  ← bản sao Lyncis (GPL-3) để jailbreak 1 nút, xem NOTICE.md
├── KZLVN_Root_CA.mobileconfig         ← profile Root CA cho link "Install certs"
├── KDFU/
│   ├── 7/                             ← payload cho iOS 7.1.x
│   │   ├── exploit.js                 ← WebKit exploit CVE-2018-4125 (giữ nguyên bản gốc)
│   │   ├── loader.b64                 ← shellcode ARM (948 byte)
│   │   ├── kdfu.b64                   ← payload Mach-O kDFU (72.768 byte)
│   │   ├── tar.b64                    ← placeholder (12 byte, bản gốc cũng vậy)
│   │   ├── kloader.b64                ← placeholder (12 byte, bản gốc cũng vậy)
│   │   └── FirmwareBundles.tar.b64    ← placeholder (12 byte, bản gốc cũng vậy)
│   └── 8-9/                           ← payload cho iOS 8.0 – 9.3.6
│       ├── exploit.js                 ← WebKit exploit (giữ nguyên bản gốc)
│       ├── loader8.b64                ← shellcode ARM cho iOS 8 (484 byte)
│       ├── loader9.b64                ← shellcode ARM cho iOS 9 (544 byte)
│       ├── patch.b64                  ← patch cho iOS 9 (436 byte)
│       └── kdfu.b64                   ← payload Mach-O kDFU (96.408 byte)
├── kdfu/                              ← 3 file runtime mà máy tải về khi chạy
│   ├── tar                            ← 1.192.096 byte
│   ├── kloader                        ← 52.064 byte
│   └── FirmwareBundles.tar            ← 1.762.816 byte
├── docs/
│   ├── GIOI-THIEU-NGUOI-DUNG.md       ← bản giới thiệu cho người dùng + bản ngắn để đăng
│   ├── TOOLKIT-2026-12-22.md          ← chức năng mới: 2 tab, nút 1 bấm, bản sao Lyncis/Carbon
│   ├── RESEARCH.md                    ← báo cáo nghiên cứu sâu (chuỗi tấn công, đối chiếu upstream)
│   ├── REFERENCE-index.html           ← bản HTML gốc của jjr.one (để đối chiếu)
│   ├── REFERENCE-universal.css        ← bản CSS gốc của jjr.one
│   ├── MANIFEST.sha256                ← SHA-256 từng file
│   ├── CARBON-SECTION-2026-12-02.md   ← ghi chú về section giới thiệu + link cài chứng chỉ
│   ├── OPTION-B-DEPLOY-2026-12-02.md  ← báo cáo trạng thái triển khai (host dfu.kz.ci)
│   ├── GITHUB-PAGES-DEPLOY.md         ← hướng dẫn deploy GitHub Pages + kiểm chứng dfu.kz.ci
│   ├── DEVICE-TEST-2026-12-02.md      ← biên bản test máy thật
│   ├── screenshot-ios71.png           ← ảnh chụp giao diện (iOS 7.1)
│   └── screenshot-ios936.png          ← ảnh chụp giao diện (iOS 9.3.6)
└── tools/
    ├── patch_kdfu_host.py             ← đổi host tải file runtime (mục 3)
    ├── verify_manifest.py             ← kiểm tra bộ bàn giao + sinh manifest
    ├── compare_with_reference.py      ← so logic loader với bản gốc (tự động)
    └── ui_test.py                     ← test giao diện + nhận diện trên trình duyệt
```

## 2. Ghi công và giấy phép

| Thành phần | Tác giả / nguồn |
|---|---|
| Lỗ hổng CVE-2018-4125 (WebKit RTE) | WanderingGlitch |
| PoC gốc (JavaScript exploit) | kudima — https://github.com/kudima — BSD License, Copyright 2020 (giữ nguyên đầy đủ copyright + điều khoản + disclaimer ở đầu `KDFU/7/exploit.js`) |
| Exploit rewrite + mở rộng | staturnz / staturnzz — tác giả Lyncis (https://github.com/staturnzz/lyncis) |
| Carbon | Jailbreak untethered iOS 8.0 – 9.3.6 (32-bit) |
| Trang tham khảo | https://www.jjr.one/kdfu/ — tác giả 鸡精人 |
| kloader | winocm (ios-kexec-utils), bản Odysseus — dùng để nạp iBSS đã patch vào RAM |
| FirmwareBundles | bundle 32-bit từ OdysseusOTA / OdysseusOTA2 |
| KZL | chỉ phụ trách giao diện, đóng gói, công cụ và tài liệu |

Các thành phần upstream giữ thông tin ghi công và giấy phép theo nguồn của từng tệp. Phần giao diện và tài liệu KZL được ghi riêng trong bảng trên.

**Phạm vi sử dụng:** chỉ dùng để enter kDFU trên chính máy của bạn nhằm restore / downgrade máy cũ của bạn. Không dùng cho mục đích khác.

## 3. Tự host

Trang là HTML + CSS + JS tĩnh hoàn toàn, không backend, không server-side. Mọi đường dẫn đều là đường dẫn tương đối nên chạy được ở domain gốc lẫn sub-path.

### 3.1. Deploy

**GitHub Pages (bản live đang dùng)**

Settings → Pages → Source: Deploy from a branch, chọn branch + folder `/` (root).
URL dạng `https://<user>.github.io/<repo>/`.
Domain riêng `dfu.kz.ci` trỏ CNAME về `kzldev.github.io`, **tắt Enforce HTTPS** (binary iOS 8–9 tải runtime qua HTTP cổng 80, không xử lý redirect/TLS).

**Cloudflare Pages**

Push thư mục `kzl-kdfu/` lên GitHub.
Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git.
Chọn repo + branch, Build command để trống, Build output directory = `kzl-kdfu`.
Deploy. URL dạng `https://<project>.pages.dev`.

**Lưu ý phân biệt hoa/thường:** thư mục `KDFU/` (payload exploit) và `kdfu/` (file runtime) chỉ khác nhau chữ hoa/thường. Trên host Linux (Cloudflare Pages, GitHub Pages) chúng là hai thư mục riêng. Trên macOS/Windows (filesystem không phân biệt hoa thường) hai thư mục này sẽ gộp làm một — vẫn chạy đúng vì các file vẫn nằm đúng đường dẫn, chỉ là hiển thị lộn xộn.

### 3.2. Đổi host tải 3 file runtime (nếu dùng domain riêng)

Khi payload đã leo được kernel, máy tự tải về 3 file runtime qua HTTP:

```
<HOST>/kdfu/tar
<HOST>/kdfu/kloader
<HOST>/kdfu/FirmwareBundles.tar
```

HOST bị hardcode dạng chuỗi C `"www.jjr.one"` ngay bên trong 2 file Mach-O (`KDFU/7/kdfu.b64`, `KDFU/8-9/kdfu.b64`). Chuỗi này nằm sát cạnh chuỗi `"/kdfu/tar"` nên không thể ghi đè bằng chuỗi dài hơn 11 ký tự mà không làm hỏng đường dẫn bên cạnh. Bản live hiện tại đã patch host thành `dfu.kz.ci` (9 ký tự).

Muốn tự host trên domain riêng, tạo một alias ngắn (≤ 11 ký tự) trỏ về host thật rồi patch:

```bash
# ví dụ: bạn sở hữu kzl.io, tạo CNAME k.kzl.io -> kzl-kdfu.pages.dev
python3 tools/patch_kdfu_host.py k.kzl.io
python3 tools/verify_manifest.py --write
```

Alias phải ≤ 11 ký tự (`k.kzl.io` = 9 ký tự ✅, `kzl-kdfu.pages.dev` = 17 ❌).
Tool `patch_kdfu_host.py` đã được kiểm chứng patch → restore byte-perfect (SHA-256 sau restore khớp bản gốc).

## 4. Khác gì so với bản gốc (jjr.one)

- CSS: đường dẫn tương đối (`css/webkit/universal.css`) thay vì tuyệt đối — trang gốc vỡ khi host ở sub-path.
- Ngôn ngữ: tự động theo ngôn ngữ Safari + nút đổi VI/EN, nội dung tiếng Việt / Anh thay vì tiếng Trung.
- Giao diện: thêm badge KZL, nút đổi ngôn ngữ, ô trạng thái, card ghi công, card hướng dẫn sau kDFU.
- Ghi công đầy đủ (CVE, kudima, staturnz/Lyncis, Carbon, kloader, winocm, Odysseus, jjr.one).
- Bổ sung 3 file runtime tại `kdfu/` (bản gốc không đóng gói 3 file này).
- Thêm section giới thiệu + link "Install certs" đặt trước ô kiểm tra thiết bị, kèm profile `KZLVN_Root_CA.mobileconfig` (38 Root CA công khai, không có khóa riêng) cho iOS 9.3.6 có kho Root CA cũ.
- Sửa bug: đổi ngôn ngữ không ghi đè nhãn "Vào chế độ kDFU" (cờ `window.kzlIncompat`).
- Logic exploit (`start()` / `run()`), đường dẫn payload, thứ tự thực thi, `exploit.js` — giữ nguyên 100%, byte-for-byte.
- `index.html` dùng ES5 thuần (var, không arrow function, không template literal, không let/const) để chạy được trên Safari của iOS 7.

## 5. Cách dùng (test trên máy thật)

### 5.1. Chuẩn bị

Máy iOS 32-bit: iPhone 4/4s/5/5c, iPad 2/3/4/mini 1, iPod touch 5 — iOS 7.1 – 9.3.6. (iOS 7.1.x là bản duy nhất exploit iOS 7 hỗ trợ — `check_support()` trong payload kiểm tra đúng `version[0]==7 && version[1]==1`.)
Cắm cáp USB với máy tính trước khi bấm nút.
Mở iTunes (Windows/macOS cũ) hoặc Finder (macOS mới) để sẵn sàng nhận thiết bị.

### 5.2. Các bước

Mở Safari → vào trang KZL (URL bạn đã deploy).
Nếu Safari không mở được hoặc báo cảnh báo bảo mật → bấm link "Cài chứng chỉ gốc (Install certs)" ở phần giới thiệu ở phía trên, cài profile rồi mở lại trang.
Trang phải báo "Thiết bị tương thích" và hiện đúng version iOS.
Bấm "Vào chế độ kDFU".
Trang chuyển sang "Đang vào kDFU...", nút bị khóa.
Đợi vài giây → máy tự tắt rồi khởi động lại.

### 5.3. Dấu hiệu kDFU đã vào thành công

Màn hình máy đen hoàn toàn (không có logo Apple, không có thanh trạng thái).
Máy tính báo thiết bị ở chế độ Recovery / DFU (không phải "normal").
iTunes: tab thiết bị hiện "iPhone đang ở chế độ Recovery" hoặc "DFU mode".
ideviceinfo báo Recovery Mode: true.
⚠️ Trên iOS 9.3.x, iTunes có thể hiển thị "iPhone đã ở chế độ Recovery" — đó là đúng, kDFU (pwned iBSS) cũng báo Recovery.

### 5.4. Nếu KHÔNG vào được kDFU

Safari bị crash / trang trắng: exploit thất bại (WebKit RCE không thành công trên bản iOS cụ thể) → thử lại, hoặc kiểm tra lại version iOS có nằm trong dải hỗ trợ không.
Máy không khởi động lại: mở Safari console trên máy tính để xem lỗi.
Nút báo "Không tải được script": file exploit không tải được → kiểm tra đường dẫn `KDFU/7/exploit.js` / `KDFU/8-9/exploit.js` và Content-Type.

### 5.5. Cách thoát kDFU

Giữ nút Nguồn + Home khoảng 10 giây cho tới khi máy khởi động lại bình thường (màn hình hiện logo Apple).

### 5.6. Sau khi đã ở kDFU thì làm gì

Giữ cáp USB, mở iTunes/Finder.
Chạy futurerestore hoặc Legacy iOS Kit để restore / downgrade.
Tham khảo hướng dẫn đổi version để hạ iOS 8.4.1: https://www.jjr.one/downgrade

### 5.7. Ghi lại kết quả test

**Test máy thật — 02/12/2026: iPhone 4s, iOS 9.3.6, trang dfu.kz.ci — người dùng xác nhận đã vào được kDFU.** Đây là kết quả do người dùng báo; lần kiểm tra độc lập của trợ lý, 3uTools vẫn hiện "Please connect your Apple device" và truy vấn IOUSB trên Mac chưa liệt kê thiết bị Apple/DFU. Chưa có xác nhận USB độc lập trong phiên kiểm tra này.

Bản GitHub Pages dfu.kz.ci ngày 02/12/2026: HTTP và HTTPS đã kiểm chứng 16/16 file mỗi giao thức, runtime tải trực tiếp không redirect. Người dùng đã báo test thành công trên iPhone 4s iOS 9.3.6; xem ghi nhận bên dưới và `docs/GITHUB-PAGES-DEPLOY.md`.

Sau khi test xong, ghi lại: máy nào + iOS nào + kết quả, rồi bổ sung vào mục này.

## 6. Kiểm chứng đã thực hiện

| Hạng mục | Trạng thái |
|---|---|
| 4 file gốc tải về từ jjr.one, đối chiếu kích thước | ✅ khớp 100% (3.180 / 2.203 / 9.495 / 10.181 byte) |
| Phát hiện toàn bộ file payload phụ | ✅ 14 file (11 file trang tải + 3 file máy tải — xem `docs/RESEARCH.md` mục 2) |
| exploit.js giữ nguyên byte-for-byte + license BSD | ✅ |
| .b64 decode được, đúng kích thước nhị phân | ✅ |
| 3 file runtime tải về được, đúng vai trò | ✅ (tar/kloader = Mach-O, FirmwareBundles.tar = tar) |
| Manifest SHA-256 đầy đủ | ✅ `docs/MANIFEST.sha256` |
| Tool patch host: patch → restore byte-perfect | ✅ SHA-256 sau restore khớp bản gốc |
| Giao diện + logic nhận diện trên trình duyệt | ✅ (mô phỏng UA iOS 7.1 / 8.x / 9.x / máy không hỗ trợ) |
| Section giới thiệu + link cài chứng chỉ (đặt trước ô kiểm tra thiết bị) | ✅ — ui_test.py kiểm tra thật: có about-card, href đúng, profile trả 200, thứ tự nằm trước action-card |
| Profile KZLVN_Root_CA.mobileconfig | ✅ 78.344 byte, 38 payload CA công khai, không có khóa riêng |
| Nhãn nút khi đổi ngôn ngữ được giữ nguyên | ✅ |
| Test trên máy iOS thật | ✅ iPhone 4s iOS 9.3.6 — vào kDFU thành công (02/12/2026, mục 5.7) |

## 6b. Tab Jailbreak (Aquila)

Tab thứ hai của trang là hướng dẫn + bản phát hành chính thức của
[Aquila](https://github.com/staturnzz/aquila) (MIT, tác giả staturnzz) — jailbreak untethered
cho iOS 4.3 - 7.1.2. Nội dung tab:

- bảng chọn công cụ theo thiết bị (kDFU hay Aquila), kèm dải iOS của từng công cụ;
- các bước jailbreak, yêu cầu trước khi chạy, lưu ý lần đầu **bắt buộc có cáp USB**;
- link tải `downloads/aquila/aquila_macos_2.1.1.zip` (bản phát hành chính thức, giữ nguyên
  byte-for-byte, SHA-256 ở `downloads/aquila/SHA256SUMS.txt`), kèm link release upstream cho Windows;
- ghi công đầy đủ (staturnzz, TaiG, Kaspersky, comex, planetbeing, evad3rs, g1lbertJB).

Aquila là chương trình **chạy trên máy tính**, không chạy trong Safari — tab này đặt hai công cụ
cạnh nhau để người dùng iOS 7.1.x chọn đúng đường, chứ không gộp hai engine làm một.
Link chia sẻ trực tiếp: `/#jailbreak` và `/#kdfu`.

### 6c. Tự host Lyncis (jailbreak 1 nút)

`jailbreak/lyncis/` và `jailbreak/carbon/` là **bản sao** của https://lyncisjb.com và
https://carbon.sep.lol (tải 22/12/2026), để người dùng bấm một nút ngay trên `dfu.kz.ci`. Lyncis
phát hành theo **GPL-3.0** (Staturnz 2025); Carbon **không nêu giấy phép** — KZL giữ nguyên ghi công
và sẽ gỡ nếu tác giả yêu cầu.

Hai bản sao chỉ khác bản gốc **đúng một dòng mỗi bản**, liệt kê ở `jailbreak/NOTICE.md` cùng hash
sha256 từng file: Lyncis đổi đường dẫn payload từ tuyệt đối sang tương đối (bản gốc dùng
`/resources/jailbreak/...` nên 404 khi đặt dưới sub-path), Carbon đổi redirect iOS 7 về bản sao
nội bộ.

## 7. Ảnh chụp màn hình

Ảnh chụp từ Chromium, với user-agent iOS giả lập và khung hình 320 × 568. Ảnh minh họa giao diện và cách trang nhận diện trình duyệt.

| iOS 7.1 | iOS 9.3.6 |
| --- | --- |
| [Xem ảnh iOS 7.1](docs/screenshot-ios71.png) | [Xem ảnh iOS 9.3.6](docs/screenshot-ios936.png) |

Lưu ý license: `KDFU/7/exploit.js` giữ nguyên header license BSD của kudima. `KDFU/8-9/exploit.js` bản gốc không có header license — bộ bàn giao giữ nguyên byte-for-byte, không tự thêm/bớt dòng nào.

## 8. Cài chứng chỉ gốc

Trang có một card giới thiệu đặt TRƯỚC ô kiểm tra thiết bị:

- link "Cài chứng chỉ gốc (Install certs)" → `KZLVN_Root_CA.mobileconfig` (38 Root CA công khai: DigiCert / GeoTrust / Apple WWDR / ISRG… — chứa chứng chỉ công khai);
- khối giới thiệu: tên, tác giả upstream (Carbon · Lyncis), dải iOS, build id + host;
- đủ cả hai ngôn ngữ Việt/Anh như mọi phần khác.

Chi tiết: `docs/CARBON-SECTION-2026-12-02.md`.

## 9. Lệnh thường dùng

```bash
# kiểm tra bộ bàn giao + xuất manifest
python3 tools/verify_manifest.py --write

# xem host đang hardcode trong payload
python3 tools/patch_kdfu_host.py --check

# đổi host (tối đa 11 ký tự) — tự backup .orig
python3 tools/patch_kdfu_host.py k.kzl.io

# trả về bản gốc
python3 tools/patch_kdfu_host.py --restore

# chạy thử trên máy tính (chỉ xem giao diện + logic nhận diện, KHÔNG chạy exploit)
python3 -m http.server 8080
# mở http://localhost:8080
```
