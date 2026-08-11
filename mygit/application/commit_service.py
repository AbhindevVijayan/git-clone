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
    
   
    def merge_commit(
        self,
        repository: Repository,
        message: str,
        author: str,
        second_parent: str,
    ) -> str:
        """Create a merge commit with two parents."""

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

        first_parent = self.reference_service.get_head_commit(
            repository
        )

        commit = Commit(
            tree=tree_hash,
            parent=first_parent,
            parent2=second_parent,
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

        # A successful merge is complete, so remove merge state.
        merge_head_file = repository.git_dir / "MERGE_HEAD"
        merge_orig_head_file = repository.git_dir / "MERGE_ORIG_HEAD"

        if merge_head_file.exists():
            merge_head_file.unlink()

        if merge_orig_head_file.exists():
            merge_orig_head_file.unlink()
   
        return commit_hash


    
    def is_ancestor(
        self,
        ancestor_hash: str,
        descendant_hash: str,
    ) -> bool:
        """Return whether ancestor_hash is an ancestor of descendant_hash."""

        visited: set[str] = set()
        stack = [descendant_hash]

        while stack:
            current_hash = stack.pop()

            if current_hash in visited:
                continue

            visited.add(current_hash)

            if current_hash == ancestor_hash:
                return True

            data = self.object_store.read(current_hash)
            commit = Commit.deserialize(data)

            if commit.parent:
                stack.append(commit.parent)

            if commit.parent2:
                stack.append(commit.parent2)

        return False