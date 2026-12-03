from sentence_transformers import CrossEncoder


class Reranker:
    _model = None

    def _ensure_model(self):
        if Reranker._model is None:
            from sentence_transformers import CrossEncoder
            print("[Reranker] 首次调用，加载 bge-reranker-base ...")
            Reranker._model = CrossEncoder("BAAI/bge-reranker-base", max_length=512)
            print("[Reranker] 模型加载完成")
        return Reranker._model

    def rerank(self, query: str, documents: list[str], top_k: int = 3) -> list:
        if not documents:
            return []
        model = self._ensure_model()
        scores = model.predict([[query, doc] for doc in documents])
        ranked = sorted(zip(documents, scores), key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in ranked[:top_k]]


reranker = Reranker()