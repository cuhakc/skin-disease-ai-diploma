"""Image file storage outside the web root with random file names."""

import secrets
from pathlib import Path


class ImageStorage:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, data: bytes) -> str:
        name = f"{secrets.token_hex(16)}.jpg"
        (self.root / name).write_bytes(data)
        return name

    def path(self, name: str) -> Path:
        p = (self.root / name).resolve()
        if self.root.resolve() not in p.parents:
            raise ValueError("invalid storage path")
        return p

    def delete(self, name: str) -> None:
        try:
            self.path(name).unlink(missing_ok=True)
        except ValueError:
            pass
