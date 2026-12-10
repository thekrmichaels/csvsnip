from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Tuple


@dataclass(frozen=True)
class Source:
    path: Path
    delimiter: str = ","
    encoding: str = "utf-8-sig"

    def __post_init__(self):
        object.__setattr__(self, "path", Path(self.path))

        if len(self.delimiter) != 1:
            raise ValueError("Delimiter must be a single character.")


@dataclass(frozen=True)
class Span:
    """1-based inclusive range. None means an open bound."""
    start: Optional[int] = None
    end: Optional[int] = None

    def __post_init__(self):
        if self.start is not None and self.start < 1:
            raise ValueError("Start must be >= 1.")

        if self.end is not None and self.end < 1:
            raise ValueError("End must be >= 1.")

        if self.start is not None and self.end is not None and self.end < self.start:
            raise ValueError("End must be >= start.")

    def contains(self, index: int) -> bool:
        return (self.start is None or index >= self.start) and (self.end is None or index <= self.end)


@dataclass(frozen=True)
class Slice:
    source: Source
    rows: Span = field(default_factory=Span)
    columns: Span = field(default_factory=Span)


@dataclass(frozen=True)
class PartitionRows:
    source: Source
    size: int


@dataclass(frozen=True)
class Entity:
    name: str
    fields: Tuple[str, ...]
    deduplicate_by_key: bool = False

    def __post_init__(self):
        if not self.name or Path(self.name).name != self.name:
            raise ValueError("Name must be a simple filename.")

        if len(set(self.fields)) != len(self.fields):
            raise ValueError("Entity fields must be unique.")


@dataclass(frozen=True)
class Decompose:
    source: Source
    key: str
    entities: Tuple[Entity, ...]
