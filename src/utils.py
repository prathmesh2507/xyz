"""Small reusable utility functions."""

from pathlib import Path
from typing import Iterable


def ensure_directories(directories: Iterable[Path]) -> None:
    """Create directories if they do not already exist."""
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def format_number(value: float, decimals: int = 2) -> str:
    """Format a number consistently for reports and dashboard labels."""
    return f"{float(value):,.{decimals}f}"
