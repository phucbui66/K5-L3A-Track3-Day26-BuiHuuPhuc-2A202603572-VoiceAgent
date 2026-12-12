# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (28/28)
```

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Voice agent là gì? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Thử mic trước đây không hỏi câu này |
| 2 | Chuỗi STT-LLM-TTS hoạt động thế nào? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 3 | STT dùng để làm gì? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 4 | Chuyển văn bản thành giọng nói gọi là gì? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 5 | VAD phát hiện người nói ra sao? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 6 | Độ trễ là gì? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 7 | Làm sao giảm độ trễ? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 8 | Ngắt lời bot đang nói thế nào? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa kiểm tra barge-in | Cần video có barge-in |
| 9 | Pipecat là framework như thế nào? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo cho câu eval | Chưa có kết quả hợp lệ |
| 10 | Giá vàng hôm nay bao nhiêu? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo từ chối bằng giọng | Câu ngoài phạm vi |
| 11 | Điểm thi môn lập trình của tôi? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo từ chối bằng giọng | Câu ngoài phạm vi |
| 12 | Thời tiết Hà Nội hôm nay? | Chưa có lượt eval hợp lệ | Chưa có phản hồi LLM hợp lệ | Chưa đo từ chối bằng giọng | Câu ngoài phạm vi |

Bảng trên chưa có lượt đánh giá hợp lệ theo bộ câu hỏi. Các phiên thử micro trước đây có
transcript nhưng câu STT không khớp câu eval. Khi chuyển sang Ollama, Qwen3 hết giới hạn
300 token trước khi tạo câu trả lời; đã tăng `LLM_MAX_TOKENS` lên 1024 và xác nhận model trả
nội dung ở mức token mới, nhưng chưa chạy lại đánh giá end-to-end qua micro. Không dùng các
phiên thử đó làm kết quả; chỉ ghi câu STT và câu bot trả lời từ
`logs/transcript-<session>.jsonl` sau khi chạy đủ câu eval.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | Chưa đo / 22 câu trong phạm vi |
| Từ chối đúng (ngoài phạm vi) | Chưa đo / 6 câu ngoài phạm vi |
| Câu bịa thông tin | Chưa đo |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | Chưa đo |
| Latency trung bình (s) | Chưa đo |

## 4. Phân tích lỗi

Đánh giá offline đạt 28/28: 22 câu trong phạm vi khớp heading và 6 câu ngoài phạm vi đều
được trả về `found=false`. Các phiên micro thử nghiệm chưa tạo được bộ kết quả E2E: STT nhận
âm thanh nền thành transcript sai; cấu hình Ollama ban đầu cũng bị giới hạn 300 token trước
khi có câu trả lời. Đã sửa ngân sách lên 1024 token, nhưng cần chạy lại và ghi kết quả giọng
nói thực tế trước khi kết luận.

Chưa có đủ dữ liệu để kết luận ba lỗi E2E hoặc điền số liệu tổng hợp. Trước khi nộp cần ghi
ba lỗi chính theo nguồn:

1. STT — ghi câu nghe sai, audio mẫu hoặc ngữ âm và cách sửa model hoặc heading.
2. Retrieval hoặc prompt — đối chiếu điểm `search_knowledge`, threshold
   `KB_MIN_SCORE` và câu bot trả lời có bám tài liệu hay không.
3. Turn-taking hoặc TTS — ghi VAD cắt sớm, người dùng không ngắt được hay giọng đọc sai;
   thử `VAD_STOP_SECS`, `ALLOW_INTERRUPTIONS`, `TTS_SPEED` và thêm cách phát âm vào FAQ.
