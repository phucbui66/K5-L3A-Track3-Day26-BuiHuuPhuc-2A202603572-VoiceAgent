# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

Domain đã chọn là kiến thức về Voice Agent: pipeline STT-LLM-TTS, VAD, tool calling,
grounding, Pipecat, cấu hình và turn-taking. Người dùng mục tiêu là học viên đang học lab
Voice Agent. Agent chỉ trả lời các chủ đề có trong `knowledge/faq.md`; câu không thuộc
tài liệu phải được từ chối lịch sự.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Whisper `base` chạy local | CPU, `compute_type=int8`, tiếng Việt | Cân bằng tốc độ và nhận dạng; tải model lần đầu |
| LLM | Ollama local `qwen3:4b` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Không phụ thuộc API key hoặc quota; có hỗ trợ tool calling |
| TTS | Piper local, `vi_VN-vais1000-medium` | CPU, tốc độ Piper mặc định | Không cần API key; tải voice lần đầu |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, ngắt lời bật | Cân bằng phản hồi nhanh và ổn định |
| Knowledge base | `knowledge/faq.md`, 22 mục Markdown | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Không cần embedding; so khớp từ/ngữ cảnh bằng IDF |

## 3. Grounding và an toàn

System prompt yêu cầu trả lời bằng tiếng Việt, dùng tối đa ba câu ngắn cho giọng nói và
không dùng markdown. Với mọi câu hỏi kiến thức, LLM phải gọi `search_knowledge` trước khi
trả lời và chỉ được dùng kết quả tool. Khi `found=false`, bot nói chưa có thông tin trong
tài liệu rồi gợi ý chủ đề khác. Câu chào hỏi, cảm ơn, tạm biệt được trả lời tự nhiên nhưng
câu kiến thức vẫn không được tự bịa. Log chỉ ghi role và text của hội thoại; không ghi API key
hoặc biến môi trường.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | Chưa đo trên API/mic thật | Chưa đo | Chưa đo end-to-end | Cấu hình mặc định; không ghi số giả |
| 1 | `VAD_STOP_SECS=0.6` | Chưa đo | Chưa đo | Chưa đo end-to-end | Hướng tới ít cắt lời hơn, phản hồi chậm hơn |
| 2 | `LLM_MAX_TOKENS=150` | Chưa đo | Chưa đo | Chưa đo end-to-end | Hướng tới câu ngắn và có thể TTFB thấp hơn |
| 3 | `VAD_STOP_SECS=0.8`, `ALLOW_INTERRUPTIONS=true` | Chưa đo | Chưa đo | Chưa đo end-to-end | Hướng tới turn-taking tự nhiên; cần đo bằng tai nghe |

Độ trễ thực, số lần bị cắt lời và kết quả đúng/tổng phải được lấy từ terminal TTFB và
transcript khi chạy `voice-agent run` bằng micro và tai nghe thật. Số liệu này chưa có nên
chưa thể kết luận cấu hình chốt. LLM local có thể chậm hơn dịch vụ cloud tuỳ phần cứng.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Đã kiểm tra bằng bộ eval offline |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Mã system prompt đã quy định; chưa kiểm tra giọng thật |
| Người dùng ngắt lời | Dừng phát âm thanh và lắng nghe câu mới khi bật ALLOW_INTERRUPTIONS | Chưa kiểm tra mic/end-to-end |
| Provider lỗi 401/429/timeout | Báo cấu hình/key hoặc lỗi provider rõ ràng; không dùng câu bịa | Các service local; cần kiểm tra phản hồi Ollama khi chạy E2E |
| Người dùng im lặng lâu | VAD giữ phiên và chờ người dùng kết thúc lượt nói | Chưa kiểm tra bằng mic |

## 6. Reproducibility

Môi trường phát triển: Windows, Python 3.14 trong phiên làm việc này; dependency được
khai báo trong `pyproject.toml` với `pipecat-ai>=1.18,<2`. Chạy offline bằng
`python -m pip install -e ".[dev]"`, `ruff check .`, `pytest -q`,
`PYTHONPATH=src python -m voice_agent.cli eval` hoặc lệnh `voice-agent eval` sau khi cài
package. Chạy agent bằng `voice-agent run` rồi mở `http://localhost:7860/client`.
Phần cứng micro, loa/tai nghe, phiên bản Python trong môi trường nộp và kết nối mạng
cần ghi lại tại lần đo end-to-end thực tế.
