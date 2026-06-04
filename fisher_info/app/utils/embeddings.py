from typing import Optional
import numpy as np
from openai import OpenAI
from rank_bm25 import BM25Okapi

class EmbeddingGenerator:
    def __init__(self, api_key: str, model: str) -> None:
        self._client = OpenAI(api_key=api_key)
        self.model = model
        self._bm25: Optional[BM25Okapi] = None
        self._bm25_corpus: list[list[str]] = []

    def generate_dense(self, text: str) -> list[float]:
        if not text.strip():
            raise ValueError("text is not be empty")
        
        response = self._client.embeddings.create(
            model=self.model,
            input=[text]
        )

        return response.data[0].embedding
    
    def generete_dense_batch(self, texts: list[str]) -> list[float]:
        if not texts:
            raise ValueError("list of text is not be empty")

        response = self._client.embeddings.create(
            model=self.model,
            input=texts
        )

        sorted_data = sorted(response.data, key=lambda x: x.index)
        return [item.embedding for item in sorted_data]

    def fit_bm25(self, corpus: list[str]) -> None:
        tokenized_corpus = [doc.split() for doc in corpus]
        self._bm25 = BM25Okapi(tokenized_corpus)
        self._bm25_corpus = tokenized_corpus

    def generate_sparce(self, query: str) -> dict:
        if self._bm25 is None:
            raise ValueError("BM25 is not fitted")
        
        tokenized_query = query.split()
        scores = self._bm25.get_scores(tokenized_query)

        indices = []
        values = []
        for idx, score in enumerate(scores):
            if score != 0:
                indices.append(idx)
                values.append(float(score))

        return {
            "indices": indices,
            "values": values
        }
    
    def generate_hybrid(self, query: str) -> dict:
        return {
            "dense": self.generate_dense(query),
            "sparce": self.generate_sparce(query)
        }