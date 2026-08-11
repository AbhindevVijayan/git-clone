from pathlib import Path


class Index:
    """Tracks paths and their corresponding object hashes."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def add(self, file_path: Path, object_hash: str) -> None:
        """Add or update a file in the index."""

        entries = self.entries()

        entries[file_path] = object_hash

        lines = [
            f"{path}|{object_hash}"
            for path, object_hash in entries.items()
        ]

        self.path.write_text(
            "\n".join(lines) + "\n",
             encoding="utf-8",
        )
            
    def entries(self) -> dict[Path, str]:
        """Return indexed file paths and their object hashes."""

        if not self.path.exists():
           return {}

        entries = {}

        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line:
               continue

            file_path, object_hash = line.split("|", 1)
            entries[Path(file_path)] = object_hash

        return entries
    
    def clear(self) -> None:
       """Clear all staged entries."""

       self.path.write_text(
           "",
           encoding="utf-8",
        )
       
    def remove(self, file_path: Path) -> None:
        """Remove a file from the staging index."""

        entries = self.entries()

        if file_path not in entries:
            return

        del entries[file_path]

        lines = [
            f"{path}|{object_hash}"
            for path, object_hash in entries.items()
        ]

        self.path.write_text(
            "\n".join(lines) + ("\n" if lines else ""),
             encoding="utf-8",
        )