from pathlib import Path

from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem


class RepositoryService:
    """Application service for repository operations."""

    def __init__(self, filesystem: FileSystem) -> None:
        self.filesystem = filesystem
        
        
        
    def initialize(self, root: Path) -> Repository:
        """Initialize a MyGit repository at the given root path."""
        repository = Repository(root)

        self.filesystem.create_directory(repository.git_dir)
        self.filesystem.create_directory(repository.objects_dir)
        self.filesystem.create_directory(repository.refs_dir)

        self.filesystem.create_file(repository.head_file)
        self.filesystem.create_file(repository.index_file)

        return repository