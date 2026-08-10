from pathlib import Path

from mygit.core.index import Index
from mygit.infrastructure.object_store import ObjectStore


class StagingService:
    """Handles adding files to the MyGit staging area."""

    def __init__(
        self,
        object_store: ObjectStore,
        index: Index,
    ) -> None:
        self.object_store = object_store
        self.index = index

    def add(self, file_path: Path) -> str:
        """Store a file and add it to the index."""

        data = file_path.read_bytes()

        object_hash = self.object_store.store(data)

        self.index.add(file_path, object_hash)

        return object_hash