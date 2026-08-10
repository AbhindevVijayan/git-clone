from pathlib import Path

import typer

from mygit.application.staging_service import StagingService
from mygit.core.index import Index
from mygit.infrastructure.object_store import ObjectStore


def add(file_path: str) -> None:
    """Stage a file."""

    path = Path(file_path)

    if not path.exists():
        typer.echo(f"File not found: {file_path}")
        raise typer.Exit(code=1)

    object_store = ObjectStore(Path(".mygit/objects"))
    index = Index(Path(".mygit/index"))

    service = StagingService(object_store, index)

    object_hash = service.add(path)

    typer.echo(f"Staged {file_path}")
    typer.echo(f"Object: {object_hash}")