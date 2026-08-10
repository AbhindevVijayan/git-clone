from pathlib import Path

import typer

from mygit.application.reference_service import ReferenceService
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem


def branch(branch_name: str) -> None:
    """Create a branch at the current commit."""

    repository = Repository(Path.cwd())

    if not repository.head_file.exists():
        typer.echo("No commits yet.")
        raise typer.Exit(code=1)

    commit_hash = repository.head_file.read_text(
        encoding="utf-8"
    ).strip()

    if not commit_hash:
        typer.echo("No commits yet.")
        raise typer.Exit(code=1)

    filesystem = FileSystem()
    service = ReferenceService(filesystem)

    if service.branch_exists(repository, branch_name):
        typer.echo(f"Branch '{branch_name}' already exists.")
        raise typer.Exit(code=1)

    service.create_branch(
        repository,
        branch_name,
        commit_hash,
    )

    typer.echo(
        f"Created branch '{branch_name}' at {commit_hash}"
    )