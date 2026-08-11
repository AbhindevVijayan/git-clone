from pathlib import Path

import typer

from mygit.application.reference_service import ReferenceService
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem


def branch(
    branch_name: str | None = typer.Argument(
        None,
        help="Create a branch with this name, or list branches.",
    ),
) -> None:
    """Create or list branches."""

    repository = Repository(Path.cwd())

    if not repository.git_dir.exists():
        typer.echo("Not a MyGit repository.")
        raise typer.Exit(code=1)

    filesystem = FileSystem()
    service = ReferenceService(filesystem)

    # List branches
    if branch_name is None:
        if not repository.heads_dir.exists():
            typer.echo("No branches yet.")
            return

        current_head = filesystem.read_text(
            repository.head_file
        ).strip()

        current_branch = None

        if current_head.startswith("ref: refs/heads/"):
            current_branch = current_head[
                len("ref: refs/heads/") :
            ]

        branches = sorted(
            path.name
            for path in repository.heads_dir.iterdir()
            if path.is_file()
        )

        for name in branches:
            marker = "*" if name == current_branch else " "
            typer.echo(f"{marker} {name}")

        return

    # Create branch
    if not repository.head_file.exists():
        typer.echo("No commits yet.")
        raise typer.Exit(code=1)

    commit_hash = service.get_head_commit(repository)

    if not commit_hash:
        typer.echo("No commits yet.")
        raise typer.Exit(code=1)

    if service.branch_exists(repository, branch_name):
        typer.echo(f"Branch '{branch_name}' already exists.")
        raise typer.Exit(code=1)

    service.create_branch(
        repository,
        branch_name,
        commit_hash,
    )

    typer.echo(
        f"Created branch '{branch_name}' at {commit_hash}"
    )