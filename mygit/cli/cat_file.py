from pathlib import Path

import typer

from mygit.core.repository import Repository
from mygit.infrastructure.object_store import ObjectStore


def cat_file(object_hash: str) -> None:
    """Display the contents of a MyGit object."""

    repository = Repository(Path.cwd())
    object_store = ObjectStore(repository.objects_dir)

    try:
        data = object_store.read(object_hash)
    except FileNotFoundError:
        typer.echo(f"Object not found: {object_hash}")
        raise typer.Exit(code=1)

    typer.echo(data.decode("utf-8"))