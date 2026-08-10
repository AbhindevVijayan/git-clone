from pathlib import Path

import typer

from mygit.application.commit_service import CommitService
from mygit.application.reference_service import ReferenceService
from mygit.core.index import Index
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem
from mygit.infrastructure.object_store import ObjectStore


def commit(
    message: str = typer.Option(..., "--message", "-m"),
) -> None:
    """Create a commit from the staged files."""

    repository = Repository(Path.cwd())

    file_system = FileSystem()
    object_store = ObjectStore(repository.objects_dir)
    index = Index(repository.index_file)
    reference_service = ReferenceService(file_system)

    service = CommitService(
        object_store=object_store,
        index=index,
        reference_service=reference_service,
    )

    try:
        commit_hash = service.commit(
            repository=repository,
            message=message,
            author="Abhindev",
        )
    except ValueError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1)

    typer.echo(f"[{commit_hash}] {message}")