# Báo cáo nghiên cứu sâu — trang web enter kDFU (kiểu jjr.one/kdfu)

Ngày nghiên cứu: 01–02/12/2026 · Mục tiêu: bàn giao trang KZL kDFU
Tài liệu đặc tả gốc: `../SPEC-kzl-kdfu.md`

---

## 1. Trang tham khảo — đã kiểm chứng thật

| Tài nguyên | URL | HTTP | Kích thước | SHA-256 |
|---|---|---|---|---|
| HTML chính | https://www.jjr.one/kdfu/ | 200 | 3.180 | `76dc56fd64196698ea58ac08272bd7f3589e48c7648f5d41e22a80c6ccca59be` |
| CSS | https://www.jjr.one/css/webkit/universal.css | 200 | 2.203 | `8782ce5d0118580bce540e181f9ed76e955b7813940c56fb782018176d46d50d` |
| Exploit iOS 7 | https://www.jjr.one/kdfu/KDFU/7/exploit.js | 200 | 9.495 | `bb6d7e119624e3e2a0e344e6a76913fc1bf4c09b28a8469dd291b52d73114e99` |
| Exploit iOS 8–9 | https://www.jjr.one/kdfu/KDFU/8-9/exploit.js | 200 | 10.181 | `6336cb39efee2a8e3c56f70e154c746d6573c1acd4eb26ef9f2f473f7df2fd63` |

Trang gốc chỉ có 4 dòng nội dung: tiêu đề `kDFU Mode`, dòng `基于 Lyncis/Carbon 修改而来`,
dòng `支持 iOS 7.1 - 9.3.6 (32位设备)`, tác giả `鸡精人`, cùng 1 link ra ngoài tới
`https://www.jjr.one/downgrade`.

---

## 2. Bản đồ đầy đủ file — 14 file, không sót

Đặc tả yêu cầu `"Không được bỏ sót file nào"`. Dưới đây là toàn bộ file, lần theo từng hàm
tải payload trong hai file exploit.

### 2.1. Nhóm do TRANG tải (trình duyệt tải, dùng để thiết lập exploit)

| # | Đường dẫn | Kích thước file | Sau decode | Ai tải | Vai trò |
|---|---|---|---|---|---|
| 1 | `KDFU/7/exploit.js` | 9.495 | — | `<script>` động | WebKit exploit iOS 7.1 (hàm vào `start()`) |
| 2 | `KDFU/7/loader.b64` | 1.264 | 948 | `Data.load("loader.b64")` | Shellcode ARM (magic `00bf7847`) |
| 3 | `KDFU/7/kdfu.b64` | 97.024 | 72.768 | `Data.load("kdfu.b64")` | **Mach-O 32-bit ARM** — payload kDFU cho iOS 7 |
| 4 | `KDFU/7/tar.b64` | 16 | 12 | `Data.load("tar.b64")` | *placeholder* (`by 鸡精人`) |
| 5 | `KDFU/7/kloader.b64` | 16 | 12 | `Data.load("kloader.b64")` | *placeholder* |
| 6 | `KDFU/7/FirmwareBundles.tar.b64` | 16 | 12 | `Data.load(...)` | *placeholder* |
| 7 | `KDFU/8-9/exploit.js` | 10.181 | — | `<script>` động | WebKit exploit iOS 8–9 (hàm vào `run()`) |
| 8 | `KDFU/8-9/loader8.b64` | 648 | 484 | `wkloader.download("loader8.b64")` | Shellcode ARM cho iOS 8 |
| 9 | `KDFU/8-9/loader9.b64` | 728 | 544 | `wkloader.download("loader9.b64")` | Shellcode ARM cho iOS 9 |
| 10 | `KDFU/8-9/patch.b64` | 584 | 436 | `wkloader.download("patch.b64")` | Patch bypass JIT protection (chỉ iOS 9) |
| 11 | `KDFU/8-9/kdfu.b64` | 128.544 | 96.408 | `wkloader.download("kdfu.b64")` | **Mach-O 32-bit ARM** — payload kDFU cho iOS 8–9 |

Ba file `.b64` placeholder ở nhóm iOS 7 decode ra đúng 12 byte:
`627920e9 62796e8b 8bb5cbb2 bcea` = UTF-8 của `by 鸡精人` — tức là tác giả trang gốc **cố ý
thay bằng placeholder**, vì payload sẽ tải bản thật từ mạng (mục 4).

### 2.2. Nhóm do MÁY tải (payload tải sau khi đã leo kernel)

| # | Đường dẫn trên web server | Kích thước | Loại | Vai trò |
|---|---|---|---|---|
| 12 | `/kdfu/tar` | 1.192.096 | Mach-O universal (armv7k + armv7 + arm64) | Bộ giải nén tar chạy được trên máy |
| 13 | `/kdfu/kloader` | 52.064 | Mach-O armv7 | winocm `kloader` — nạp iBSS đã patch vào RAM |
| 14 | `/kdfu/FirmwareBundles.tar` | 1.762.816 | POSIX tar | Bundle firmware 32-bit (chứa `iBSS` đã patch) |

> Ba file này **không có trong bộ của trang gốc** — nhưng payload bắt buộc cần chúng.
> Bộ bàn giao KZL đã **bổ sung đủ 3 file** tại `kdfu/`.

**Tổng cộng: 14 file bắt buộc** = 11 file do trang tải (2 file exploit.js + 9 file payload) + 3 file do máy tải về. Không được bỏ sót file nào.

---

## 3. Chuỗi tấn công đầy đủ

### 3.1. Tầng 1 — WebKit RCE (CVE-2018-4125)

Cả hai file exploit dùng **cùng một primitive**: ghi ngoài mảng (OOB write) trên heap
JavaScriptCore rồi tạo fake object để đọc/ghi bất kỳ địa chỉ nào trong tiến trình WebKit.

**iOS 7 (bản rewrite của staturnz, dựa trên PoC của kudima):**
- `Memory.create_oob_array()`: so sánh `1.1` với object có `toString` ghi đè `array[1000]` →
  mảng bị mở rộng ngoài vùng nhớ → có thể ghi OOB.
- `Memory.init_rw()`: xịt heap (`gc_array` 0x400 × 0x4000) để ổn định địa chỉ, dựng
  `fake_obj_store`/`struct_leak` để **lộ địa chỉ JSCell**, rồi dựng `rw0_main` để có
  `read32()/write32()` tùy ý.
- Kiểm tra tự thân: ghi `0x41414141` rồi đọc lại — nếu khác thì dừng.

**iOS 8–9 (bản của Carbon-style loader):**
- `wkloader.init()` dùng cùng ý tưởng OOB nhưng thêm bảng offset theo version
  (`fake_obj_type`, `rw_obj_type`, `butterfly`, `shc_padding`, `m_executable`,
  `m_jitCodeForCall`) và số lần xịt heap phụ thuộc version:
  **8.000** (iOS 8), **40.000** (iOS 9.0–9.2), **200.000** (iOS 9.3+).
- Có vòng lặp `while(1)` cho tới khi tìm được địa chỉ ổn định (`< 0x000fffff`).

### 3.2. Tầng 2 — Từ WebKit sang code thực thi

**iOS 7:** `run_exploit()` tạo một hàm JS để JIT, đọc địa chỉ code đã JIT bằng chính primitive
đọc, rồi **chép shellcode `loader.b64` vào vùng code JIT** và gọi nó. Trước khi gọi, nó dựng
một "info struct" tại `jit_addr - 0x40` chứa magic `0x13371337` + 5 cặp (con trỏ, kích thước)
cho `kdfu / tar / kloader / bundles` — đó là cách shellcode biết payload nào để ghi xuống máy.

**iOS 8–9:** `wkloader.exec(target)` làm tương tự: JIT 1 hàm JS → đọc `m_executable` →
`m_jitCodeForCall` → tính địa chỉ shellcode `(m_jitCodeForCall & 0xfffff000) + shc_padding`
(`0x60000` cho iOS 8, `0x20000` cho iOS 9) → chép `loader8/9.b64` vào đó → gọi.
Riêng iOS 9 còn dùng `patch.b64` để mở vùng nhớ đang bị bảo vệ.

### 3.3. Tầng 3 — Leo lên kernel, lấy root

Payload Mach-O (file `kdfu.b64`) làm phần việc này:

**iOS 7** — log trong binary:
`[KDFU] Escalating to root...` → `[KDFU] Applying AMFI bypass...`
(đây là đường nâng privilege dạng `sock_port_legacy2`, không cần jailbreak sẵn).

**iOS 8–9** — binary có **patchfinder đầy đủ của Carbon**:
`_find_tfp0_patch`, `_find_cs_enforcement_disable_kernel`, `_find_mount`/`_find_mount_84`/`_find_mount_90`,
`_find_vm_map_enter_patch_84/90`, `_find_vm_fault_enter_patch_84`, `_find_p_bootargs`,
`_find_sb_patch`, `_find_PE_reboot_on_panic`, `_find_flush_dcache` …
và các primitive ghi: `_kwrite8/16/32`, `_kwrite_buf`, `_physwrite32`, `_patch_bootargs`.

Log quan sát được trong binary:
`--- KDFU Bootstrapper Starting ---` → `[+] System privileges: Root` →
`[*] Remounting rootfs for KDFU operations...` → `[+] RootFS is now R/W.` →
`[*] Starting KDFU Module...` → `[+] Sandbox nuked. AMFI patched.` →
`[*] running patchfinder` / `[*] running kernelpatcher`.

Tức là: **tự leo kernel từ WebKit → tự lấy root → tự vá kernel/AMFI → remount rootfs R/W.**

### 3.4. Tầng 4 — Vào kDFU (pwned iBSS)

1. Payload tải 3 file runtime qua **BSD socket + HTTP/1.0**:
   `GET %s HTTP/1.0` / `Host: %s` / `Connection: close` / `User-Agent: KDFU/1.0` (iOS 8–9)
   hoặc `User-Agent: KDFU/2.0` (iOS 7), tải về `/tmp/tar`, `/tmp/kloader`, `/tmp/FirmwareBundles.tar`.
2. Giải nén `FirmwareBundles.tar` → `/tmp/FirmwareBundles`.
3. `_find_matching_bundle` chọn đúng bundle theo thiết bị → log `[+] Match: %s`
   (nếu không khớp: `No matching bundle found for this device`).
4. Lấy file `%s/iBSS` trong bundle đó — **iBSS đã patch** (bỏ kiểm tra chữ ký).
5. Chạy `kloader` với file iBSS đó:
   - iOS 7: `[KDFU] Launching kloader with %s`
   - iOS 8–9: `[KDFU] Executing kloader...` (qua `posix_spawn`)
6. `kloader` (winocm `ios-kexec-utils`, bản Odysseus) **nạp iBSS đã patch vào RAM và bootstrap nó**
   → thiết bị khởi động lại vào **DFU với iBSS đã pwn** ⇒ **không cần bấm nút nguồn**.

### 3.5. Chuỗi tóm tắt

```
Safari (iOS 32-bit)
  └─ CVE-2018-4125  →  OOB write  →  fake JSCell  →  read32/write32
       └─ ghi shellcode vào JIT code  →  thực thi trong sandbox WebKit
            └─ kernel exploit (sock_port_legacy2 / patchfinder)  →  root
                 └─ remount rootfs R/W, patch kernel + AMFI
                      └─ tải tar / kloader / FirmwareBundles.tar
                           └─ giải nén, chọn bundle đúng máy, lấy iBSS đã patch
                                └─ kloader <iBSS>  →  reboot vào kDFU (pwned iBSS)
```

---

## 4. Phát hiện quan trọng: host tải file runtime bị hardcode

Cả 2 payload Mach-O đều chứa chuỗi C `www.jjr.one` trong `__cstring` (iOS 7: vmaddr
`0x0000fc5d`; iOS 8–9: vmaddr `0x0001330c`), dùng cho cả `gethostbyname()` lẫn header
`Host:` và đường dẫn tải file.

Vị trí chuỗi: **ngay sát trước** chuỗi `/kdfu/tar` (iOS 7) / `/kdfu/FirmwareBundles.tar` (iOS 8–9).
Vì các chuỗi này nằm sát nhau trong `__cstring` (không có padding), **không thể ghi đè bằng
chuỗi dài hơn 11 ký tự** mà không làm hỏng đường dẫn bên cạnh.

Đã thử dịch chuyển chuỗi (relocation) bằng cách dịch ngược tham chiếu trong code: đã phân tích
Mach-O 32-bit ARM (LC_SEGMENT/LC_SYMTAB/LC_DYSYMTAB, `__cstring`/`__const`/`__cfstring`),
quét mọi pattern lệnh Thumb-2/A32 (MOVW/MOVT/ADR/ADD-PC/LDR-literal) — nhưng **không tìm được
tham chiếu PC-relative tới chuỗi host** (địa chỉ tuyệt đối cũng không xuất hiện trong file).
Do không có disassembler ARM sẵn có trong môi trường (và không cài được capstone — PyPI bị chặn),
việc dịch chuyển an toàn không khả thi trong phạm vi đợt này.

⇒ Giải pháp đã bàn giao: **`tools/patch_kdfu_host.py`** thay chuỗi **tại chỗ** (giữ nguyên độ
dài slot), giới hạn **≤ 11 ký tự**, có kiểm tra byte-diff và backup/restore byte-perfect.

**Khuyến nghị thực tế:** dùng một **alias ngắn** trỏ về host thật
(vd: `k.kzl.io` → CNAME → `kzl-kdfu.pages.dev`) rồi chạy 1 lệnh patch.

---

## 5. Đối chiếu với mã nguồn gốc công khai

### 5.1. Lyncis — https://github.com/staturnzz/lyncis (branch `main`)

Cây thư mục repo: `common/`, `exploit/`, `installer/`, `loader/`, `resources/`, `untether/`.

| Điểm | Đối chiếu |
|---|---|
| README Lyncis | *"Visit https://lyncisjb.com on your device, Press 'Jailbreak'"* — **đúng cùng mô hình JailbreakMe-style** mà trang này dùng |
| Credits trong README Lyncis | staturnz, kok3shidoll, Clarity, **kudima — original JS exploit**, **WanderingGlitch — CVE-2018-4125**, Ned Williamson — CVE-2019-8605 → **khớp với header trong `KDFU/7/exploit.js`** |
| `exploit/src/*.c` | Lyncis có C code cho phần exploit/kernel; **trang jjr.one đã chuyển phần JS thành bản chạy trong trình duyệt** |
| `installer/`, `untether/` | Lyncis gốc **cài jailbreak** (Cydia); bản jjr **không cài jailbreak** mà chuyển thẳng sang kDFU ⇒ đây là **thay đổi lớn nhất** so với gốc |

### 5.2. PoC CVE-2018-4125 của kudima
Header của `KDFU/7/exploit.js` giữ nguyên: *"CVE-2018-4125 by WanderingGlitch"*,
*"Original exploit poc by kudima"*, *"Exploit rewrite and expanded support by staturnz"*,
kèm **license BSD đầy đủ (Copyright 2020, github.com/kudima)** — đúng yêu cầu mục 4.

### 5.3. Carbon
Payload iOS 8–9 chứa **patchfinder của Carbon** (đã đối chiếu tên hàm và chuỗi log ở mục 3.3).

### 5.4. Về giấy phép của hai file exploit

§KDFU/7/exploit.js§ (nhánh iOS 7) là bản **rewrite của staturnz dựa trên PoC của kudima** nên
**có giữ nguyên** header license BSD của kudima (Copyright 2020, github.com/kudima) — bộ bàn giao
giữ nguyên 100%, đã kiểm chứng bằng §tools/verify_manifest.py§.

§KDFU/8-9/exploit.js§ (nhánh iOS 8–9) **bản gốc trên jjr.one không có header license nào** —
nó là loader kiểu Carbon (§wkloader§ + patchfinder). Bộ bàn giao giữ nguyên bản gốc
**byte-for-byte** (SHA-256 khớp), tức là **không tự ý thêm hay bỏ bất kỳ dòng license nào**.
Nếu bản đó thực sự chứa code của kudima thì license BSD vẫn được áp dụng — và file iOS 7
đã minh hoạ đầy đủ cách giữ license đó.

### 5.5. Các thay đổi của trang jjr.one so với gốc
1. `check_support()` (từ Lyncis) đổi nút `jailbreakBtn` thành trạng thái *"Unsupported"* —
   nhưng **ID nút của trang jjr là `runBtn`**, không phải `jailbreakBtn` ⇒ nếu chạy trên
   **iOS 7.0/7.2** (không phải 7.1) thì `check_support()` sẽ ném lỗi `TypeError` vì
   `getElementById("jailbreakBtn")` trả về `null`. **Đây là bug sẵn có của bản gốc.**
   (Bản KZL giữ nguyên logic này để không lệch exploit.)
2. Thay "cài jailbreak" bằng "vào thẳng kDFU" ⇒ payload Mach-O kdfu là **bản riêng**,
   không nằm trong repo Lyncis công khai.
3. Ba file runtime bị **thay bằng placeholder 12 byte** ⇒ payload buộc phải tải từ server
   của tác giả (mục 4).
4. Loader JS đổi đường dẫn từ hosting gốc sang `./KDFU/...` và CSS từ đường dẫn tuyệt đối
   `/css/webkit/universal.css`.

---

## 6. Trả lời 2 câu hỏi của đặc tả

### (a) Máy có cần jailbreak trước không?

**KHÔNG.** Chuỗi tấn công tự leo lên kernel:
- WebKit RCE (CVE-2018-4125) → ghi bất kỳ trong tiến trình Safari →
- chạy shellcode → **kernel exploit** (sock_port_legacy2 cho iOS 7; patchfinder/tfp0 của
  Carbon cho iOS 8–9) → **root** → remount rootfs R/W, patch AMFI →
- nạp iBSS đã patch bằng `kloader` → **kDFU**.

Điều kiện duy nhất: **Safari phải chạy được exploit trên đúng bản iOS** (iOS 7.1.x cho nhánh
7; iOS 8.0–9.3.6 cho nhánh 8–9). Không cần tweak, không cần jailbreak trước.

*Lưu ý:* payload iOS 7 có `check_support()` chỉ chấp nhận đúng `7.1.x`.

### (b) Sau khi vào kDFU thì máy ở trạng thái nào, dùng tiếp công cụ gì?

**Trạng thái:**
- Máy ở **DFU mode với iBSS đã pwn** (gọi là *kDFU* / *pwned DFU*), màn hình **đen hoàn toàn**.
- iBSS đã patch = đã bỏ kiểm tra chữ ký ⇒ **restore được blob không hợp lệ / không cần blob**,
  đúng thứ Legacy iOS Kit cần để hạ iOS 8.4.1 xuống 6.1.3/7.x.
- **Phải giữ cáp USB cắm máy tính** — DFU là chế độ USB-only.
- Đây **không phải** pwned DFU kiểu checkm8 (A11+): không có shell, chỉ dùng để restore.

**Dùng tiếp với:**
- **futurerestore** (bản LukeZGD) — độc lập, hoặc
- **Legacy iOS Kit** — bọc futurerestore + có sẵn tiện ích *"Enter pwned iBSS/kDFU mode"*,
  tức là **làm đúng việc mà trang này làm**, nhưng thực hiện qua SSH trên máy đã jailbreak.
- `ipwnder` là cho pwned DFU kiểu checkm8 (A11+) ⇒ **không dùng được cho 32-bit**, không nên
  nhắc tới cho dải này.

**Thoát kDFU:** giữ Nguồn + Home ~10 giây cho tới khi máy khởi động lại bình thường.

---

## 7. Section giới thiệu + cài chứng chỉ (mirror carbon.sep.lol)

> Yêu cầu: *"thêm 1 phần trước cả khi check thiết bị giống với bên carbon sep lol"*.

### 7.1. Trang tham khảo đã đọc thật

- Tải HTML gốc của `https://carbon.sep.lol/` → `research/carbon-sep-lol.html` để đối chiếu tỉ lệ.
- Cấu trúc trước nút Run của Carbon:
  1. link `<a href="beeg.mobileconfig">Install certs</a>` — link cài profile chứng chỉ;
  2. khối *about*: tên dự án, tác giả upstream, dải iOS hỗ trợ, build id (hash `8a7b36d`).
- Cả hai nằm trong một card đặt **trước** card hành động; link cài certs ở trên, khối about ở dưới.

### 7.2. Cấu trúc đã thêm

Card `about-card` đặt **giữa `header-card` và `action-card`** (tức là trước bước kiểm tra thiết bị),
gồm: link "Cài chứng chỉ gốc (Install certs)" → `KZLVN_Root_CA.mobileconfig`, khối about
(tên · tác giả upstream Carbon (@mineekdev & @staturnzdev) · Lyncis (@staturnzdev) · dải iOS
7.1–9.3.6 32-bit · build id + host), và một dòng giải thích khi nào cần cài profile.
Khóa i18n mới `installCerts`, `installCertsHint`, `aboutTitle`, `aboutAuthors`,
`aboutSupport`, `aboutBuild` — có đủ VI/EN.

### 7.3. Phân tích profile `KZLVN_Root_CA.mobileconfig`

| Thuộc tính | Giá trị |
|---|---|
| Kích thước / SHA-256 | 78.344 byte / `067cd81a8d01df8d6c62bec613c48e4851281909023cf9f39c5a9c9537579059` |
| Định dạng | CMS SignedData (DER) bọc plist — đúng chuẩn `.mobileconfig` |
| Số payload | 38, tất cả `com.apple.security.pkcs1` |
| Nội dung | Root CA công khai: DigiCert (Global Root G2/G3, High Assurance EV), GeoTrust (Primary CA, G2, G3), Apple WWDR CA G5/G6, Apple WWDR MP CA 1 G1, ISRG… |
| Khóa riêng | **KHÔNG có** — không tồn tại byte `PRIVATE KEY` trong toàn bộ file |

⇒ Chỉ là tập Root CA công khai ⇒ host công khai an toàn, không phải backdoor. Cần cho iOS 9.3.6 vì
kho Root CA của máy đã cũ (Safari có thể từ chối chứng chỉ của host).

### 7.4. Bug thật phát hiện khi làm section này

Đổi ngôn ngữ ở trạng thái thiết bị không tương thích làm `applyLang()` ghi đè nhãn nút bằng
`btnStart`. Đã sửa bằng cờ `window.kzlIncompat`: `applyLang()` bỏ qua nút khi
`window.kzlBusy || window.kzlIncompat`; `toggleLang()` ghi lại nhãn `btnIncompat` sau khi đổi
ngôn ngữ. Áp dụng cho cả Option B và bản gốc. Không đụng logic exploit.

---

## 8. Kiểm chứng đã thực hiện / chưa thực hiện

**Đã kiểm chứng (tĩnh):**
- 4 file gốc tải về, kích thước khớp 100% với đặc tả.
- Truy vết **toàn bộ** 14 file payload (không sót) từ các hàm
  `Data.load()`, `download_resources()`, `wkloader.download()`.
- Magic number / loại file của từng payload (Mach-O 32-bit ARM, shellcode ARM, tar, placeholder).
- Phân tích chuỗi trong 2 payload Mach-O → xác nhận đầy đủ chuỗi tấn công, cơ chế kDFU
  (patchfinder, AMFI, remount, kloader, iBSS) và host hardcode.
- `exploit.js` giữ nguyên byte-for-byte, đủ license BSD của kudima.
- Tool patch host: **patch → restore byte-perfect** (SHA-256 khớp bản gốc).
- Giao diện + logic nhận diện: test trên Chromium với UA giả lập iOS 7.1 / 8.x / 9.x / máy
  không hỗ trợ.

- Section giới thiệu + link cài chứng chỉ: đặt **trước** ấn thiệu, đủ i18n VI/EN — kiểm tra thực tế
  bằng `ui_test.py` (có card, href đúng, profile trả 200, thứ tự đặt trước `action-card`).
- Profile `KZLVN_Root_CA.mobileconfig`: 78.344 byte, 38 payload CA công khai, **không có khóa riêng**.

**Chưa kiểm chứng:**
- ❌ **Chưa test trên máy iOS thật** (không có máy trong môi trường thực thi).
- ❌ Chưa xác nhận hành vi `access()` (phương án C — tự lấy file local) trên máy thật.
- ❌ Chưa xác nhận máy có tải được từ host thay thế sau khi patch (cần test máy thật).
