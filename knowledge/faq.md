# Voice Agent — Kiến thức dành cho người dùng

## Voice agent là gì?
Voice agent là hệ thống trò chuyện bằng giọng nói. Hệ thống nghe người dùng nói, chuyển lời nói thành văn bản, hiểu câu hỏi, tra cứu tài liệu và đọc câu trả lời bằng giọng nói.

## Pipeline cascade STT LLM TTS hoạt động như thế nào?
Pipeline cascade gồm ba bước nối tiếp. Speech-to-Text nhận dạng giọng nói thành văn bản, mô hình ngôn ngữ LLM suy nghĩ và tạo câu trả lời, sau đó Text-to-Speech tổng hợp câu trả lời thành âm thanh.

## Speech-to-Text STT là gì?
Speech-to-Text viết tắt là STT. Đây là công nghệ chuyển âm thanh nói thành văn bản. Trong dự án có thể dùng OpenAI gpt-4o-transcribe hoặc Deepgram Nova.

## Text-to-Speech TTS là gì?
Text-to-Speech viết tắt là TTS. Đây là công nghệ chuyển văn bản thành giọng nói. TTS có thể chỉnh giọng đọc, tốc độ và hướng dẫn cách phát âm.

## VAD phát hiện giọng nói là gì?
VAD viết tắt của Voice Activity Detection. VAD dùng Silero để phát hiện người dùng đang nói hay im lặng và quyết định khi nào một lượt nói đã kết thúc.

## Độ trễ latency trong voice agent là gì?
Độ trễ là khoảng thời gian từ lúc người dùng ngừng nói đến khi nghe thấy âm thanh đầu tiên của bot. Độ trễ gồm thời gian chờ VAD, STT, LLM, công cụ tra cứu và TTS.

## Làm sao để giảm độ trễ?
Để giảm độ trễ, có thể tăng tốc độ phát hiện hết lượt, dùng model LLM nhỏ và nhanh, giới hạn số token trả lời, dùng TTS streaming và tối giản văn bản tìm kiếm.

## VAD stop secs là gì và chỉnh thế nào?
VAD_STOP_SECS là thời gian im lặng cần chờ trước khi coi người dùng đã nói xong. Giá trị mặc định là 0.2 giây. Giá trị nhỏ phản hồi nhanh nhưng dễ cắt lời; giá trị lớn phản hồi chậm hơn nhưng ít cắt lời ngập ngừng.

## VAD confidence là gì?
VAD_CONFIDENCE là ngưỡng tin cậy để phát hiện giọng nói. Ngưỡng cao giúp giảm kích hoạt nhầm do tiếng ồn, nhưng có thể bỏ sót giọng nhỏ hoặc xa micro.

## Barge-in hay ngắt lời là gì?
Barge-in là tính năng cho người dùng nói chen ngang khi bot đang trả lời. Khi ALLOW_INTERRUPTIONS bằng true, bot dừng phát và lắng nghe câu mới.

## Cách bật hoặc tắt ngắt lời?
Bật ngắt lời bằng ALLOW_INTERRUPTIONS=true. Tắt bằng ALLOW_INTERRUPTIONS=false để bỏ qua mic khi bot đang nói. Bật ngắt lời thường tự nhiên hơn và nên dùng tai nghe để tránh bot nghe tiếng loa của chính nó.

## Function calling gọi công cụ giúp gì?
Function calling cho phép mô hình ngôn ngữ chủ động gọi tool. Với voice agent, tool search_knowledge tra cứu tài liệu để câu trả lời dựa trên dữ liệu thật thay vì mô hình tự đoán.

## Tool search_knowledge hoạt động ra sao?
Tool search_knowledge nhận câu truy vấn, chuẩn hoá tiếng Việt bỏ dấu, so khớp từ và cụm từ với heading cùng câu trả lời trong knowledge base, rồi trả về các mục phù hợp nhất.

## Làm sao biết agent trả lời từ tài liệu?
Agent phải gọi search_knowledge với câu hỏi kiến thức. Chỉ thông tin trong kết quả tool mới được dùng để trả lời. Nếu kết quả có found=false, agent sẽ từ chối thiếu thông tin thay vì bịa.

## Pipecat là framework như thế nào?
Pipecat là framework mã nguồn mở bằng Python để xây dựng ứng dụng hội thoại thời gian thực. Nó ghép transport, VAD, STT, LLM, tool và TTS thành một pipeline.

## Pipecat chạy trên trình duyệt bằng WebRTC như thế nào?
Âm thanh micro đi qua WebRTC tới pipeline Pipecat. VAD, STT, LLM, tool và TTS xử lý lượt hội thoại rồi gửi âm thanh trả lời ngược về loa của trình duyệt.

## Cấu hình agent ở đâu?
Cấu hình agent nằm trong file .env. Có thể chỉnh tên, tính cách, câu chào, ngôn ngữ, provider, model, giọng đọc, tốc độ và tham số turn-taking mà không sửa code.

## Knowledge base FAQ được lưu ở đâu?
Knowledge base mặc định nằm tại knowledge/faq.md. Biến KNOWLEDGE_PATH trong file .env có thể trỏ tới một file tài liệu Markdown khác.

## Các tham số KB_TOP_K và KB_MIN_SCORE là gì?
KB_TOP_K là số mục tra cứu tối đa được đưa cho LLM. KB_MIN_SCORE là ngưỡng điểm để một mục được coi là phù hợp. Ngưỡng cao an toàn hơn nhưng dễ bỏ sót; ngưỡng thấp trả lời nhiều hơn nhưng dễ khớp nhầm.

## Cách tăng độ chính xác retrieval?
Tăng độ chính xác bằng cách viết heading FAQ có nhiều cách diễn đạt và từ khoá người dùng thường nói. Có thể thêm tên gọi đồng nghĩa, tiếng Việt không dấu và điều chỉnh KB_TOP_K, KB_MIN_SCORE.

## Retrieval accuracy là gì?
Retrieval accuracy đo tỷ lệ câu hỏi trong bộ eval được tìm đúng heading mong muốn. Nó là phép đo offline phần tra cứu, không thay thế việc kiểm tra bằng giọng nói và TTS end-to-end.

## Transcript hội thoại được lưu ở đâu?
Transcript mỗi phiên được ghi dưới dạng JSON Lines tại thư mục logs, tên file có dạng transcript-session-id.jsonl. Trước khi đưa trích đoạn vào tài liệu đánh giá, phải xoá dữ liệu cá nhân nhạy cảm.
