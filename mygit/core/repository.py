


# the repo class may include > Root path, .mygit path,objects path, refers path, head path, index path
# 
"""repo model
   
   -reps a mygit repo
   -store the repo's imp paths
   -provides a single source of truth for repo strycture
   
   Does Not: - perform file system ops.
             -execute git commands.
             -Handle CLI interactions.



"""


from pathlib import Path
from dataclasses import dataclass, field

@dataclass(slots=True)

class Repository:
    
    root: Path
    git_dir:Path = field(init=False)
    objects_dir:Path = field(init=False)
    refs_dir:Path = field(init=False)
    heads_dir: Path = field(init=False)
    head_file:Path = field(init=False)
    index_file:Path = field(init=False)
    
    def __post_init__(self):
        self.git_dir = self.root / ".mygit"
        self.objects_dir = self.git_dir / "objects"
        self.refs_dir = self.git_dir / "refs"
        self.heads_dir = self.refs_dir / "heads"
        self.head_file = self.git_dir/ "HEAD"
        self.index_file = self.git_dir / "index"
    
    def working_tree_files(self) -> list[Path]:
        """Return files in the working tree."""
        ignored_directories = {
            self.git_dir,
            self.root / ".git",
            self.root / "venv",
            
        }

        return [
            path
            for path in self.root.rglob("*")
            if path.is_file()
            and "__pycache__" not in path.parts
            and not any(
                ignored_directory in path.parents
                for ignored_directory in ignored_directories
            )
        ]
    
    