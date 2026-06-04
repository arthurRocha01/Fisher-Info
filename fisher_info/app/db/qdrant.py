from typing import Any, Optional
import qdrant_client
from qdrant_client.http import models

class QdrantClient:
    def __init__(self, qdrant_url: str) -> None:
        self._client = qdrant_client.QdrantClient(url=qdrant_url, prefer_grpc=False)

    def ensure_collection(self, collection_name: str, vector_size: int = 512, distance: str = "Cosine") -> None:
        if self._client.collection_exists(collection_name):
            return
        
        self._client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance[distance.upper()]
            )
        )

    def upsert_points(self, collection_name: str, points: list[dict]) -> None:
        qdrant_points = []
        for point in points:
            qdrant_points.append(
                models.PointStruct(
                    id=point["id"],
                    vector=point["vector"],
                    payload=point.get("payload", {})
                )
            )

        self._client.upsert(collection_name=collection_name, points=qdrant_points)

    def search_similar(
            self,
            collection_name: str,
            vector: list[float],
            top_k: int = 10,
            filter_condintion: Optional[dict] = None
    ) -> list[dict]:
        
        query_filter = None
        if filter_condintion:
            query_filter = models.Filter(**filter_condintion)

        results = self._client.query_points(
            collection_name=collection_name,
            query=vector,
            limit=top_k,
            query_filter=query_filter
        )

        return [
            {"id": point.id, "score": point.score, "payload": point.payload}
            for point in results.points
        ]
    
    def delete_points(self, collection_name: str, point_ids: list[str]) -> None:
        self._client.delete(
            collection_name=collection_name,
            points_selector=models.PointIdsList(
                points=point_ids
            )
        )

    def count_points(self, collection_name: str) -> int:
        result = self._client.count(collection_name=collection_name)
        return result.count

    def close(self) -> None:
        self._client.close()