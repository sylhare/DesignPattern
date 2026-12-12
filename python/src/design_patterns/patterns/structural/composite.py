from abc import ABC, abstractmethod
from typing import List


class FileSystemNode(ABC):
    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def get_size(self) -> int:
        pass


class FileNode(FileSystemNode):
    def __init__(self, name: str, size: int) -> None:
        self._name = name
        self._size = size

    def get_name(self) -> str:
        return self._name

    def get_size(self) -> int:
        return self._size


class DirectoryNode(FileSystemNode):
    def __init__(self, name: str) -> None:
        self._name = name
        self._children: List[FileSystemNode] = []

    def get_name(self) -> str:
        return self._name

    def add(self, child: FileSystemNode) -> "DirectoryNode":
        self._children.append(child)
        return self

    def remove(self, child: FileSystemNode) -> "DirectoryNode":
        if child in self._children:
            self._children.remove(child)
        return self

    def get_children(self) -> List[FileSystemNode]:
        return list(self._children)

    def get_size(self) -> int:
        return sum(child.get_size() for child in self._children)
