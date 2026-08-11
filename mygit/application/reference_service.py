from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem


class ReferenceService:
    """Manage MyGit references."""

    def __init__(self, filesystem: FileSystem) -> None:
        self.filesystem = filesystem

    def update_head(self, repository: Repository, commit_hash: str) -> None:
        """Update HEAD to point directly to a commit."""

        self.filesystem.write_text(
            repository.head_file,
            commit_hash,
        )

    def create_branch(
        self,
        repository: Repository,
        branch_name: str,
        commit_hash: str,
    ) -> None:
        """Create a branch pointing to a commit."""

        branch_file = repository.heads_dir / branch_name

        self.filesystem.create_directory(repository.heads_dir)

        self.filesystem.write_text(
            branch_file,
            commit_hash,
        )

    def branch_exists(
        self,
        repository: Repository,
        branch_name: str,
    ) -> bool:
        """Check whether a branch exists."""

        branch_file = repository.heads_dir / branch_name

        return self.filesystem.exists(branch_file)

    def get_branch_commit(
        self,
        repository: Repository,
        branch_name: str,
    ) -> str:
        """Return the commit hash referenced by a branch."""

        branch_file = repository.heads_dir / branch_name

        return self.filesystem.read_text(branch_file).strip()
    
    
    def checkout_branch(
        self,
        repository: Repository,
        branch_name: str,
    ) -> None:
        """Make HEAD point to a branch."""

        if not self.branch_exists(repository, branch_name):
           raise ValueError(
               f"Branch '{branch_name}' does not exist."
            )

        self.filesystem.write_text(
             repository.head_file,
             f"ref: refs/heads/{branch_name}",
        )


    def get_head_commit(
       self,
       repository: Repository,
    ) -> str:
       """Resolve HEAD to the current commit hash."""

       head = self.filesystem.read_text(
           repository.head_file
       ).strip()

       if head.startswith("ref: "):
           reference = head[5:]

           branch_file = repository.git_dir / reference

           return self.filesystem.read_text(
               branch_file
            ).strip()

       return head
   
    def update_current_branch(
        self,
        repository: Repository,
        commit_hash: str,
    ) -> None:
        """Update the current branch to point to a commit."""

        head = self.filesystem.read_text(
            repository.head_file
        ).strip()

        if not head.startswith("ref: "):
            # Detached HEAD.
            self.update_head(repository, commit_hash)
            return

        reference = head[5:]
        branch_file = repository.git_dir / reference

        self.filesystem.write_text(
            branch_file,
            commit_hash,
        )
        
    def update_branch(
        self,
        repository: Repository,
        branch_name: str,
        commit_hash: str,
    ) -> None:
        """Move a branch to a commit."""

        branch_file = repository.heads_dir / branch_name

        if not self.branch_exists(repository, branch_name):
            raise ValueError(
                f"Branch '{branch_name}' does not exist."
        )

        self.filesystem.write_text(
            branch_file,
            commit_hash,
        )