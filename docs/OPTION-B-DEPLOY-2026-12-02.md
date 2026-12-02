# Option B — dfu.kz.ci — trạng thái bàn giao 02/12/2026

> ⚠️ **Tài liệu lịch sử.** Vướng mắc HTTP/redirect nêu dưới đã được xử lý bằng cách chuyển sang
> GitHub Pages + **Enforce HTTPS = false**. Trạng thái hiện tại xem `docs/GITHUB-PAGES-DEPLOY.md`.

**Chưa hoàn tất kiểm chứng chức năng kDFU.** Website, DNS, HTTPS và payload đã triển khai; runtime HTTP bị redirect HTTPS, không tương thích bộ tải socket trong payload iOS 8–9.

## Địa chỉ và DNS

- Trang chính: https://dfu.kz.ci/
- Cloudflare Pages: https://kzl-kdfu.pages.dev/
- DNSHE: dfu.kz.ci (9 ký tự); CNAME @ → kzl-kdfu.pages.dev; TTL 600 giây.
- Domain đăng ký 02/12/2026 14:21; giao diện báo hết hạn 02/12/2027 14:21 (Asia/Saigon). Cần gia hạn theo quy định DNSHE.

## Kết quả kiểm tra

- Cả hai host HTTPS: 16/16 file HTTP 200, nội dung byte-exact với ZIP deploy.
- Hai exploit giữ nguyên; license BSD và ghi công giữ nguyên.
- Chỉ hai kdfu.b64 trong manifest đổi SHA-256; 14 file còn lại giữ nguyên.
- Binary chỉ đổi vùng chuỗi host sang dfu.kz.ci, kích thước không đổi, toàn bộ byte ngoài vùng host giữ nguyên.
- Patch ngược khôi phục binary byte-perfect; ZIP giữ bản .orig, không đưa bản backup lên hosting.
- KDFU/ và kdfu/ giữ riêng; ZIP không giải nén qua filesystem macOS không phân biệt hoa thường.
- 5 kịch bản UA (iOS 7.1, 8.4, 9.3.6, 6 và desktop) cùng đổi VI/EN đạt kiểm tra logic bằng Node VM với DOM giả lập. Đây không phải mô phỏng Safari hay test máy thật.
- Ba runtime qua HTTP đều trả 301 sang HTTPS, chưa đạt điều kiện tải trực tiếp từ binary.

## Vướng mắc cần giải quyết

Hàm _download_file_socket trong binary iOS 8–9 kết nối cổng 80 (sin_port 0x5000), gửi HTTP/1.0 bằng send/recv và ghi phần sau HTTP header ra file. Không có xử lý chuyển hướng/TLS trong hàm này. Vì vậy HTTPS 200 không đủ để kết luận runtime tải được; phản hồi HTTP 301 hiện tại có thể khiến binary ghi nội dung redirect thay cho runtime.

Cần host phục vụ HTTP 200 trực tiếp cho /kdfu/tar, /kdfu/kloader và /kdfu/FirmwareBundles.tar. Phương án đề xuất để giữ nguyên exploit/binary ngoài host: dùng GitHub Pages custom domain và không bật Enforce HTTPS; vẫn truy cập trang chính bằng HTTPS. Chưa thực hiện chuyển host này.

## SHA-256 mới

- `KDFU/7/kdfu.b64`: `20466ecfcdd05fd21a91c7d9ea5b20acb9e9b20573eba768166a1a1041479a17`
- `KDFU/8-9/kdfu.b64`: `32d29f283db851cab316ccc5c378f275dc304b950f0cba379670d82392c09b30`

## Test máy thật

Chưa thực hiện. Người dùng ghi thiết bị, iOS, kết quả và ngày thử trong README mục 6.7 sau khi xử lý vướng mắc HTTP. Không xác nhận kDFU thành công dựa trên website hoặc mô phỏng UA.

## Bằng chứng

- live-verification-dfu.kz.ci.json: 32 kết quả HTTPS đối chiếu byte.
- http-runtime-verification.json: HTTP headers của ba runtime.
- ui-logic-verification.json: kiểm tra logic UA và VI/EN.
- MANIFEST.sha256: manifest 16 file đã cập nhật.
