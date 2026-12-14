"""Thử embedding E5 cục bộ. Thư mục đầu vào chứa tokenizer.json và model_quantized.onnx."""

import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from trap import entity_guard, load_pairs, score_pairs, sweep


def benchmark(directory):
    tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
    tokenizer.no_padding()
    model = ort.InferenceSession(str(directory / "model_quantized.onnx"), providers=["CPUExecutionProvider"])

    def embed_query(text):
        tokens = tokenizer.encode("query: " + text)
        inputs = {
            "input_ids": np.array([tokens.ids], dtype=np.int64),
            "attention_mask": np.array([tokens.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([tokens.type_ids], dtype=np.int64),
        }
        # Mỗi lần chỉ có một câu, không padding nên lấy trung bình mọi token.
        return model.run(["last_hidden_state"], inputs)[0][0].mean(axis=0)

    scored = score_pairs(load_pairs(), embed_fn=embed_query)
    for index, pair in enumerate(scored, 1):
        print(f"{index:2d}  same_answer={pair['same_answer']!s:5s}  cosine={pair['similarity']:.5f}")
    for guard in (None, entity_guard):
        print(f"\nentity_guard={guard is not None}")
        for result in sweep(scored, [0.80, 0.85, 0.90, 0.95], guard):
            print(f"{result['threshold']:.2f}  true={result['true_hits']}  false={result['false_hits']}  "
                  f"false_hit_rate={result['false_hit_rate']:.1%}")


if __name__ == "__main__":
    benchmark(Path(sys.argv[1]))
