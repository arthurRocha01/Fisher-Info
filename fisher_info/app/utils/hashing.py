import hashlib
import re

def hash_document(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()

def normalize_text(text: str) -> str:
    normalized = re.sub(r'\s+', ' ', text)
    return normalized.strip()