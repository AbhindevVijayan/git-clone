from pathlib import Path

import typer

from mygit.application.repository_service import RepositoryService
from mygit.infrastructure.filesystem import FileSystem


def init() -> None:
    """Initialize a MyGit repository in the current directory."""
    filesystem = FileSystem()
    service = RepositoryService(filesystem)

    service.initialize(Path.cwd())

    typer.echo("Initialized empty MyGit repository.")
