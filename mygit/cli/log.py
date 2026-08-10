from pathlib import Path

import typer

from mygit.application.reference_service import ReferenceService
from mygit.core.objects import Commit
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem
from mygit.infrastructure.object_store import ObjectStore


def log() -> None:
    """Show commit history."""

    repository = Repository(Path.cwd())

    if not repository.head_file.exists():
        typer.echo("No commits yet.")
        return

    filesystem = FileSystem()
    references = ReferenceService(filesystem)

    try:
        commit_hash = references.get_head_commit(repository)
    except FileNotFoundError:
        typer.echo("Current branch does not point to a valid commit.")
        raise typer.Exit(code=1)

    if not commit_hash:
        typer.echo("No commits yet.")
        return

    object_store = ObjectStore(repository.objects_dir)

    while commit_hash:
        try:
            data = object_store.read(commit_hash)
            commit = Commit.deserialize(data)
        except FileNotFoundError:
            typer.echo(f"Commit object not found: {commit_hash}")
            raise typer.Exit(code=1)

        typer.echo(f"commit {commit_hash}")
        typer.echo(f"Author: {commit.author}")
        typer.echo(f"Date:   {commit.timestamp}")
        typer.echo("")
        typer.echo(f"    {commit.message}")
        typer.echo("")

        if not commit.parent:
           break

        if commit.parent.startswith("ref: "):
            typer.echo(
                f"Invalid parent reference in commit {commit_hash}: "
                f"{commit.parent}"
            )
            break

        commit_hash = commit.parent