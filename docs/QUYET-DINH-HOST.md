# Quyết định: máy sẽ tải 3 file runtime từ đâu?

Tóm tắt 1 trang cho sếp — chi tiết kỹ thuật ở `README.md` mục 4 và `docs/RESEARCH.md` mục 4.

---

## Vấn đề cần quyết

Trang web đã xong. Còn **một** quyết định về hạ tầng: khi máy iOS chạy exploit xong, nó tự tải
**3 file runtime** (tổng 3 MB) từ một máy chủ:

```
/kdfu/tar                (bộ giải nén)
/kdfu/kloader            (nạp iBSS đã patch vào RAM)
/kdfu/FirmwareBundles.tar (bundle firmware 32-bit)
```

Địa chỉ máy chủ đó bị **ghi cứng trong file nhị phân** của tác giả gốc — mình **không sửa được
tùy ý**, và giới hạn là **tối đa 11 ký tự**.

## Ba phương án

### Phương án A — Giữ nguyên máy chủ của tác giả gốc
- **Việc phải làm:** không làm gì thêm. Bàn giao ngay.
- **Ưu:** chạy được ngay hôm nay, không rủi ro, không tốn công.
- **Nhược:** trang của ta phụ thuộc máy chủ của bên khác. Nếu bên đó tắt server, trang hỏng.
- **Phụ thuộc:** có (1 máy chủ bên thứ ba).

### Phương án B — Tự host, dùng tên miền ngắn (khuyến nghị cho bản phát hành)
- **Việc phải làm:** có 1 tên miền riêng → tạo 1 tên ngắn trỏ về host thật
  (ví dụ `k.kzl.io` → `kzl-kdfu.pages.dev`), rồi chạy **1 lệnh** để đổi tên miền
  trong file nhị phân.
- **Ưu:** không còn phụ thuộc bên thứ ba, toàn quyền kiểm soát, đổi lại chỉ 1 lệnh.
- **Nhược:** cần 1 tên miền riêng + 1 lệnh patch. Tên ngắn phải **≤ 11 ký tự**
  (`k.kzl.io` = 9 ✅, `kzl-kdfu.pages.dev` = 17 ❌).
- **Phụ thuộc:** không.

### Phương án C — Để máy tự lấy file local (chỉ iOS 7, chưa kiểm chứng)
- **Việc phải làm:** thay 3 file placeholder 12 byte bằng bản thật.
- **Ưu:** không cần mạng tải 3 MB đó nữa.
- **Nhược:** **chỉ dùng được với iOS 7.1**; với iOS 8–9 thì không được (exploit không nạp sẵn
  3 file này xuống máy); và **chưa test trên máy thật** — mới là suy luận từ mã nguồn.
- **Phụ thuộc:** không (iOS 7).

---

## So sánh nhanh

| | A. Giữ nguyên | B. Tên ngắn + 1 lệnh | C. File local |
|---|---|---|---|
| Chạy được ngay | ✅ | cần 1 lệnh | cần test máy thật |
| Phụ thuộc bên thứ ba | ❌ có | ✅ không | ✅ không |
| Công sức | 0 | ~15 phút | ~30 phút + test |
| Áp dụng cho | mọi iOS | mọi iOS | chỉ iOS 7.1 |

## Đề xuất

**Chốt phương án A để test trên máy thật ngay** (không rủi ro, xác nhận được toàn bộ chuỗi
exploit hoạt động đúng trên máy của mình).

**Sau khi test xong, chuyển sang phương án B** trước khi phát hành rộng rãi — đây là bản phát hành
chính thức, không còn phụ thuộc máy chủ của bên thứ ba.

Phương án C để dành: chỉ làm nếu đã chọn B và vẫn muốn giảm băng thông cho người dùng iOS 7.

## Cần gì từ sếp để chốt phương án B

1. Một tên miền ngắn mà KZL sở hữu (≤ 11 ký tự), ví dụ `k.kzl.io`.
2. Xác nhận host thật sẽ là Cloudflare Pages hay GitHub Pages.
