#!/usr/bin/env python3
"""Download files listed in an Excel spreadsheet.

The spreadsheet is expected to have the download link in the second column.
The first column can contain any data (e.g. an index) and is ignored.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Iterable, List, Sequence
from urllib.parse import unquote, urlparse
from urllib.request import urlopen


def _read_urls_with_pandas(excel_path: Path) -> List[str]:
    try:
        import pandas as pd  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("pandas is required to read Excel files") from exc

    try:
        dataframe = pd.read_excel(excel_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to read Excel file '{excel_path}': {exc}") from exc

    if dataframe.shape[1] < 2:
        raise ValueError(
            "The Excel file must contain at least two columns so that the second column"
            " can hold download links."
        )

    urls = []
    for value in dataframe.iloc[:, 1]:
        if isinstance(value, str) and value.strip():
            urls.append(value.strip())
        elif value is not None and not pd.isna(value):
            urls.append(str(value))
    return urls


def _read_urls_with_openpyxl(excel_path: Path) -> List[str]:
    try:
        from openpyxl import load_workbook  # type: ignore
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("openpyxl is required to read Excel files") from exc

    try:
        workbook = load_workbook(filename=excel_path, read_only=True, data_only=True)
    except Exception as exc:
        raise RuntimeError(f"Failed to read Excel file '{excel_path}': {exc}") from exc

    worksheet = workbook.active
    urls: List[str] = []
    for row in worksheet.iter_rows(min_row=2, values_only=True):
        if row is None or len(row) < 2:
            continue
        value = row[1]
        if isinstance(value, str) and value.strip():
            urls.append(value.strip())
        elif value is not None:
            urls.append(str(value))
    return urls


def read_urls(excel_path: Path) -> Sequence[str]:
    """Return the list of URLs extracted from the second column of the Excel file."""
    try:
        return _read_urls_with_pandas(excel_path)
    except RuntimeError:
        # pandas may not be installed – try openpyxl instead.
        return _read_urls_with_openpyxl(excel_path)


def _filename_from_url(url: str, fallback_name: str) -> str:
    parsed = urlparse(url)
    name = unquote(Path(parsed.path).name)
    if not name:
        name = fallback_name
    return name


def download_file(url: str, destination: Path) -> None:
    try:
        with urlopen(url) as response:
            destination.write_bytes(response.read())
    except Exception as exc:
        raise RuntimeError(f"Failed to download '{url}': {exc}") from exc


def download_all(urls: Iterable[str], output_dir: Path, overwrite: bool) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for index, url in enumerate(urls, start=1):
        filename = _filename_from_url(url, f"file_{index}")
        destination = output_dir / filename
        if destination.exists() and not overwrite:
            print(f"Skipping existing file: {destination}")
            continue
        print(f"Downloading {url} -> {destination}")
        download_file(url, destination)


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download files listed in an Excel file.")
    parser.add_argument("excel", type=Path, help="Path to the Excel file.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("downloads"),
        help="Directory where downloaded files will be stored (default: downloads).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing files with the same name.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    excel_path: Path = args.excel

    if not excel_path.is_file():
        print(f"Excel file not found: {excel_path}", file=sys.stderr)
        return 1

    try:
        urls = read_urls(excel_path)
    except Exception as exc:
        print(exc, file=sys.stderr)
        return 1

    if not urls:
        print("No download links were found in the second column of the Excel file.")
        return 0

    try:
        download_all(urls, args.output, args.overwrite)
    except Exception as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
