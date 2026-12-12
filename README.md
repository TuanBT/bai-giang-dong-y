# Chép lời bài giảng Đông y

Các bộ bài giảng từ kênh [Cổ Y Ký](https://www.youtube.com/@Coyky), chuyển thành chữ và sắp thành trang web tra cứu. Hiện có hai bộ (thầy Ni Hải Hạ, cũng viết Nghê Hải Hạ):

| Bộ | Quy mô | Trên web | Phần biên soạn (mục lục, ý chính, chuyên đề, thuật ngữ) |
| --- | --- | --- | --- |
| Hoàng Đế Nội Kinh | 29 bài, khoảng 14 giờ | thư mục `noi-kinh/` | có |
| [Thần Nông Bản Thảo Kinh](https://www.youtube.com/playlist?list=PLfcKviJWADw4) | 60 tập, khoảng 30 giờ | thư mục `than-nong/` | có: 10 chuyên đề, mục lục và ý chính của 60 tập, 606 mục tra cứu (vị thuốc, bài thuốc, bệnh chứng...) |

**Xem web:** <https://tuanbt.github.io/bai-giang-dong-y/>

> Chữ được chép tự động và chưa hiệu đính, có thể sai tên huyệt, vị thuốc, liều lượng
> hoặc thuật ngữ. Nội dung chỉ để học tập, tham khảo, không thay thế việc thăm khám,
> chẩn đoán, kê đơn hay điều trị của người có chuyên môn.

## Trong kho này

| Thư mục | Nội dung |
| --- | --- |
| `docs/` | Trang web tĩnh. `index.html` là trang chủ liệt kê các bộ; mỗi bộ một thư mục (`noi-kinh/`, `than-nong/`...); `assets/` dùng chung. Bộ đã biên soạn (Nội Kinh, Thần Nông) có Bắt đầu, Chuyên đề, Bài giảng (trang từng bài kèm video), Tra cứu (thuật ngữ và tìm kiếm có hoặc không dấu); bộ chưa biên soạn chỉ có các tập kèm video và tra cứu lời giảng. `manifest.webmanifest`, `sw.js` và `assets/icons/` để cài trang như app (xem dưới) Đường dẫn cũ của Nội Kinh (`docs/bai/05.html`...) là trang chuyển hướng sang `noi-kinh/` |
| `TONG-HOP.md` | Toàn bộ phần chuyên đề và ý chính trong một file |
| `transcripts/` | Bản chữ từng bài (Markdown, mỗi đoạn có liên kết tới đúng mốc video); bộ khác Nội Kinh ở thư mục con, ví dụ `transcripts/than-nong/` |
| `data/` | `courses.json` (khai báo các bộ giảng), dữ liệu gốc (phụ đề, kết quả Whisper), danh sách video từng bộ và phần biên soạn của Nội Kinh (các mục trong bài, thiên, thuật ngữ, sửa lỗi) |
| `scripts/` | Mã tải, chép lời và dựng web |

## Xem trang web trên máy

Mở `docs/index.html`, hoặc chạy máy chủ tạm (cần cách này để video nhúng phát được):

```sh
python3 -m http.server 8000 -d docs
```

rồi vào <http://localhost:8000>.

## Cài như app

Trang là PWA: Chrome, Edge (máy tính, Android) hiện nút cài ở thanh địa chỉ, hoặc nút "Cài về máy" ở chân trang. Safari trên iPhone, iPad: Chia sẻ, rồi "Thêm vào Màn hình chính". Sau khi cài, trang mở trong cửa sổ riêng.

- Trang nào đã mở một lần thì đọc lại được khi mất mạng. Trang chưa mở sẽ báo "Chưa có mạng". Video và phông chữ Google vẫn cần mạng.
- `docs/sw.js` ưu tiên mạng nên nội dung mới hiện ngay; chỉ khi mạng hỏng hoặc chậm quá 4 giây mới dùng bản đã lưu. Đổi cách lưu thì đổi số ở `CACHE` trong `sw.js`.
- `docs/manifest.webmanifest` do `scripts/home.py` dựng lại mỗi lần chạy `build.py`. Biểu tượng vẽ bằng `scripts/make_icons.py` (cần Pillow, chỉ chạy khi đổi hình).

## Nguồn chữ

Nội Kinh:

- 26 bài dùng phụ đề tự động tiếng Việt của YouTube.
- Bài 3, 8 và 15 chép bằng Whisper `large-v3-turbo`, vì YouTube nhận nhầm là tiếng Anh nên không có phụ đề tiếng Việt gốc.
- Đoạn phụ đề YouTube bỏ sót được chép bù bằng Whisper (`data/whisper/gaps.json`).
- Một số lỗi nghe nhầm lặp lại được sửa tự động theo `data/corrections.json`.

Thần Nông: cả 60 tập dùng phụ đề tự động tiếng Việt của YouTube. Đoạn bị sót cũng chép bù bằng Whisper (chung `data/whisper/gaps.json`), và các cặp sửa lỗi trong `data/corrections.json` áp dụng cho cả hai bộ.

Các mục trong bài (`data/outline.json`), việc xếp bài theo thiên (`data/thien.json`), phần chuyên đề, ý chính
(`data/tonghop/`) và định nghĩa thuật ngữ (`data/terms.json`) do AI biên soạn từ lời giảng,
chưa được người có chuyên môn rà soát.

## Chuyên đề

Nội Kinh: [đọc trên web](https://tuanbt.github.io/bai-giang-dong-y/noi-kinh/chuyen-de.html) hoặc trong [TONG-HOP.md](TONG-HOP.md).
Thần Nông: [đọc trên web](https://tuanbt.github.io/bai-giang-dong-y/than-nong/chuyen-de.html) hoặc trong [TONG-HOP-THAN-NONG.md](TONG-HOP-THAN-NONG.md); dữ liệu ở `data/than-nong/tonghop/`, cùng cấu trúc như bảng dưới.

| File trong `data/tonghop/` | Nội dung |
| --- | --- |
| `bai/NN.md` | Ý chính, chuyện lâm sàng, điều cần thận trọng của từng bài |
| `chu-de/*.md` | 9 chuyên đề kèm bảng tra |
| `thien.md` | Tóm tắt 19 thiên |
| `tong-ket.md` | Tổng kết khoá giảng |

Mỗi ý và mỗi hàng bảng (cột "Dẫn") dẫn nguồn bằng `{giây}` (trong `bai/`) hoặc `{bài:giây}`. Mốc không hợp lệ làm
việc dựng web dừng lại. Định nghĩa thuật ngữ thiếu dẫn nguồn, dài quá 35 chữ hoặc trỏ sai mục chuyên đề cũng vậy.

## Thêm một playlist mới

1. Thêm một mục vào `data/courses.json`: `id` (tên thư mục), `ten`, `ngan`, `an` (hai chữ Hán cho con dấu), `mo_ta`,
   `don_vi` ("Bài" hoặc "Tập"), `vi_du` (từ gợi ý ở ô tìm), `tieu_de` (cụm chữ có trong tiêu đề mọi video của bộ),
   `nguon` (địa chỉ playlist), `tep_video` (ví dụ `ten-bo/videos.json`), `bien_soan` (`false` nếu chưa viết mục lục,
   chuyên đề) và `prompt` (câu gợi ý thuật ngữ cho Whisper).
2. Chạy `sh scripts/update.sh`: tải phụ đề, chép lời và dựng web. Bộ mới tự có trang chủ, trang từng tập và tìm kiếm.

Tiêu đề video phải có số bài (`Bài 05`, `Tập 05`) và đúng một `tieu_de` của một bộ, nếu không `scripts/videos.py` dừng lại.

## Sửa và cập nhật

Sửa lỗi chữ: thêm cặp `"sai": "đúng"` vào `data/corrections.json`, rồi chạy

```sh
python3 scripts/build.py
```

Lấy video mới của kênh và của playlist Thần Nông Bản Thảo Kinh (cần `node`, `ffmpeg`; phần Whisper cần Mac chip Apple):

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
sh scripts/update.sh
```

Sau đó, với bài Nội Kinh mới, thêm các mục của bài vào `data/outline.json`, `data/thien.json` và ghi chú vào `data/tonghop/bai/`. Bộ Thần Nông không cần thêm gì: tập mới tự có trang.

## Bản quyền

Bài giảng và video thuộc về tác giả và chủ sở hữu tương ứng.
