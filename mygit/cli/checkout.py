from pathlib import Path

import typer

from mygit.application.reference_service import ReferenceService
from mygit.application.working_tree_service import WorkingTreeService
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem
from mygit.infrastructure.object_store import ObjectStore
from mygit.core.index import Index

def checkout(branch_name: str) -> None:
    """Switch to a branch."""

    repository = Repository(Path.cwd())

    filesystem = FileSystem()
    object_store = ObjectStore(repository.objects_dir)

    references = ReferenceService(filesystem)

    if not references.branch_exists(
        repository,
        branch_name,
    ):
        typer.echo(
            f"Branch '{branch_name}' does not exist."
        )
        raise typer.Exit(code=1)

    commit_hash = references.get_branch_commit(
        repository,
        branch_name,
    )
    
    index = Index(repository.index_file)
    working_tree = WorkingTreeService(
        object_store=object_store,
        filesystem=filesystem,
        index=index,
    )

    try:
        working_tree.restore(
            repository,
            commit_hash,
        )
    except FileNotFoundError:
        typer.echo(
            f"Commit object not found: {commit_hash}"
        )
        raise typer.Exit(code=1)

    references.checkout_branch(
        repository,
        branch_name,
    )

    typer.echo(
        f"Switched to branch '{branch_name}'"
    )