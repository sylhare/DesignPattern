from abc import ABC, abstractmethod
from typing import List


class Command(ABC):
    @abstractmethod
    def execute(self) -> None:
        pass

    @abstractmethod
    def undo(self) -> None:
        pass


class TextDocument:
    def __init__(self) -> None:
        self._content: str = ""

    def append(self, text: str) -> None:
        self._content += text

    def delete_end(self, length: int) -> None:
        if length > 0:
            self._content = self._content[:-length] if length <= len(self._content) else ""

    def get_text(self) -> str:
        return self._content

    def clear(self) -> None:
        self._content = ""


class AppendTextCommand(Command):
    def __init__(self, document: TextDocument, text_to_append: str) -> None:
        self._document = document
        self._text = text_to_append

    def execute(self) -> None:
        self._document.append(self._text)

    def undo(self) -> None:
        self._document.delete_end(len(self._text))


class CommandHistory:
    def __init__(self) -> None:
        self._history: List[Command] = []

    def execute_command(self, command: Command) -> None:
        command.execute()
        self._history.append(command)

    def undo(self) -> bool:
        if not self._history:
            return False
        command = self._history.pop()
        command.undo()
        return True

    @property
    def history_length(self) -> int:
        return len(self._history)
