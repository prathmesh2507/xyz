"""Load and locate the supplied Excel dataset."""

from pathlib import Path
from typing import Optional

import pandas as pd

from config import DATA_NOTES_SHEET, MONTHLY_SHEET, RAW_DATASET_PATH


def load_excel_dataset(
    path: Optional[Path] = None,
    sheet_name: str = MONTHLY_SHEET,
) -> pd.DataFrame:
    """Load one sheet from the Excel workbook and return a DataFrame."""
    dataset_path = Path(path or RAW_DATASET_PATH)
    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}. "
            "Place the supplied workbook in data/raw/."
        )
    if dataset_path.suffix.lower() not in {".xlsx", ".xls"}:
        raise ValueError("Dataset must be an Excel workbook (.xlsx or .xls).")

    return pd.read_excel(dataset_path, sheet_name=sheet_name)


def load_monthly_data(path: Optional[Path] = None) -> pd.DataFrame:
    """Load the monthly-data sheet."""
    return load_excel_dataset(path=path, sheet_name=MONTHLY_SHEET)


def load_data_notes(path: Optional[Path] = None) -> pd.DataFrame:
    """Load the data-notes sheet."""
    return load_excel_dataset(path=path, sheet_name=DATA_NOTES_SHEET)


def get_excel_sheet_names(path: Optional[Path] = None) -> list[str]:
    """Return all sheet names in the workbook."""
    dataset_path = Path(path or RAW_DATASET_PATH)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    return pd.ExcelFile(dataset_path).sheet_names
