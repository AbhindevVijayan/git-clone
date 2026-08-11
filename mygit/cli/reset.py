from pathlib import Path

import typer

from mygit.core.index import Index
from mygit.core.repository import Repository


def reset(file_path: str) -> None:
    """Unstage a file."""

    repository = Repository(Path.cwd())

    if not repository.git_dir.exists():
        typer.echo("Not a MyGit repository.")
        raise typer.Exit(code=1)

    path = Path(file_path)

    index = Index(repository.index_file)

    if path not in index.entries():
        typer.echo(f"File is not staged: {file_path}")
        raise typer.Exit(code=1)

    index.remove(path)

    typer.echo(f"Unstaged {file_path}")