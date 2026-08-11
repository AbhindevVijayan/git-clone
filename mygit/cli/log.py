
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

    visited: set[str] = set()
    stack: list[str] = [commit_hash]

    while stack:
        current_hash = stack.pop()

        if current_hash in visited:
            continue

        visited.add(current_hash)

        try:
            data = object_store.read(current_hash)
            commit = Commit.deserialize(data)
        except FileNotFoundError:
            typer.echo(
                f"Commit object not found: {current_hash}"
            )
            raise typer.Exit(code=1)

        typer.echo(f"commit {current_hash}")
        typer.echo(f"Author: {commit.author}")
        typer.echo(f"Date:   {commit.timestamp}")
        typer.echo("")

        if commit.parent2:
            typer.echo("Merge commit")
            typer.echo(f"Parent 1: {commit.parent}")
            typer.echo(f"Parent 2: {commit.parent2}")
            typer.echo("")

        typer.echo(f"    {commit.message}")
        typer.echo("")

        # Push both parents so merge history is traversed.
        #
        # Push parent2 first so parent1 is processed first
        # because the stack is LIFO.
        if commit.parent2:
            stack.append(commit.parent2)

        if commit.parent:
            stack.append(commit.parent)

