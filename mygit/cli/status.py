from pathlib import Path

import typer

from mygit.core.index import Index
from mygit.core.repository import Repository
from mygit.utils.hashing import hash_bytes

def status() -> None:
    """Show the status of the current MyGit repository."""

    repository = Repository(Path.cwd())

    if not repository.git_dir.exists():
        typer.echo("Not a MyGit repository.")
        raise typer.Exit(code=1)

    index = Index(repository.index_file)
    indexed_files = index.entries()

    working_tree_files = repository.working_tree_files()

    untracked_files = []
    modified_files = []

    for file in working_tree_files:
        relative_path = file.relative_to(repository.root)

        if relative_path not in indexed_files:
            untracked_files.append(relative_path)
            continue

        current_hash = hash_bytes(file.read_bytes())
        indexed_hash = indexed_files[relative_path]

        if current_hash != indexed_hash:
            modified_files.append(relative_path)

    typer.echo("On MyGit repository.")
    typer.echo("")

    if modified_files:
        typer.echo("Changes not staged:")

        for file in modified_files:
            typer.echo(f"  modified: {file}")

        typer.echo("")

    if untracked_files:
        typer.echo("Untracked files:")

        for file in untracked_files:
            typer.echo(f"  {file}")

    if not modified_files and not untracked_files:
        typer.echo("Nothing to commit, working tree clean.")