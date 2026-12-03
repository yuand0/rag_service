import os
import re
import sys

import numpy as np

BACKEND = "cpp"
cpp_core = None

try:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "cpp_lib"))
    import cpp_core  # noqa: F401
except ImportError as e:  # pragma: no cover
    BACKEND = "python"
    print(f"[cpp_bridge] cpp_core 不可用，降级到 Python 实现: {e}")


class CppBridge:
    """C++ 组件桥接层；扩展不可用时自动降级。"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            if cpp_core is not None:
                cls._instance._tokenizer = cpp_core.Tokenizer()
                cls._instance._calculator = cpp_core.Calculator()
        return cls._instance

    def tokenize(self, text: str, dict_words: set = None) -> list:
        if cpp_core is not None:
            if dict_words:
                self._tokenizer.load_dict(dict_words)
            return self._tokenizer.tokenize(text)
        # 降级：按空白与中英文标点切分
        parts = [p for p in re.split(r"[\s,，。.!！?？;；:：]+", text) if p]
        return parts or [text]

    def calculate(self, expr: str) -> float:
        if cpp_core is None:
            raise NotImplementedError("calculator 依赖 cpp_core")
        return self._calculator.evaluate(expr)

    def cosine_similarity(self, a: list, b: list) -> float:
        if cpp_core is not None:
            return cpp_core.cosine_similarity(a, b)
        va = np.asarray(a, dtype=np.float32)
        vb = np.asarray(b, dtype=np.float32)
        denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
        return float(va @ vb / denom) if denom else 0.0


cpp_bridge = CppBridge()