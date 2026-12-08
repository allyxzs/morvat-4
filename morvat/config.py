"""Environment-backed settings for the local Morvat process."""
from dataclasses import dataclass
import os
from pathlib import Path


def _load_dotenv() -> None:
    """Read a tiny local .env file without adding a runtime dependency."""
    path = Path(".env")
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip(chr(34) + chr(39))
        os.environ.setdefault(key.strip(), value)


_load_dotenv()


@dataclass(frozen=True)
class MorvatConfig:
    host: str = os.getenv("MORVAT_HOST", "127.0.0.1")
    port: int = int(os.getenv("MORVAT_PORT", "8765"))
    memory_path: str = os.getenv("MORVAT_MEMORY_PATH", "./data/morvat_memory.db")
    max_source_bytes: int = 1_000_000


config = MorvatConfig()
