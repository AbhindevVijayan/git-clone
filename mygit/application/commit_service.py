from datetime import datetime

from mygit.core.objects import Commit, Tree
from mygit.core.repository import Repository
from mygit.core.index import Index
from mygit.infrastructure.object_store import ObjectStore
from mygit.application.reference_service import ReferenceService


class CommitService:
    """Create commits from the staging index."""

    def __init__(
        self,
        object_store: ObjectStore,
        index: Index,
        reference_service: ReferenceService,
    ) -> None:
        self.object_store = object_store
        self.index = index
        self.reference_service = reference_service

    def commit(
        self,
        repository: Repository,
        message: str,
        author: str,
    ) -> str:
        """Create a commit from the current index."""

        entries = self.index.entries()

        if not entries:
            raise ValueError("Nothing to commit.")

        tree = Tree(
            entries={
                str(path): object_hash
                for path, object_hash in entries.items()
            }
        )

        tree_hash = self.object_store.store(
            tree.serialize()    
        )
        parent = None

        if repository.head_file.exists():
           parent = self.reference_service.get_head_commit(repository)

        commit = Commit(
            tree=tree_hash,
            parent=parent,
            message=message,
            author=author,
            timestamp=datetime.now(),
        )

        commit_hash = self.object_store.store(
            commit.serialize()
        )

        self.reference_service.update_current_branch(
            repository,
            commit_hash,
        )

        return commit_hash