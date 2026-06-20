from pathlib import Path
from typing import Any, Iterator
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter, column_index_from_string


class ExcelImportError(Exception):
    pass


def ensure_xlsx(file_path: str | Path) -> None:
    if not str(file_path).lower().endswith('.xlsx'):
        raise ExcelImportError('Поддерживается только .xlsx')


def preview_excel(file_path: str | Path, max_rows: int = 20) -> dict[str, Any]:
    ensure_xlsx(file_path)
    workbook = load_workbook(file_path, read_only=True, data_only=True)
    sheet = workbook.active
    rows = []
    for row in sheet.iter_rows(max_row=max_rows, values_only=True):
        rows.append([cell for cell in row])
    max_cols = max((len(row) for row in rows), default=0)
    columns = [{'letter': get_column_letter(idx), 'index': idx} for idx in range(1, max_cols + 1)]
    return {
        'sheet_name': sheet.title,
        'max_row': sheet.max_row,
        'max_column': sheet.max_column,
        'columns': columns,
        'rows': rows,
    }


def _get_cell(row: tuple[Any, ...], col_letter: str) -> Any:
    if not col_letter:
        return None
    idx = column_index_from_string(str(col_letter).upper()) - 1
    if idx < 0 or idx >= len(row):
        return None
    return row[idx]


def parse_mapped_rows(file_path: str | Path, mapping: dict[str, Any]) -> Iterator[dict[str, Any]]:
    ensure_xlsx(file_path)
    columns = mapping.get('columns') or {}
    data_start_row = int(mapping.get('data_start_row') or 2)

    if not columns:
        raise ExcelImportError('mapping.columns is required')

    workbook = load_workbook(file_path, read_only=True, data_only=True)
    sheet = workbook.active

    for row_number, row in enumerate(sheet.iter_rows(min_row=data_start_row, values_only=True), start=data_start_row):
        if all(value is None or str(value).strip() == '' for value in row):
            continue
        parsed = {}
        for field_name, col_letter in columns.items():
            parsed[field_name] = _get_cell(row, col_letter)
        raw = {get_column_letter(i + 1): value for i, value in enumerate(row) if value is not None}
        yield {
            'row_number': row_number,
            'data': parsed,
            'raw_data': raw,
        }


def count_data_rows(file_path: str | Path, mapping: dict[str, Any]) -> int:
    ensure_xlsx(file_path)
    data_start_row = int(mapping.get('data_start_row') or 2)

    workbook = load_workbook(file_path, read_only=True, data_only=True)
    sheet = workbook.active

    try:
        count = 0

        for row in sheet.iter_rows(min_row=data_start_row, values_only=True):
            if all(value is None or str(value).strip() == '' for value in row):
                continue

            count += 1

        return count
    finally:
        workbook.close()
