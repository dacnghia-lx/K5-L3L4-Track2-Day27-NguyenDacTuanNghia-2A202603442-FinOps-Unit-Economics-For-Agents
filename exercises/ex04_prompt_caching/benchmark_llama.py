"""Đo TTFT trên llama-server cục bộ, một slot, với 10 mã đơn khác nhau."""

import json
import statistics
import time
from urllib.request import Request, urlopen

from caching import build_prompt

SERVER = "http://127.0.0.1:18527"


def measure(prompt):
    body = dict(prompt=prompt, cache_prompt=True, stream=True, n_predict=4, temperature=0, ignore_eos=True)
    request = Request(f"{SERVER}/completion", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.perf_counter()
    ttft = None
    with urlopen(request, timeout=60) as response:
        for line in response:
            if not line.startswith(b"data: "):
                continue
            event = json.loads(line[6:])
            if ttft is None and event.get("tokens"):
                ttft = 1000 * (time.perf_counter() - start)
            if event["stop"] and ttft is not None:
                return event["timings"]["cache_n"], event["tokens_evaluated"], ttft
    raise RuntimeError("Không nhận được token hoặc thống kê cuối luồng")


if __name__ == "__main__":
    measure("Warm up")
    print("layout,order,cached_tokens,prompt_tokens,ttft_ms")
    for stable_first in (True, False):
        layout = "stable_first" if stable_first else "order_first"
        times = []
        for order in ("A1", "B2", "C3", "D4", "E5", "F6", "G7", "H8", "I9", "J0"):
            segments, _ = build_prompt(order, stable_first)
            # Mở rộng ba đoạn cố định vì build_prompt chỉ chứa văn bản minh hoạ.
            prompt = "".join((text + "\n") * (10 if name in {"system", "policy", "tools"} else 1)
                             for name, text, _ in segments)
            cached, tokens, ms = measure(prompt + "Answer:")
            times.append(ms)
            print(f"{layout},{order},{cached},{tokens},{ms:.2f}")
        print(f"# {layout} median TTFT = {statistics.median(times):.2f} ms")
