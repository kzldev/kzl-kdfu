# Luật lịch sử git

Áp dụng cho mọi crew/agent làm việc trong repo này.

- Commit author và committer là **chủ máy (kzldev)**. Không dùng danh tính bot/agent.
- **Cấm** `Co-authored-by:`, `Signed-off-by:`, `Generated-by:`, `Assisted-by:` trỏ tới bot/agent
  trong commit message, PR description hay squash-merge message.
- PR đứng tên chủ máy. Trước khi squash-merge, xoá mọi dòng co-author bot khỏi message.
- Ghi công công cụ/agent ở README hoặc báo cáo bàn giao, **không** ghi vào lịch sử git.

## Kiểm tra trước khi push/merge (phải rỗng)

```bash
git log --format='%an <%ae> %cn <%ce>' <range> | grep -viE '^kzldev ' 
git log --format='%B' <range> | grep -i 'co-authored-by'
git log --format='%B' <range> | grep -iE 'capy|bot\]|generated-by|assisted-by'
```

Repo có sẵn hook `.git/hooks/commit-msg` (tự xoá trailer bot khi tạo commit) và
`.git/hooks/pre-push` (chặn push nếu lịch sử còn dấu bot). Không tắt bằng `--no-verify`.

# Phạm vi làm việc (sandbox)

- Chỉ đọc/ghi trong thư mục việc của task (repo checkout) và những đường dẫn spec nêu rõ.
- Không quét thư mục cá nhân, ảnh, tài liệu, key, token nằm ngoài phạm vi.
- Gặp dữ liệu nhạy cảm: **dừng**, không mở, không chép, không in nội dung — chỉ báo tên đường dẫn.
- Không `find`/`rg` trên `$HOME` để "tìm cho biết"; mọi tìm kiếm phải có lý do nằm trong task và
  giới hạn trong đường dẫn được giao.
- Không đọc credential (`~/.ssh`, `~/.aws`, `gh auth token`, keychain, `.env`). Khi cần gọi API
  GitHub thì dùng `gh api` để nó tự dùng phiên đăng nhập, không tự lấy token ra.
