from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Blob:
    """Represents the contents of a file."""

    data: bytes

@dataclass
class Commit:
    tree: str
    message: str
    author: str
    timestamp: datetime
    parent: str | None = None
    parent2: str | None = None

    def serialize(self) -> bytes:
        lines = [
            f"tree {self.tree}",
        ]

        if self.parent:
            lines.append(f"parent {self.parent}")

        if self.parent2:
            lines.append(f"parent {self.parent2}")

        lines.extend([
            f"author {self.author}",
            f"timestamp {self.timestamp.isoformat()}",
            "",
            self.message,
        ])

        return "\n".join(lines).encode("utf-8")

    @classmethod
    def deserialize(cls, data: bytes) -> "Commit":
        text = data.decode("utf-8")

        header, message = text.split("\n\n", 1)

        values = {}
        parents = []

        for line in header.splitlines():
            key, value = line.split(" ", 1)

            if key == "parent":
                parents.append(value)
            else:
                values[key] = value

        return cls(
            tree=values["tree"],
            parent=parents[0] if len(parents) > 0 else None,
            parent2=parents[1] if len(parents) > 1 else None,
            author=values["author"],
            timestamp=datetime.fromisoformat(values["timestamp"]),
            message=message.rstrip("\n"),
        )
@dataclass(frozen=True, slots=True)  
class Tree:
    """Represents a snapshot of files."""

    entries: dict[str, str]

    def serialize(self) -> bytes:
        """Convert the tree into bytes for storage."""

        lines = [
            f"{path} {object_hash}"
            for path, object_hash in sorted(self.entries.items())
        ]

        return "\n".join(lines).encode("utf-8")
    
    @classmethod
    def deserialize(cls, data: bytes) -> "Tree":
        """Deserialize a tree from stored bytes."""

        entries: dict[str, str] = {}

        for line in data.decode("utf-8").splitlines():
            if not line:
                continue

            path, object_hash = line.split(" ", 1)
            entries[path] = object_hash

        return cls(entries=entries)