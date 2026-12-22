# Jailbreak mirror — nguồn, giấy phép, hash

## Có gì ở đây

| Thư mục | Công cụ | Dải iOS | Trạng thái |
| --- | --- | --- | --- |
| `lyncis/` | Lyncis (JailbreakMe-style, untethered) | 7.1 – 7.1.2 | bản sao đầy đủ, **sửa đúng 1 dòng** (xem dưới) |
| `carbon/` | Carbon | 8.0 – 9.3.6 | bản sao đầy đủ, **sửa đúng 1 dòng** (redirect về Lyncis nội bộ) |

## Nguồn

- Lyncis: https://lyncisjb.com/ — tải ngày **2026-12-22** (Asia/Saigon). Mã nguồn: https://github.com/staturnzz/lyncis
- Carbon: https://carbon.sep.lol/ — tải cùng ngày. Không tìm thấy kho công khai; tác giả @mineekdev & @staturnzdev.

## Giấy phép

- **Lyncis**: GPL-3.0, `Copyright (C) 2025 Staturnz`. Toàn văn giữ nguyên ở `lyncis/resources/license.html`.
  GPL cho phép sao chép và sửa, với điều kiện giữ giấy phép và **ghi rõ thay đổi** — thay đổi duy nhất
  được liệt kê dưới đây. Mã nguồn tương ứng: kho upstream dẫn trên.
- **Carbon**: trang gốc **không nêu giấy phép** và không có kho công khai. KZL sao lưu theo yêu cầu của
  chủ dự án, giữ nguyên ghi công tác giả; nếu tác giả yêu cầu gỡ, xoá thư mục `carbon/` và trả nút về
  link `https://carbon.sep.lol/`.

## Thay đổi so với bản gốc (không có thay đổi nào khác)

1. `lyncis/resources/jailbreak/exploit.js`, dòng 205:
   `var location = "/resources/jailbreak/" + item;` → `var location = "resources/jailbreak/" + item;`
   Lý do: bản gốc dùng đường dẫn tuyệt đối từ gốc tên miền, nên khi đặt dưới `/jailbreak/lyncis/`
   thì payload 404. Đổi sang đường dẫn tương đối để chạy đúng ở mọi sub-path.
2. `carbon/index.html`, dòng redirect iOS 7:
   `window.location.replace("http://lyncisjb.com")` → `window.location.replace("../lyncis/")`
   Lý do: giữ người dùng trong bản sao nội bộ thay vì đẩy sang tên miền khác.

## Hash của bản sao (sha256, kích thước, đường dẫn)

```
1fdbbe4b4571ede657ce4a792434fbef94c052c043e4ef992e905d8a68ced281     80890  jailbreak/carbon/beeg.mobileconfig
94294ffaa048f6dfe9d6fa7ae9c22b435d90b84eb2acaecf4dd73339f58605a1      3318  jailbreak/carbon/index.html
0dae49507a16c4b682d16790a620b69842ec4b8f51844de5a76b37c7956ff66d    142264  jailbreak/carbon/jber.b64
4cb88a84e0eeb8ee987a67009654ca83ac0786af66e13af20c4c4035acd59015       648  jailbreak/carbon/loader8.b64
16f603d349a4fc7e3a0c9793125087683e1e9a2a526c1810d46da5e26efaed8f       728  jailbreak/carbon/loader9.b64
fc192e2c5685b1a6b6fe4d5fa029367d98e0f874450a559f9707e4041e73d6c2       584  jailbreak/carbon/patch.b64
0461cf369cb034bcae2cee21ab239121887c0311c3390b548e9cd37c31cb23a7     10072  jailbreak/carbon/wkloader.js
069cfbf37e1f3d0e7ae619517e1feadc8e16113bd9058626d0ed286154c9e1b5      1389  jailbreak/lyncis/index.html
4c1c9868cb528605e0cbe1e63f6af12cc6691c1caaf59bcab4384dcb36117e2a      1307  jailbreak/lyncis/resources/credits.html
baef39118864043c2e0ea960536f5e46bb9d2f524877b8d08bc6b541e6bf7581  30201176  jailbreak/lyncis/resources/jailbreak/bootstrap.tar.b64
5abddabcb18ef931a7a391cac17cabceafdc7a03bb70d685187e4057b75a8aee     10332  jailbreak/lyncis/resources/jailbreak/exploit.js
aced73ae8d0f9004e08433b319ae58e5977384406dc524a55bd8a7a6769576bb     97856  jailbreak/lyncis/resources/jailbreak/installer.b64
329004fc55d9c6dc3fefbe1624d83658b6706f8cb8c378acc6ae1b1e6acd34ff      1724  jailbreak/lyncis/resources/jailbreak/loader.b64
b5b27e1566f0301ad356ec308d12f1fd2a696344164d97bee6e078960eeb0a60    163840  jailbreak/lyncis/resources/jailbreak/lyncis.tar.b64
4aa0beb156ff1e7332718783e5d43b8dbe25fd8448b803ddd206b8083a22e964    432384  jailbreak/lyncis/resources/jailbreak/tar.b64
39bb996f92c59e12ec9b6e6124580c24ea8ee97707d9727ccd4795d831d7e868     33099  jailbreak/lyncis/resources/license.html
828f413f0382d42ce4773fc37a5ce66100cda395eccb60615b261fff496a4b4b       565  jailbreak/lyncis/resources/script.js
7bdd713273eec6acd424d81c929edad417c15a828d76da0a7e4065aecec585a3      6910  jailbreak/lyncis/resources/style.css
```

## Vì sao Lyncis chạy được trên máy chủ này

Lyncis và kDFU dùng chung một primitive WebKit (CVE-2018-4125) — bằng chứng: `loader8.b64`,
`loader9.b64`, `patch.b64` của Carbon trùng **từng byte** với `KDFU/8-9/`. Khác biệt chỉ ở payload
Mach-O cuối: kDFU nạp iBSS đã patch, Lyncis/Carbon nạp bộ cài jailbreak kèm untether.

Carbon tải payload bằng đường dẫn **tương đối** (`wkloader.download("jber.b64")`), nên chạy đúng
ngay dưới `/jailbreak/carbon/` mà không cần sửa gì.
