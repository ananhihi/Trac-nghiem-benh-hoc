# Trắc nghiệm Bệnh học lâm sàng

Ngân hàng **2.861 câu** trắc nghiệm cho 33 bệnh, 9 nhóm bệnh, kèm app ôn tập chạy offline.

## Nhãn mức độ / loại bộ

| Nhãn | Ý nghĩa | Số câu |
|---|---|--:|
| A | Dễ (bộ NotebookLM) | 663 |
| B | Trung bình | 659 |
| C | Khó | 647 |
| D | Ôn thêm | 60 |
| E | Ngân hàng cũ soạn theo đề cương (giữ phân loại VD/VDC) | 337 |
| Ôn tập nhóm | Bộ ôn theo nhóm bệnh, đã gán từng câu về đúng bệnh | 237 |
| Cặp bệnh | Bộ cặp bệnh (hen–COPD, Cushing–Addison…) | 208 |
| Tổng ôn 33 bệnh | Vận dụng – vận dụng cao | 50 |

Dạng câu: một đáp án, nhiều đáp án, đúng/sai, tổ hợp I–IV, tự luận ngắn. Mỗi câu còn có chủ đề (gán tự động) và cờ lý thuyết / ca lâm sàng.

## Tệp

- `index.html` (= `clinical_pathology_quiz.html`): app ôn tập, mở trực tiếp bằng trình duyệt hoặc qua GitHub Pages.
  - **Thư viện**: duyệt theo nhóm → bệnh, bấm chip mức độ để luyện ngay; chọn nhiều bệnh bằng ô tích; lọc theo mức độ, tình trạng (chưa làm / sai / đúng / đánh dấu), dạng câu, chủ đề, ca lâm sàng; tìm kiếm không dấu; nhóm theo bệnh / mức độ / dạng câu / chủ đề; xem danh sách câu.
  - **Luyện tập**: chấm ngay, gợi ý, giải thích, bảng câu, đánh dấu, làm lại câu sai, phím tắt.
  - **Thi thử**: 20/40/60/120 câu chia đều theo bệnh, hẹn giờ, chấm điểm, xem lại theo đúng/sai/bỏ trống.
  - **Tiến độ**: tỉ lệ đúng theo nhóm, bệnh, mức độ; ôn nhanh câu sai / câu mới của từng bệnh.
- `data/questions.json`: dữ liệu hợp nhất. `data/legacy-questions.json`: 337 câu ngân hàng cũ (gốc). `data/Ngan-hang-cau-hoi-phan-loai.xlsx`: bảng phân loại.
- `nguon/notebooklm/`: 119 bộ CSV xuất từ NotebookLM (gốc).
- `src/build.py`: dựng lại dữ liệu + app (`python3 src/build.py`). `src/app.html`: giao diện. `src/notebooklm/`: đọc CSV, sửa lỗi chữ (brain/脑/nào → não), phân loại, lọc trùng. `src/legacy/`: mã nguồn ngân hàng cũ.
