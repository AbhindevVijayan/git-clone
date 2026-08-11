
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

    merge_head_file = repository.git_dir / "MERGE_HEAD"

    try:
        if merge_head_file.exists():
            second_parent = merge_head_file.read_text(
                encoding="utf-8"
            ).strip()

            if not second_parent:
                raise ValueError(
                    "MERGE_HEAD is empty."
                )

            commit_hash = service.merge_commit(
                repository=repository,
                message=message,
                author="Abhindev",
                second_parent=second_parent,
            )

            merge_head_file.unlink()

        else:
            commit_hash = service.commit(
                repository=repository,
                message=message,
                author="Abhindev",
            )

    except ValueError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1)

    typer.echo(f"[{commit_hash}] {message}")

