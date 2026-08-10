from pathlib import Path

from mygit.utils.hashing import hash_bytes


class ObjectStore:
    """Store and retrieve MyGit objects."""

    def __init__(self, objects_dir: Path) -> None:
        self.objects_dir = objects_dir

    def store(self, data: bytes) -> str:
        """Store data and return its content hash."""

        object_hash = hash_bytes(data)
        object_path = self.objects_dir / object_hash

        object_path.write_bytes(data)

        return object_hash
    def read(self, object_hash: str) -> bytes:
        """Read an object by its hash."""

        object_path = self.objects_dir / object_hash

        if not object_path.exists():
            raise FileNotFoundError(
                 f"Object not found: {object_hash}"
            )

        return object_path.read_bytes()