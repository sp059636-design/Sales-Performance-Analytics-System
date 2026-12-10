"""Utilities for safely loading and separating sections of the raw CSV.

The raw `superstore.csv` file contains the 21-column Orders table followed by
two trailing 2-column sections (`People` and `Returns`). This module separates
those sections without modifying the original raw file.
"""

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

import pandas as pd


@dataclass
class RawDatasetBundle:
    """Container for separated raw sections and original file metadata."""

    orders_df: pd.DataFrame
    people_df: pd.DataFrame
    returns_df: pd.DataFrame
    raw_total_rows: int
    raw_column_count: int
    trailing_row_count: int
    raw_sha256: str
    encoding: str


def compute_file_sha256(file_path: Path) -> str:
    """Compute the SHA-256 checksum of a file to verify immutability."""
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def detect_encoding(file_path: Path) -> str:
    """Detect a compatible text encoding for reading the CSV file."""
    sample = file_path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            sample.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue
    return "latin-1"


def _parse_trailing_sections(
    trailing_rows: List[List[str]],
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Separate trailing 2-column rows into `People` and `Returns` DataFrames."""
    people_rows: List[List[str]] = []
    returns_rows: List[List[str]] = []
    active_section = None

    for row in trailing_rows:
        if len(row) != 2:
            continue
        first_cell = row[0].strip()
        second_cell = row[1].strip()

        if first_cell == "Person" and second_cell == "Region":
            active_section = "people"
            continue
        if first_cell == "Returned" and second_cell == "Order ID":
            active_section = "returns"
            continue

        if active_section == "people":
            people_rows.append([first_cell, second_cell])
        elif active_section == "returns":
            returns_rows.append([first_cell, second_cell])

    people_df = pd.DataFrame(people_rows, columns=["Person", "Region"])
    returns_df = pd.DataFrame(returns_rows, columns=["Returned", "Order ID"])
    return people_df, returns_df


def load_raw_superstore(file_path: Path) -> RawDatasetBundle:
    """Read `superstore.csv` in read-only mode and split Orders from extra sections.

    Args:
        file_path: Path to the unmodified raw CSV file.

    Returns:
        RawDatasetBundle containing separated DataFrames and raw file metadata.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Raw dataset not found at: {file_path}")

    raw_sha256 = compute_file_sha256(file_path)
    encoding = detect_encoding(file_path)

    with file_path.open("r", encoding=encoding, newline="") as handle:
        reader = csv.reader(handle)
        headers = next(reader)
        all_rows = list(reader)

    expected_width = len(headers)
    order_rows: List[List[str]] = []
    trailing_rows: List[List[str]] = []

    for row in all_rows:
        if len(row) == expected_width:
            order_rows.append(row)
        else:
            trailing_rows.append(row)

    # Keep all columns as raw strings initially so no leading zeros or formats are lost
    orders_df = pd.DataFrame(order_rows, columns=headers, dtype="object")
    people_df, returns_df = _parse_trailing_sections(trailing_rows)

    return RawDatasetBundle(
        orders_df=orders_df,
        people_df=people_df,
        returns_df=returns_df,
        raw_total_rows=len(all_rows),
        raw_column_count=expected_width,
        trailing_row_count=len(trailing_rows),
        raw_sha256=raw_sha256,
        encoding=encoding,
    )
