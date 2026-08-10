from mygit.core.objects import Commit, Tree
from mygit.core.repository import Repository
from mygit.core.index import Index
from mygit.infrastructure.filesystem import FileSystem
from mygit.infrastructure.object_store import ObjectStore
from pathlib import Path


class WorkingTreeService:
    """Restore the working tree from a commit."""

    def __init__(
        self,
        object_store: ObjectStore,
        filesystem: FileSystem,
        index: Index,
    ) -> None:
        self.object_store = object_store
        self.filesystem = filesystem
        self.index = index

    def restore(
        self,
        repository: Repository,
        commit_hash: str,
    ) -> None:
        """Restore files and index from a commit."""

        commit_data = self.object_store.read(commit_hash)
        commit = Commit.deserialize(commit_data)

        tree_data = self.object_store.read(commit.tree)
        tree = Tree.deserialize(tree_data)

        # Rebuild the index from the checked-out tree.
        self.index.clear()

        for file_path, object_hash in tree.entries.items():
            path = repository.root / file_path

            data = self.object_store.read(object_hash)

            self.filesystem.write_bytes(
                path,
                data,
            )

            self.index.add(
                Path(file_path),
                object_hash,
            )