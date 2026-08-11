from mygit.application.commit_service import CommitService
from mygit.application.reference_service import ReferenceService
from mygit.application.working_tree_service import WorkingTreeService
from mygit.core.objects import Commit, Tree
from mygit.core.repository import Repository


class MergeService:
    """Handle MyGit branch merges."""

    def __init__(
        self,
        commit_service: CommitService,
        reference_service: ReferenceService,
        working_tree_service: WorkingTreeService,
    ) -> None:
        self.commit_service = commit_service
        self.reference_service = reference_service
        self.working_tree_service = working_tree_service

    def _read_commit(self, commit_hash: str) -> Commit:
        data = self.commit_service.object_store.read(
            commit_hash
        )
        return Commit.deserialize(data)

    def _read_tree(self, tree_hash: str) -> Tree:
        data = self.commit_service.object_store.read(
            tree_hash
        )
        return Tree.deserialize(data)

    def _commit_tree(self, commit_hash: str) -> dict[str, str]:
        commit = self._read_commit(commit_hash)
        tree = self._read_tree(commit.tree)

        return dict(tree.entries)

    def _get_parents(self, commit_hash: str) -> list[str]:
        """Return all parents of a commit."""

        commit = self._read_commit(commit_hash)

        parents = []

        if commit.parent:
            parents.append(commit.parent)

        if commit.parent2:
            parents.append(commit.parent2)

        return parents


    def find_common_ancestor(
        self,
        first_hash: str,
        second_hash: str,
    ) -> str:
        """Find a common ancestor of two commits."""

        ancestors = set()
        stack = [first_hash]

        while stack:
            current = stack.pop()

            if current in ancestors:
                continue

            ancestors.add(current)

            stack.extend(
                self._get_parents(current)
            )

        stack = [second_hash]

        while stack:
            current = stack.pop()

            if current in ancestors:
                return current

            stack.extend(
                self._get_parents(current)
            )

        raise ValueError(
            "No common ancestor found."
        )
        
    def compare_trees(
        self,
        base_hash: str,
        current_hash: str,
        target_hash: str,
    ) -> tuple[dict[str, str], list[str]]:
       """Compare three trees and return merged entries and conflicts."""

       base = self._commit_tree(base_hash)
       current = self._commit_tree(current_hash)
       target = self._commit_tree(target_hash)

       merged = {}
       conflicts = []

       all_paths = set(base) | set(current) | set(target)

       for path in sorted(all_paths):
           base_value = base.get(path)
           current_value = current.get(path)
           target_value = target.get(path)

           if current_value == target_value:
               merged[path] = current_value

           elif current_value == base_value:
               merged[path] = target_value

           elif target_value == base_value:
               merged[path] = current_value

           else:
               conflicts.append(path)

       return merged, conflicts    
   
   
    def write_conflict(
        self,
        repository: Repository,
        file_path: str,
        current_hash: str,
        target_hash: str,
        target_branch: str,
    ) -> None:
        """Write Git-style conflict markers to a file."""

        current_data = self.commit_service.object_store.read(
            current_hash
        ).decode("utf-8")

        target_data = self.commit_service.object_store.read(
           target_hash
        ).decode("utf-8")

        conflict_content = (
            "<<<<<<< HEAD\n"
            f"{current_data}"
            "\n=======\n"
            f"{target_data}"
            "\n"
            f">>>>>>> {target_branch}\n"
        )

        path = repository.root / file_path

        path.write_text(
            conflict_content,
            encoding="utf-8",
        )
   
   
   
    

    def fast_forward(
        self,
        repository: Repository,
        target_branch: str,
    ) -> str:
        """Fast-forward the current branch to target_branch."""

        current_commit = (
            self.reference_service.get_head_commit(repository)
        )

        target_commit = (
            self.reference_service.get_branch_commit(
                repository,
                target_branch,
            )
        )

        if not self.commit_service.is_ancestor(
            current_commit,
            target_commit,
        ):
            raise ValueError(
                "Fast-forward merge is not possible."
            )

        current_head = repository.head_file.read_text(
            encoding="utf-8"
        ).strip()

        if not current_head.startswith("ref: refs/heads/"):
            raise ValueError(
                "Cannot fast-forward detached HEAD."
            )

        current_branch = current_head[
            len("ref: refs/heads/") :
        ]

        self.reference_service.update_branch(
            repository,
            current_branch,
            target_commit,
        )

        self.working_tree_service.restore(
            repository,
            target_commit,
        )

        return target_commit
    
    
    
    def merge(
        self,
        repository: Repository,
        target_branch: str,
        message: str,
        author: str,
    ) -> tuple[str, list[str]]:
        """Merge target_branch into the current branch."""

        current_commit = (
            self.reference_service.get_head_commit(repository)
        )

        target_commit = (
            self.reference_service.get_branch_commit(
                repository,
                target_branch,
            )
        )

        base_commit = self.find_common_ancestor(
            current_commit,
            target_commit,
        )

        merged_tree, conflicts = self.compare_trees(
           base_commit,
           current_commit,
           target_commit,
        )

        if conflicts:
            current_tree = self._commit_tree(current_commit)
            target_tree = self._commit_tree(target_commit)

            for file_path in conflicts:
                self.write_conflict(
                   repository,
                   file_path,
                   current_tree[file_path],
                   target_tree[file_path],
                   target_branch,
                )

            return "", conflicts

    # Update the index with the merged tree.
        self.commit_service.index.clear()

        for path, object_hash in merged_tree.items():
            self.commit_service.index.add(
                repository.root / path,
                object_hash,
            )

        commit_hash = self.commit_service.merge_commit(
            repository=repository,
            message=message,
            author=author,
            second_parent=target_commit,
        )

        self.working_tree_service.restore(
           repository,
           commit_hash,
        )

        return commit_hash, []