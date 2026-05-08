from typing import Any, Optional
import builtins
import os
import openpyxl
from openpyxl.utils import range_boundaries


class ExcelActions:
    def read(self, path: str, sheet: str, range: str = None,
             headers: bool = True, columns: list = None,
             **kwargs) -> list[dict]:
        wb = openpyxl.load_workbook(path, data_only=True)
        try:
            ws = wb[sheet]
            if range:
                min_col, min_row, max_col, max_row = range_boundaries(range)
            else:
                min_row = 1
                max_row = ws.max_row
                min_col = 1
                max_col = ws.max_column

            if headers:
                header_row = [ws.cell(row=1, column=c).value for c in builtins.range(min_col, max_col + 1)]
                data_start = min_row if range else min_row + 1
                result = []
                for row in builtins.range(data_start, max_row + 1):
                    row_data = {}
                    for i, col in enumerate(builtins.range(min_col, max_col + 1)):
                        header = header_row[i]
                        if header is None:
                            header = f"col_{col}"
                        row_data[header] = ws.cell(row=row, column=col).value
                    if any(v is not None for v in row_data.values()):
                        result.append(row_data)
                if columns:
                    result = [{k: v for k, v in row.items() if k in columns} for row in result]
                return result
            else:
                result = []
                for row in builtins.range(min_row, max_row + 1):
                    row_data = [ws.cell(row=row, column=c).value for c in builtins.range(min_col, max_col + 1)]
                    result.append(row_data)
                return result
        finally:
            wb.close()

    def cell_read(self, path: str, sheet: str, cell: str = None,
                  row: int = None, column: int = None, **kwargs) -> Any:
        wb = openpyxl.load_workbook(path, data_only=True)
        try:
            ws = wb[sheet]
            if cell:
                return ws[cell].value
            elif row and column:
                return ws.cell(row=row, column=column).value
            return None
        finally:
            wb.close()

    def write(self, path: str, sheet: str, data: list[dict],
              headers: list = None, mode: str = "overwrite", **kwargs) -> None:
        if mode == "create" or not os.path.exists(path):
            wb = openpyxl.Workbook()
            if sheet != "Sheet":
                ws = wb.active
                ws.title = sheet
            else:
                ws = wb.active
        else:
            wb = openpyxl.load_workbook(path)
            if sheet in wb.sheetnames:
                ws = wb[sheet]
            else:
                ws = wb.create_sheet(title=sheet)

        if mode == "overwrite" and sheet in wb.sheetnames and os.path.exists(path):
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
                for cell in row:
                    cell.value = None

        if headers:
            header_row = headers
        elif data and isinstance(data[0], dict):
            header_row = list(data[0].keys())
        else:
            header_row = []

        if mode == "create" or mode == "overwrite":
            for col_idx, header in enumerate(header_row, 1):
                ws.cell(row=1, column=col_idx, value=header)
            start_row = 2
        else:
            start_row = ws.max_row + 1

        for row_idx, row_data in enumerate(data, start_row):
            if isinstance(row_data, dict):
                for col_idx, header in enumerate(header_row, 1):
                    ws.cell(row=row_idx, column=col_idx, value=row_data.get(header))
            elif isinstance(row_data, list):
                for col_idx, value in enumerate(row_data, 1):
                    ws.cell(row=row_idx, column=col_idx, value=value)

        wb.save(path)
        wb.close()

    def cell_write(self, path: str, sheet: str, cell: str = None,
                   row: int = None, column: int = None,
                   value: Any = None, **kwargs) -> None:
        wb = openpyxl.load_workbook(path)
        try:
            ws = wb[sheet]
            if cell:
                ws[cell] = value
            elif row and column:
                ws.cell(row=row, column=column, value=value)
            wb.save(path)
        finally:
            wb.close()

    def get_sheet_names(self, path: str) -> list:
        wb = openpyxl.load_workbook(path, read_only=True)
        try:
            return wb.sheetnames
        finally:
            wb.close()

    def create_sheet(self, path: str, sheet_name: str) -> None:
        wb = openpyxl.load_workbook(path)
        try:
            wb.create_sheet(title=sheet_name)
            wb.save(path)
        finally:
            wb.close()
