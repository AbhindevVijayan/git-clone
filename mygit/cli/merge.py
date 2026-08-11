from pathlib import Path

import typer

from mygit.application.commit_service import CommitService
from mygit.application.merge_service import MergeService
from mygit.application.reference_service import ReferenceService
from mygit.application.working_tree_service import WorkingTreeService
from mygit.core.index import Index
from mygit.core.repository import Repository
from mygit.infrastructure.filesystem import FileSystem
from mygit.infrastructure.object_store import ObjectStore


def merge(
    branch_name: str | None = typer.Argument(None),
    abort: bool = typer.Option(
        False,
        "--abort",
    ),
) -> None:
    """Merge a branch into the current branch."""

    repository = Repository(Path.cwd())

    if not repository.git_dir.exists():
        typer.echo("Not a MyGit repository.")
        raise typer.Exit(code=1)

    filesystem = FileSystem()
    object_store = ObjectStore(repository.objects_dir)
    index = Index(repository.index_file)
    references = ReferenceService(filesystem)

    merge_head_file = repository.git_dir / "MERGE_HEAD"
    merge_orig_head_file = repository.git_dir / "MERGE_ORIG_HEAD"

    # ---------------------------------------------------------
    # Abort an in-progress merge
    # ---------------------------------------------------------
    if abort:
        if not merge_head_file.exists():
            typer.echo("No merge in progress.")
            raise typer.Exit(code=1)

        if not merge_orig_head_file.exists():
            typer.echo(
                "Cannot abort merge: original HEAD not found."
            )
            raise typer.Exit(code=1)

        original_commit = merge_orig_head_file.read_text(
            encoding="utf-8"
        ).strip()

        working_tree = WorkingTreeService(
            object_store=object_store,
            filesystem=filesystem,
            index=index,
        )

        references.update_current_branch(
            repository,
            original_commit,
        )

        working_tree.restore(
            repository,
            original_commit,
        )

        merge_head_file.unlink()
        merge_orig_head_file.unlink()

        typer.echo("Merge aborted.")
        return

    # ---------------------------------------------------------
    # Normal merge requires a branch name
    # ---------------------------------------------------------
    if not branch_name:
        typer.echo("Error: branch name is required.")
        typer.echo("Usage: mygit merge <branch_name>")
        typer.echo("       mygit merge --abort")
        raise typer.Exit(code=1)

    # ---------------------------------------------------------
    # Verify target branch
    # ---------------------------------------------------------
    if not references.branch_exists(
        repository,
        branch_name,
    ):
        typer.echo(
            f"Branch '{branch_name}' does not exist."
        )
        raise typer.Exit(code=1)

    # ---------------------------------------------------------
    # Build services
    # ---------------------------------------------------------
    commit_service = CommitService(
        object_store=object_store,
        index=index,
        reference_service=references,
    )

    working_tree = WorkingTreeService(
        object_store=object_store,
        filesystem=filesystem,
        index=index,
    )

    merge_service = MergeService(
        commit_service=commit_service,
        reference_service=references,
        working_tree_service=working_tree,
    )

    # ---------------------------------------------------------
    # Get current and target commits
    # ---------------------------------------------------------
    current_commit = references.get_head_commit(
        repository
    )

    target_commit = references.get_branch_commit(
        repository,
        branch_name,
    )

    # ---------------------------------------------------------
    # Case 1: Target is already contained in current branch
    # ---------------------------------------------------------
    if commit_service.is_ancestor(
        target_commit,
        current_commit,
    ):
        typer.echo(
            f"Already up to date with '{branch_name}'."
        )
        return

    # ---------------------------------------------------------
    # Case 2: Fast-forward merge
    # ---------------------------------------------------------
    if commit_service.is_ancestor(
        current_commit,
        target_commit,
    ):
        merge_service.fast_forward(
            repository,
            branch_name,
        )

        typer.echo(
            f"Fast-forwarded current branch to "
            f"{target_commit}"
        )
        return

    # ---------------------------------------------------------
    # Case 3: True three-way merge
    # ---------------------------------------------------------
    base_commit = merge_service.find_common_ancestor(
        current_commit,
        target_commit,
    )

    merged_entries, conflicts = (
        merge_service.compare_trees(
            base_commit,
            current_commit,
            target_commit,
        )
    )

    # ---------------------------------------------------------
    # Conflicts detected
    # ---------------------------------------------------------
    if conflicts:
        # Save the target commit.
        merge_head_file.write_text(
            target_commit,
            encoding="utf-8",
        )

        # Save the original HEAD so --abort can restore it.
        merge_orig_head_file.write_text(
            current_commit,
            encoding="utf-8",
        )

        current_tree = merge_service._commit_tree(
            current_commit
        )

        target_tree = merge_service._commit_tree(
            target_commit
        )

        for file_path in conflicts:
            current_hash = current_tree[file_path]
            target_hash = target_tree[file_path]

            merge_service.write_conflict(
                repository=repository,
                file_path=file_path,
                current_hash=current_hash,
                target_hash=target_hash,
                target_branch=branch_name,
            )

        typer.echo("Merge conflict(s) detected.")
        typer.echo(
            "Resolve the conflicts, then run:"
        )
        typer.echo(
            "  mygit add <file>"
        )
        typer.echo(
            '  mygit commit -m "Merge ..."'
        )

        return

    # ---------------------------------------------------------
    # No conflicts
    # ---------------------------------------------------------

    index.clear()

    for file_path, object_hash in merged_entries.items():
        index.add(
            Path(file_path),
            object_hash,
        )

    # Create a proper two-parent merge commit.
    commit_hash = commit_service.merge_commit(
        repository=repository,
        message=(
            f"Merge {branch_name} into current branch"
        ),
        author="Abhindev",
        second_parent=target_commit,
    )

    # Restore merged tree into working directory.
    working_tree.restore(
        repository,
        commit_hash,
    )

    # Clean up merge state if any stale files exist.
    if merge_head_file.exists():
        merge_head_file.unlink()

    if merge_orig_head_file.exists():
        merge_orig_head_file.unlink()

    typer.echo(
        f"Merged '{branch_name}' into current branch."
    )

    typer.echo(
        f"Created merge commit {commit_hash}"
    )