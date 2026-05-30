import tiktoken
from fisher_info.app.models.chunks import ChildChunk, ParentChunk

PARENT_MIN_TOKENS = 700
PARENT_MAX_TOKENS = 800
PARENT_OVERLAP_TOKENS = 110

CHILDREN_MIN_TOKEN = 150
CHILDREN_MAX_TOKENS = 250
CHILDREN_OVERLAP_TOKENS = 40

class ParentChildChunker:
    def __init__(self, tokenizer: tiktoken.Encoding):
        self.tokenizer = tokenizer

    def chunk(self, text: str, document_id: str) -> tuple[list[ParentChunk], list[ChildChunk]]:
        if not text or not text.strip():
            raise ValueError("The text cannot be empty")
        
        tokens = self.tokenizer.encode(text)

        if len(tokens) <= PARENT_MAX_TOKENS:
            return self._chunk_single_parent(tokens, text, document_id, 0)
        
        parents = self._create_parents(tokens, text, document_id)

        children = []
        for parent in parents:
            parent_children = self._chunk_children(parent, document_id)
            children.extend(parent_children)
        
        return parents, children


    def _chunk_single_parent(self, tokens: list[int], text: str, document_id: str, index: int) -> tuple[list[ParentChunk], list[ChildChunk]]:
        chunk_id = f"parent_{document_id}_{index:04d}"
        parent = ParentChunk(
            document_id=document_id,
            chunk_id=chunk_id,
            text=text,
            token_count=len(tokens),
            metadata={},
            child_chunk_ids=[]
        )

        child_id = f"child_{document_id}_{index:04d}"

        if len(tokens) <- CHILDREN_MAX_TOKENS:
            child = ChildChunk(
                parent_id=chunk_id,
                chunk_id=child_id,
                text=text,
                token_count=len(tokens),
                metadata={},
                document_id=document_id
            )
            parent.child_chunk_ids.append(child_id)
            return [parent], [child]
        
        children = self._chunk_children(parent, document_id)

        return [parent], children

    def _create_parents(self, tokens: list[int], text: str, document_id: str) -> list[ParentChunk]:
        parents = []
        parent_index = 0
        stride = PARENT_MAX_TOKENS - PARENT_MIN_TOKENS

        start = 0
        while start < len(tokens):
            end = min(start + PARENT_MAX_TOKENS, len(tokens))

            if end == len(tokens) and (end - start) < PARENT_MIN_TOKENS and parents:
                pass

            chunk_tokens = tokens[start:end]
            chunk_text = self.tokenizer.decode(chunk_tokens)

            parent_chunk = ParentChunk(
                document_id=document_id,
                chunk_id=f"parent_{document_id}_{parent_index:04d}",
                text=chunk_text,
                token_count=len(chunk_tokens),
                metadata={},
                child_chunk_ids=[]
            )
            parents.append(parent_chunk)
            parent_index += 1

            if end == len(tokens):
                break
            start += stride

        return parents

    def _chunk_children(self, parent: ParentChunk, document_id: str) -> list[ChildChunk]:
        tokens = self.tokenizer.encode(parent.text)

        if len(tokens) <= CHILDREN_MAX_TOKENS:
            child = ChildChunk(
                parent_id=parent.chunk_id,
                chunk_id=f"child_{parent.chunk_id}_0000",
                text=parent.text,
                token_count=len(tokens),
                metadata={},
                document_id=document_id
            )
            parent.child_chunk_ids.append(child.chunk_id)
            return [child]

        children = []
        child_index = 0
        stride = CHILDREN_MAX_TOKENS - CHILDREN_OVERLAP_TOKENS

        start = 0
        while(start < len(tokens)):
            end = min(start + CHILDREN_MAX_TOKENS, len(tokens))

            chunk_tokens = tokens[start:end]
            chunk_text = self.tokenizer.decode(chunk_tokens)

            child = ChildChunk(
                parent_id=parent.chunk_id,
                chunk_id=f"child_{parent.chunk_id}_{child_index:04d}",
                text=chunk_text,
                token_count=len(chunk_tokens),
                metadata={},
                document_id=document_id
            )
            children.append(child)
            parent.child_chunk_ids.append(child.chunk_id)
            child_index += 1

            if end == len(tokens):
                break
            start += stride

        return children