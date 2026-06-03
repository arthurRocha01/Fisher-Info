import json
from typing import Optional
import redis

class RedisClient:

    HASH_PREFIX = "hash:"
    PARENT_PREFIX = "parent:"
    DOC_PREFIX = "doc:"

    def __init__(self, redis_url: str) -> None:
        self._client = redis.from_url(redis_url)

    def check_hash(self, file_hash: str) -> bool:
        return bool(self._client.exists(f"{self.HASH_PREFIX}{file_hash}"))
    
    def store_hash(self, file_hash: str, document_id: str) -> bool:
        return bool(self._client.set(f"{self.HASH_PREFIX}{file_hash}", document_id))
    
    def store_parent(self, chunk_id: str, data: dict) -> bool:
        return bool(self._client.set(f"{self.PARENT_PREFIX}{chunk_id}", json.dumps(data, default=str)))
    
    def get_parent(self, chunk_id: str) -> Optional[dict]:
        data = self._client.get(f"{self.PARENT_PREFIX}{chunk_id}")
        
        if data is None:
            return None
        return json.loads(data)

    def store_document_id(self, document_id: str, file_hash: str) -> bool:
        return bool(self._client.set(f"{self.DOC_PREFIX}{document_id}", file_hash))
    
    def delete_parent(self, chunk_id: str) -> bool:
        return bool(self._client.delete(f"{self.PARENT_PREFIX}{chunk_id}"))
    
    def close(self) -> None:
        self._client.close()