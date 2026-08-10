from pathlib import Path


class FileSystem:

    def create_directory(self, path: Path) -> None:
        """Create a directory."""
        path.mkdir(parents=True, exist_ok=True)

    def create_file(self, path: Path) -> None:
        """Create a file."""
        path.touch()

    def exists(self, path: Path) -> bool:
        """Check whether a path exists."""
        return path.exists()

    def read_text(self, path: Path) -> str:
        """Read text from a file."""
        return path.read_text()

    def write_text(self, path: Path, text: str) -> None:
        """Write text to a file."""
        path.write_text(text)

    def delete(self, path: Path) -> None:
        """Delete a file or directory."""
        if path.is_dir():
            path.rmdir()
        else:
            path.unlink()

    def is_directory(self, path: Path) -> bool:
        """Check whether a path is a directory."""
        return path.is_dir()
    
    def write_bytes(self, path: Path, data: bytes) -> None:
        """Write binary data to a file."""

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_bytes(data)