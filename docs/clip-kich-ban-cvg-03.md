# Kịch bản clip CVG-03 — B1+: Cúi cổ xem điện thoại (`15s` mẫu)

> **Định dạng:** Video dọc `1080×1920` · `60fps` · **`15.000 giây`** · Minh họa AI người thật + Đồ họa **Quạt Giấy** · Voice Over tiếng Việt + Nhạc nền Yoga · **0% bán hàng** · **Không** khẳng định y khoa  
> **Nguồn thói quen:** [`clip-ngan-thoi-quen-tu-the-xau.md`](clip-ngan-thoi-quen-tu-the-xau.md) — **B1** (cúi cằm điện thoại)  
> **Storyboard & Bằng chứng:** [`clip-storyboard-cvg-03.md`](clip-storyboard-cvg-03.md)  
> **File xuất:** [`media/clip-cvg-thoi-quen-03.mp4`](../media/clip-cvg-thoi-quen-03.mp4) · **Bản nguồn tái lập:** [`docs/workflows/film-production/examples/cvg-03/`](workflows/film-production/examples/cvg-03/README.md)

## Định hướng & Nâng cấp từ nháp 23s sang 15s chuẩn phát hành

| Hạng mục | Bản nháp ban đầu (~23s) | Bản dựng chuẩn mẫu 15.000s (đã dựng & kiểm định) |
| --- | --- | --- |
| Độ dài & Nhịp | ~23s tự do | **15.000s** bám bar nhạc `Sunrise Stillness` (`121.91 BPM`, cắt ở `0 / 3.937 / 7.875 / 11.812s`) |
| Mở đầu & Chuyển nhịp | Thẻ tĩnh đầu clip + lặp chữ | **0% thẻ tĩnh thừa:** Frame `0` nền giấy phẳng mở thẳng cảnh cúi cổ + Kinetic Type |
| Giải thích "Một ý" | Hộp chữ sage tĩnh | Đồ họa vector **Quạt Giấy** mở `00° → 45°` khớp **Phương án 01** (`#c8402b` chỉ trên kẹp đỏ & triện `YĐ`) |
| Âm thanh | Im lặng / caption | **Voice Over (`eleven_v4` · Nhuận Nguyễn)** + nhạc nền Yoga mix `linear loudnorm` `-13.5 LUFS` |

---

## Thông số

| Mục | Giá trị |
| --- | --- |
| Mã | CVG-03 |
| Chủ đề | Cúi cổ xem điện thoại trên sofa — nhận ra góc gập cổ & nâng nhẹ ngang tầm mắt |
| Vùng dễ mỏi | Cổ sau, gáy, vai (*có thể / thường gặp*) |
| Giọng xưng hô | *chị / em* — *có thể / thường gặp / thu nhẹ / thở ra êm* |
| Giáo án gợi ý | Rướn–thu cằm 01 |

---

## Dòng thời gian (khớp bar nhạc `Audio-is-Clock`)

| Beat & Khung giờ | Loại | Hình ảnh | Chữ on-screen (`SF Pro Display`) | Lời đọc Voice Over (`eleven_v4`) |
| --- | --- | --- | --- | --- |
| **Beat 1 · Hook** (`0.00–3.94s`) | Photoreal Veo 3.1 | Nhân vật `ChiAn` ngồi sofa cúi gập cổ nhìn điện thoại + gradient scrim dưới lên | *Màn hình* / *quá thấp?* | *(0.35–3.01s)* Chị có hay cúi gập cổ khi xem điện thoại không? |
| **Beat 2 · Quạt Giấy** (`3.94–7.87s`) | Vector Brand Motion | Giấy ấm `#fbf8f2`, nan quạt giấy mở `00° → 45°`, kẹp đỏ `#c8402b` chốt đỉnh | *00° → 45°* · *Tăng tải gáy.* | *(4.19–7.54s)* Cúi đầu lâu, vùng cổ gáy thường dễ bị căng mỏi. |
| **Beat 3 · Chỉnh nhẹ** (`7.87–11.81s`) | Photoreal Veo 3.1 | `ChiAn` nâng máy ngang tầm mắt, thu nhẹ cằm, thả mềm vai | *Nâng tầm mắt.* → *Thu nhẹ cằm.* → *Vai thả mềm.* | *(7.75–11.71s)* Chị nâng máy ngang mắt, thu nhẹ cằm, thở ra êm. |
| **Beat 4 · End Card** (`11.81–15.00s`) | Brand End Lockup | Biểu tượng `symbol.svg` + triện đỏ `YĐ`, không hộp viền; tắt đen cuối frame `899` | *Yoga Đúng Biên Độ · Thảm Tập An Tâm · YênSắc* + khuyến cáo khám & ghi chú AI | *(Không lời; nhạc nền dịu dần `14.20–14.98s`)* |

---

## Ranh giới OPC & Nguồn AI công khai

- Không chẩn đoán bệnh lý, không cam kết thời gian hết đau, **0% bán hàng**.
- Công khai ngay trên End Card và [`facts.json`](workflows/film-production/examples/cvg-03/facts.json): *"Minh họa AI · Không thay thế tư vấn y khoa."*
- Khuyến cáo cờ đỏ y khoa trên màn hình cuối: *"Đau dữ dội, tê tay chân hoặc chóng mặt — nên đi khám."*

---

## Quy trình tự làm lại từ số 0

Toàn bộ bước cài `gflow-cli`, `flowmusic-cli`, `design-os`, `design-os-svg-animation`, `design-os-brand`, `design-os-vietnamese` và script kiểm chứng được đóng gói tại:
- [`docs/workflows/film-production/HUONG-DAN-DUNG-PHIM-TU-SO-0.md`](workflows/film-production/HUONG-DAN-DUNG-PHIM-TU-SO-0.md)
