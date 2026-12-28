import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    cities_file: str
    report_file: str
    log_file: str
    max_quantity: int


def read_settings(path):
    """Read the settings file, such as config.toml."""
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    return Settings(data["cities_file"], data["report_file"], data["log_file"], data["max_quantity"])
