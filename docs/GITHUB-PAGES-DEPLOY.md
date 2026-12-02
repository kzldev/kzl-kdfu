# Option B — GitHub Pages — dfu.kz.ci

Ngày: 02/12/2026. Đã hoàn tất chuyển hosting và kiểm chứng tải HTTP/HTTPS; người dùng báo test kDFU thành công trên iPhone 4s iOS 9.3.6.

## Hosting và DNS

- Website HTTPS: https://dfu.kz.ci/
- Website HTTP: http://dfu.kz.ci/
- Repository: https://github.com/kzldev/kzl-kdfu
- GitHub Pages source: main, thư mục /; .nojekyll giữ nguyên tên file và thư mục.
- CNAME DNSHE: dfu.kz.ci → kzldev.github.io; TTL 600 giây.
- CNAME trong repo: dfu.kz.ci.
- Enforce HTTPS: false, theo yêu cầu cho phép legacy binary tải runtime HTTP trực tiếp.
- Domain hết hạn theo DNSHE: 02/12/2027 14:21 (Asia/Saigon); cần gia hạn theo quy định nhà cung cấp.

## Kiểm chứng

- 16/16 file qua HTTP và 16/16 file qua HTTPS: HTTP 200, không theo redirect, khớp byte-for-byte với ZIP triển khai.
- Chứng chỉ HTTPS được curl kiểm tra bình thường, không bỏ qua xác minh TLS.
- Hai exploit.js giữ nguyên kích thước 9.495 / 10.181 byte và hash gốc.
- Ba runtime giữ nguyên kích thước 1.192.096 / 52.064 / 1.762.816 byte và hash gốc.
- KDFU/ và kdfu/ tồn tại riêng trong Git tree và trên host.
- Hai kdfu.b64 chỉ đổi vùng chuỗi host thành dfu.kz.ci; toàn bộ byte ngoài vùng host giữ nguyên. Patch ngược khôi phục binary byte-perfect.
- Manifest 16 file đã cập nhật: chỉ hai payload đổi hash, 14 file còn lại giữ nguyên.
- License BSD kudima, ghi công và logic exploit giữ nguyên.
- Kiểm tra logic bằng Node VM: iOS 7.1/8.4/9.3.6, iOS 6, desktop và VI/EN. Đây không phải Safari thật.

## SHA-256 payload sau patch

- `KDFU/7/kdfu.b64`: `20466ecfcdd05fd21a91c7d9ea5b20acb9e9b20573eba768166a1a1041479a17`
- `KDFU/8-9/kdfu.b64`: `32d29f283db851cab316ccc5c378f275dc304b950f0cba379670d82392c09b30`

## Test máy thật

**Test máy thật — 02/12/2026:** iPhone 4s, iOS 9.3.6, trang dfu.kz.ci. Người dùng xác nhận đã vào được kDFU. Đây là kết quả do người dùng báo; lần kiểm tra độc lập của trợ lý, 3uTools vẫn hiện “Please connect your Apple device” và truy vấn IOUSB trên Mac chưa liệt kê thiết bị Apple/DFU. Chưa có xác nhận USB độc lập trong phiên kiểm tra này.

## Tài liệu lịch sử

Cloudflare Pages từng phục vụ HTTPS thành công nhưng chuyển HTTP sang HTTPS, không phù hợp download_file_socket của payload iOS 8–9. Các báo cáo Pages/HTTP cũ chỉ là lịch sử và đã được thay thế bởi báo cáo GitHub Pages này.

Chi tiết HTTP/HTTPS: github-final-verification.json. Manifest: MANIFEST.sha256.
