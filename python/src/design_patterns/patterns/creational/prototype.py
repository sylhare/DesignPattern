import copy
from typing import Any, Dict, List, Optional


class DocumentPrototype:
    def __init__(
        self,
        title: str,
        content: str,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.title = title
        self.content = content
        self.tags = list(tags) if tags is not None else []
        self.metadata = dict(metadata) if metadata is not None else {}

    def clone(self) -> "DocumentPrototype":
        return DocumentPrototype(
            title=self.title,
            content=self.content,
            tags=copy.deepcopy(self.tags),
            metadata=copy.deepcopy(self.metadata),
        )
