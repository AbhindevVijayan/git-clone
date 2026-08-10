from pathlib import Path

import typer

from mygit.core.objects import Commit, Tree
from mygit.core.repository import Repository
from mygit.infrastructure.object_store import ObjectStore


def show(commit_hash: str) -> None:
    """Show a commit and its tree."""

    repository = Repository(Path.cwd())
    object_store = ObjectStore(repository.objects_dir)

    try:
        commit_data = object_store.read(commit_hash)
        commit = Commit.deserialize(commit_data)
    except FileNotFoundError:
        typer.echo(f"Commit object not found: {commit_hash}")
        raise typer.Exit(code=1)

    typer.echo(f"commit {commit_hash}")
    typer.echo(f"Author: {commit.author}")
    typer.echo(f"Date:   {commit.timestamp}")
    typer.echo("")
    typer.echo(f"    {commit.message}")
    typer.echo("")

    tree_data = object_store.read(commit.tree)
    tree = Tree.deserialize(tree_data)

    typer.echo("Tree:")

    for path, object_hash in tree.entries.items():
        typer.echo(f"  {path} -> {object_hash}")