# Bài làm Ngày 27 · FinOps

**Họ tên** Nguyễn Đắc Tuấn Nghĩa

**Mã sinh viên** 2A202603442

[Kết quả tính chi phí](cost_ledger.txt) · [Showback](showback.md) · [Router Pareto](pareto.csv) · [Kết quả 4 ứng viên](gate_results.txt)

## Bài 1 · Unit economics

1. Mỗi lần gọi Haiku chỉ tốn 0,0005 USD, bằng **1/20** Sonnet (0,0100 USD). Nhưng mỗi ticket giải quyết được tốn **gấp 3,93 lần** (0,6486 so với 0,1652 USD). B phải chuyển 30 ticket sang người, chiếm 45/45,40 USD, tức 99,1% tổng chi phí.
2. Gọi `h` là số USD mỗi lần chuyển sang người. Trên 100 ticket, A tốn 3,20 USD tiền model và công cụ, B tốn 0,40 USD. Giải `(3,20 + 8h)/92 = (0,40 + 30h)/70` được **h ≈ 0,08509 USD**. Trên mức này A rẻ hơn.
3. Một lần thử lại cũng tăng số request đã phục vụ. B gọi 400 lần nhưng chỉ giải quyết 70 ticket, A gọi 300 lần và giải quyết 92 ticket. Đơn giá token bỏ qua cả chi phí chuyển người lẫn số lần thử lại. Cần cộng chi phí của mọi ticket rồi chia cho số ticket agent giải quyết được.

## Bài 2 · Visibility & attribution

1. Trong 10 log prod ngày 01/12, **acme** đứng đầu với 0,1320 USD (40,8%), tiếp theo là lawfirm với 0,1160 USD. Khoản chưa rõ tenant của `req-012` là 0,0270 USD (8,3%), lớn hơn chênh lệch 0,0160 USD. Nếu thuộc lawfirm thì lawfirm sẽ đứng đầu. Chưa đủ dữ liệu để kết luận cho cả tháng.
2. Gateway lấy `user_id` từ phiên đã xác thực hoặc tài khoản dịch vụ, `feature` từ tuyến API đã đăng ký và `model` từ quyết định định tuyến. Điền các trường này trước khi kiểm tra, chỉ từ chối trước khi phát sinh phí nếu vẫn thiếu và trả rõ trường cần bổ sung. Hai log thiếu tag bắt buộc là `req-007` và `req-008`, chiếm 0,01875/0,32375 = **5,8%**. Cần kiểm riêng tenant vì nó nằm ngoài ba tag này.
3. Bắt đầu bằng **showback** để các nhóm đối soát khoản chưa phân bổ trước khi thu phí. Rủi ro là các nhóm chưa có động lực giảm chi. Giao một người phụ trách ngân sách cho mỗi tenant và rà soát khoản vượt dự toán hằng tuần.

## Bài 3 · Routing & cascade theo Pareto

![Chi phí theo tỷ lệ giải quyết khi chỉ tính tiền model](pareto.svg)

1. Trên 1.000 ticket (seed 42), ngưỡng **0,6** chuyển 17,4% sang Sonnet và giải quyết 90,5%. Chi phí mỗi ticket giải quyết được giảm từ 0,008186 xuống 0,001994 USD, tiết kiệm **75,64%** theo số chưa làm tròn.
2. Khi mỗi lần chuyển sang người tốn 1,50 USD, ngưỡng tốt nhất trong 11 ngưỡng là **1,0**. So với 0,6, số lần chuyển người giảm từ 95 xuống 17, tiết kiệm 117 USD tiền người. Chi phí mỗi ticket giải quyết được giảm từ 0,15945 xuống 0,03454 USD. Nếu được bỏ qua Haiku thì **gọi thẳng Sonnet** còn rẻ hơn (0,03413 USD).
3. Khi chỉ tính tiền model, chỉ ngưỡng **1,0** đắt hơn Sonnet trong dãy đã quét. Mọi ticket đều trả cả hai lần gọi, cùng đạt 98,3% nhưng chi phí tăng 5%. Với phí chuyển người 1,50 USD, cả 11 ngưỡng đều đắt hơn Sonnet.
4. Kiểm tra trên tập ticket thực tách theo thời gian, tenant và độ khó. Đối chiếu độ tự tin với tỷ lệ đúng, đo chi phí chuyển người thực tế, tỷ lệ mở lại và p95 latency/TTFT. Chạy thử trên một phần lưu lượng và quay lại cấu hình cũ nếu vi phạm SLO.

## Bài 4 · Prompt caching

1. Với Sonnet, công thức `(write − 1)/(write − read)` cho **20,83%** ở TTL 5 phút và **51,28%** ở TTL 1 giờ. Nếu nhiều request lặp sau 5–60 phút, đo lại cả hai. Chỉ chọn 1 giờ khi chi phí kỳ vọng thấp hơn cả 5 phút lẫn không cache. Ví dụ nếu 5 phút đã đạt 80% hit, 1 giờ phải vượt 87,69% để rẻ hơn.
2. Mã đơn nằm trước điểm ngắt làm thay đổi khóa của cả prefix. Hai đơn khác nhau chia sẻ 0 token theo mô phỏng thay vì 8.000. Với 10 lượt có hai mã lặp, số hit giảm từ 9 xuống 2. Cả 8 lần miss vẫn phải ghi prefix ở giá 1,25 lần input cho TTL 5 phút.
3. Khi hit 80%, 500 token output tốn 0,005 USD, chiếm **49,8%** của 0,01004 USD/request. Với 100.000 request/ngày, chi phí 30 ngày giảm từ 64.200 còn 30.120 USD. Có thể rút gọn câu trả lời và giới hạn output theo tác vụ, sau đó đo lại tỷ lệ giải quyết.
4. [Thử trên llama.cpp](ex04_prompt_caching/llama_results.txt) với 10 mã **khác nhau**, mỗi prompt 609 token. Tính hit khi tái sử dụng được cả phần cố định. Đặt phần này trước đạt **9/10**, tái sử dụng 588 token mỗi hit, TTFT trung vị **64,58 ms**. Đặt mã trước đạt **0/10**, chỉ dùng lại tối đa 8 token, trung vị **805,31 ms**. Đây là một lần đo CPU cục bộ, gồm cả lượt đầu của mỗi bố cục.

## Bài 5 · Semantic-cache trap

1. Ở 0,85 với trigram, **7/8 hit sai (87,5%)** trên 16 cặp. Ví dụ câu hỏi về đơn #48291 có thể nhận trạng thái của đơn #48213, vừa sai thông tin vừa có thể lộ dữ liệu khách khác. Kiểm tra entity giữ 1 hit đúng, chặn cả 7 hit sai.
2. Ở 0,95 không còn hit nào, kể cả 8 cặp cùng đáp án. Tỷ lệ sai 0% ở đây là quy ước khi mẫu số bằng 0. Cache không tiết kiệm được lần gọi nào.
3. Hai câu có thể cùng mã nhưng khác ý định, phủ định hoặc ngày viết bằng chữ. “Hủy đơn #77” và “Không hủy đơn #77” có cùng tập entity. Cần kiểm tra ý định, quyền truy cập và tránh dùng lại câu trả lời cho thao tác thay đổi dữ liệu.
4. [Đo bằng multilingual-e5-small](ex05_semantic_cache_trap/e5_results.txt) trên cùng 16 cặp, ngưỡng 0,85 cho **8 hit đúng và 8 hit sai**. Tỷ lệ sai giảm còn 50% vì bắt được thêm paraphrase, nhưng số lần trả sai tăng từ 7 lên 8. Ngay cả 0,95 vẫn có 6 hit sai. Thêm entity guard ở 0,85 giữ đủ 8 hit đúng và loại cả 8 hit sai trên tập nhỏ này.

## Bài 6 · Log sampling

1. Còn **8.538/50.000 log**, giảm **5,86 lần**, giữ 98/98 ERROR. Có 567/5.000 trace phải giữ nguyên, tương ứng 5.670 log. Chỉ riêng nhóm này đã chiếm 11,34%, nên dù bỏ hết log thường cũng không thể giảm 10 lần. Với 1 triệu log/ngày, 4 KB/log, chi phí giảm từ 2,10 còn khoảng 0,36 USD/ngày.
2. Một bucket cố định giúp giữ đủ chuỗi INFO cho 10% trace thường. Nhóm 1% có DEBUG cũng có toàn bộ INFO. Lấy mẫu từng log riêng lẻ dễ làm mất bước ngay trước lỗi hoặc lời gọi công cụ liên quan.
3. Lúc bắt đầu chưa biết tổng độ trễ và chi phí. Một request ban đầu bình thường có thể gọi lại nhiều lần, vượt 10 giây hoặc 1 USD. Nếu đã loại từ đầu thì không thể khôi phục các bước trước đó để tìm nguyên nhân.
4. Giữ nguyên các trace bắt buộc. Tăng mẫu DEBUG theo tuyến đang điều tra trong một khung giờ, hạ tỷ lệ ở tuyến ít cần thiết để bù chi phí. Đặt hạn mức theo số event và GB, theo dõi chi phí thực và tự trả về mức cũ khi hết giờ.

## Bài 7 · Cut-validation gate

Bài này dùng điểm eval gốc **0,920** trong `baseline.json`. Tỷ lệ giải quyết 98,3% ở bài 3 thuộc tập mô phỏng riêng.

| Ứng viên | USD / ticket giải quyết được | Eval | p95 latency / TTFT (ms) | Kết quả |
|---|---:|---:|---:|---|
| Cascade 0,6 | 0,00199 | 0,905 | 3.900 / 700 | **PASS** |
| Chỉ Haiku | 0,00049 | 0,818 | 1.900 / 300 | FAIL · điểm thấp, giảm quá mức |
| Scale-to-zero | 0,00680 | 0,920 | 9.400 / 8.900 | FAIL · vượt cả hai SLO |
| Mã đơn trước | 0,00910 | 0,920 | 3.350 / 560 | FAIL · tăng chi phí |

1. **Chỉ Haiku** rẻ nhất, giảm khoảng 94%, nhưng điểm 0,818 thấp hơn mức tối thiểu 0,90 và giảm 0,102 so với baseline, vượt mức cho phép 0,02.
2. Ban đêm vẫn giảm số máy về 0, chuyển các request đầu sang dịch vụ đã sẵn sàng trong khi máy nội bộ khởi động. Đo lại cả p95 TTFT ≤ 800 ms, p95 latency ≤ 4.000 ms và chi phí gồm cả phần chuyển tiếp trước khi triển khai.
3. Đặt mã đơn lên đầu làm chi phí tăng từ 0,00819 lên 0,00910 USD, tức **11,1%**. Nếu chỉ kiểm chất lượng và độ trễ, thay đổi này sẽ được duyệt dù làm tăng ngân sách.
4. Chạy gate trong CI trên cùng tập đánh giá trước khi đổi cấu hình router. Chặn triển khai khi exit code là 1. Chỉ cho ngoại lệ có thời hạn khi chủ dịch vụ và người phụ trách SLO phê duyệt, ghi rõ lý do, người theo dõi và điều kiện hoàn tác.

## Chạy lại hai thí nghiệm tùy chọn

Các lệnh dưới đây chạy từ thư mục `exercises/`. Bộ test gốc không cần tải mô hình.

- Bài 4 dùng llama.cpp b13267 CPU và [SmolLM2-135M-Instruct-Q4_K_M.gguf](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF). Khởi động `llama-server -m <file.gguf> -c 2048 -np 1 -t 4 --host 127.0.0.1 --port 18527`, sau đó chạy `python ex04_prompt_caching/benchmark_llama.py`. Script làm nóng server, lặp mỗi đoạn cố định 10 lần và đo đến khi nhận token đầu qua luồng HTTP.
- Bài 5 dùng [Xenova/multilingual-e5-small](https://huggingface.co/Xenova/multilingual-e5-small) cục bộ. Đặt `tokenizer.json` và `onnx/model_quantized.onnx` cạnh nhau trong một thư mục. Cài `onnxruntime==1.32.0` và `tokenizers==0.23.3`, rồi chạy `python ex05_semantic_cache_trap/benchmark_e5.py <thư_mục>`. Cả hai câu dùng tiền tố `query: `, lấy trung bình vector các token rồi tính cosine.
