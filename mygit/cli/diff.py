from pathlib import Path
import difflib

import typer

from mygit.core.index import Index
from mygit.core.repository import Repository
from mygit.infrastructure.object_store import ObjectStore


def diff() -> None:
    """Show changes between the working tree and index."""

    repository = Repository(Path.cwd())

    if not repository.git_dir.exists():
        typer.echo("Not a MyGit repository.")
        raise typer.Exit(code=1)

    index = Index(repository.index_file)
    indexed_files = index.entries()

    object_store = ObjectStore(repository.objects_dir)

    for file_path, indexed_hash in indexed_files.items():
        path = repository.root / file_path

        indexed_data = object_store.read(indexed_hash).decode("utf-8")

        # File was deleted
        if not path.exists():
            old_lines = indexed_data.splitlines(keepends=True)

            typer.echo(f"diff -- {file_path}")

            diff_lines = difflib.unified_diff(
                old_lines,
                [],
                fromfile=f"a/{file_path}",
                tofile="/dev/null",
            )

            for line in diff_lines:
                typer.echo(line, nl=False)

            continue

        current_data = path.read_text(encoding="utf-8")

        if current_data == indexed_data:
            continue

        old_lines = indexed_data.splitlines(keepends=True)
        new_lines = current_data.splitlines(keepends=True)

        typer.echo(f"diff -- {file_path}")

        diff_lines = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
        )

        for line in diff_lines:
            typer.echo(line, nl=False)