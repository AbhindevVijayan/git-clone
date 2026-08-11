
from pathlib import Path

import typer

from mygit.application.reference_service import ReferenceService
from mygit.core.objects import Commit, Tree
from mygit.core.index import Index
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem
from mygit.infrastructure.object_store import ObjectStore
from mygit.utils.hashing import hash_bytes


def status() -> None:
    """Show the status of the current MyGit repository."""

    repository = Repository(Path.cwd())

    if not repository.git_dir.exists():
        typer.echo("Not a MyGit repository.")
        raise typer.Exit(code=1)

    filesystem = FileSystem()
    references = ReferenceService(filesystem)

    index = Index(repository.index_file)
    indexed_files = index.entries()

    object_store = ObjectStore(repository.objects_dir)

    # ---------------------------------------------------------
    # Load HEAD commit
    # ---------------------------------------------------------

    head_files: dict[Path, str] = {}

    try:
        head_commit_hash = references.get_head_commit(repository)
    except FileNotFoundError:
        head_commit_hash = None

    if head_commit_hash:
        try:
            commit_data = object_store.read(head_commit_hash)
            commit = Commit.deserialize(commit_data)

            tree_data = object_store.read(commit.tree)
            tree = Tree.deserialize(tree_data)

            head_files = {
                Path(path): object_hash
                for path, object_hash in tree.entries.items()
            }

        except FileNotFoundError:
            typer.echo(
                "Current branch does not point to a valid commit."
            )
            raise typer.Exit(code=1)

    # ---------------------------------------------------------
    # Working tree
    # ---------------------------------------------------------

    working_tree_files = repository.working_tree_files()

    working_files: dict[Path, str] = {}

    for file_path in working_tree_files:
        relative_path = file_path.relative_to(repository.root)

        working_files[relative_path] = hash_bytes(
            file_path.read_bytes()
        )

    # ---------------------------------------------------------
    # HEAD -> INDEX
    #
    # Detect staged changes.
    # ---------------------------------------------------------

    staged_added: list[Path] = []
    staged_modified: list[Path] = []
    staged_deleted: list[Path] = []

    all_head_index_paths = set(head_files) | set(indexed_files)

    for path in sorted(all_head_index_paths):
        head_hash = head_files.get(path)
        index_hash = indexed_files.get(path)

        # Added to staging area.
        if head_hash is None and index_hash is not None:
            staged_added.append(path)

        # Removed from staging area.
        elif head_hash is not None and index_hash is None:
            staged_deleted.append(path)

        # Changed between HEAD and index.
        elif head_hash != index_hash:
            staged_modified.append(path)

    # ---------------------------------------------------------
    # INDEX -> WORKING TREE
    #
    # Detect unstaged changes.
    # ---------------------------------------------------------

    unstaged_modified: list[Path] = []
    unstaged_deleted: list[Path] = []

    for path, indexed_hash in indexed_files.items():
        working_hash = working_files.get(path)

        # File deleted from working tree.
        if working_hash is None:
            unstaged_deleted.append(path)

        # File changed after staging.
        elif working_hash != indexed_hash:
            unstaged_modified.append(path)

    # ---------------------------------------------------------
    # Untracked files
    # ---------------------------------------------------------

    untracked_files = sorted(
        path
        for path in working_files
        if path not in indexed_files
    )

    # ---------------------------------------------------------
    # Output
    # ---------------------------------------------------------

    typer.echo("On MyGit repository.")
    typer.echo("")

    has_changes = (
        staged_added
        or staged_modified
        or staged_deleted
        or unstaged_modified
        or unstaged_deleted
        or untracked_files
    )

    if staged_added or staged_modified or staged_deleted:
        typer.echo("Changes to be committed:")

        for path in staged_added:
            typer.echo(f"  new file:   {path}")

        for path in staged_modified:
            typer.echo(f"  modified:   {path}")

        for path in staged_deleted:
            typer.echo(f"  deleted:    {path}")

        typer.echo("")

    if unstaged_modified or unstaged_deleted:
        typer.echo("Changes not staged for commit:")

        for path in unstaged_modified:
            typer.echo(f"  modified:   {path}")

        for path in unstaged_deleted:
            typer.echo(f"  deleted:    {path}")

        typer.echo("")

    if untracked_files:
        typer.echo("Untracked files:")

        for path in untracked_files:
            typer.echo(f"  {path}")

        typer.echo("")

    if not has_changes:
        typer.echo("Nothing to commit, working tree clean.")
