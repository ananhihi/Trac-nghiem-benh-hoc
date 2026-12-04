# Trắc nghiệm Bệnh học lâm sàng

Ngân hàng 337 câu trắc nghiệm cho 33 bệnh theo đề cương học phần Bệnh học (248 câu vận dụng, 89 câu vận dụng cao).

- `index.html` / `clinical_pathology_quiz.html`: ứng dụng ôn tập chạy offline, mở trực tiếp bằng trình duyệt. Có chế độ luyện tập (lọc theo nhóm bệnh, mức độ, trộn câu, làm lại câu sai, đánh dấu) và thi thử 120 câu ngẫu nhiên.
- `data/questions.json`: toàn bộ câu hỏi với đáp án, giải thích, nguồn.
- `src/`: dữ liệu soạn theo nhóm (`g1`–`g9.json`), `build.py` và `template.html` để dựng lại file HTML.
- `bao-cao.md`: thống kê và ghi chú phạm vi.

Dựng lại: sửa dữ liệu trong `src/`, chạy `python3 src/build.py` (đường dẫn trong script cần chỉnh theo máy).
