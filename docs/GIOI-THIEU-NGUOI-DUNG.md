# KZL Toolkit — giới thiệu cho người dùng

**dfu.kz.ci** là một trang web giúp bạn **jailbreak** hoặc **đưa máy vào kDFU** cho iPhone, iPad và
iPod touch đời cũ (32-bit), **không cần cài gì lên máy tính**. Mở Safari, bấm một nút, đợi máy khởi
động lại là xong.

## Bạn cần gì

- Máy 32-bit: iPhone 3GS → 5c, iPad 1 → 4, iPad mini 1, iPod touch 4 → 5.
- Máy đang chạy được Safari và đã activate (đã vào được màn hình chính).
- Kết nối Wi-Fi hoặc 3G/4G. Không cần cáp, không cần máy tính.

## Ba bước

1. Mở Safari, vào **https://dfu.kz.ci**
2. Trang tự nhận ra máy bạn và hiện **một** nút — bấm nút đó.
3. Đợi 1–2 phút. Máy tự khởi động lại. Nếu là jailbreak, trên màn hình chính sẽ có **Cydia**.

## Máy bạn sẽ làm gì?

| iOS của máy | Bấm nút sẽ được |
| --- | --- |
| 7.1 – 7.1.2 | Jailbreak (Lyncis) — có Cydia, **không mất khi tắt máy** |
| 8.0 – 9.3.6 | Jailbreak (Carbon) — có Cydia. Riêng 9.3.5 / 9.3.6 phải cài thêm gói *untether* thì mới giữ được sau khi tắt máy |
| 4.3 – 7.0 | Cần **Aquila** và một máy tính — trang có sẵn hướng dẫn và bản tải ở tab Jailbreak |
| Muốn hạ iOS, không cần Cydia | Bấm *"Hạ iOS / restore? Dùng kDFU"* → vào chế độ kDFU, rồi cắm cáp chạy futurerestore / Legacy iOS Kit |

## Nếu trang không mở được

Trên iOS 9, Safari có thể báo lỗi bảo mật vì máy còn kho chứng chỉ cũ. Khi đó:

1. Bấm **"Cài"** ở dòng *Chứng chỉ gốc (iOS 9.3.6)* ngay trên đầu trang.
2. Vào **Cài đặt → Cài đặt chung → VPN & Quản lý thiết bị** để cài profile vừa tải.
3. Mở lại trang. Chỉ cần làm một lần.

## Nếu bấm nút mà không được

- **Safari tự tắt hoặc trang tải lại**: chuyện bình thường với jailbreak kiểu này, bấm lại 2–3 lần.
- **Vẫn không được**: tắt hết tab Safari (giữ nút Tab → Xoá tất cả), khởi động lại máy, rồi làm lại.
- **Vừa restore máy xong**: khởi động lại máy một lần trước khi jailbreak.
- Kiểm tra lại đúng phiên bản iOS: *Cài đặt → Cài đặt chung → Giới thiệu*.

## An toàn và giới hạn

- Chỉ dùng cho **máy của bạn**. Jailbreak là thao tác phá khoá hệ thống, hãy sao lưu trước khi làm.
- Trang phục vụ **chính thức các bản phát hành gốc** của tác giả: Lyncis (staturnzz), Carbon
  (@mineekdev & @staturnzdev), Aquila (staturnzz). Không có bản sửa nào bên trong.
- Không nhập mật khẩu Apple ID, không cài profile lạ từ nguồn khác.
- kDFU chỉ để restore / downgrade máy của bạn, không dùng cho mục đích khác.

## Câu hỏi thường gặp

**Jailbreak xong có mất không?**
iOS 7.1.x (Lyncis) thì không — tắt máy mở lại vẫn còn. iOS 8.0–9.3.4 (Carbon) cũng không. Riêng
9.3.5/9.3.6 phải cài thêm gói untether theo hướng dẫn trên trang.

**Có cần máy tính không?**
Jailbreak và kDFU: không. Aquila (iOS 4.3–7.0): có, vì công cụ đó chạy trên máy tính.

**Làm xong muốn quay về máy bình thường thì sao?**
Khôi phục bằng iTunes/Finder, hoặc dùng chức năng gỡ jailbreak trong Aquila Web nếu bạn dùng app
trên máy Mac.

**Máy đang ở kDFU, muốn thoát?**
Giữ nút Nguồn + Home khoảng 10 giây cho tới khi máy khởi động lại bình thường.

**Sao tôi không thấy nút bấm?**
Trang chỉ bật nút khi máy đúng dải hỗ trợ. Mở bằng Safari trên chính máy đó, không mở bằng Chrome
hay trên máy tính.

## Báo lỗi

Mở issue tại https://github.com/kzldev/kzl-kdfu/issues, ghi rõ: model máy, phiên bản iOS, tên công
cụ (Lyncis / Carbon / Aquila / kDFU) và điều gì xảy ra. Che số sê-ri và thông tin tài khoản nếu gửi
kèm ảnh.

---

## Bản ngắn để đăng

> **dfu.kz.ci — jailbreak iPhone/iPad đời cũ bằng một nút, không cần máy tính.**
>
> Mở Safari trên máy 32-bit, vào dfu.kz.ci, bấm nút, đợi máy khởi động lại là có Cydia.
> Hỗ trợ iOS 7.1–7.1.2 (Lyncis) và 8.0–9.3.6 (Carbon). iOS 4.3–7.0 thì cần Aquila + máy tính,
> hướng dẫn có sẵn trên trang. Cần hạ iOS thay vì jailbreak? Bấm "Hạ iOS / restore? Dùng kDFU".
>
> Toàn bộ công cụ của tác giả gốc, phục vụ ngay trên trang — không qua trung gian.
