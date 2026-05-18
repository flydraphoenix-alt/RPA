from typing import Any, Optional
import builtins
import os
import openpyxl
from openpyxl.utils import range_boundaries
import openpyxl.utils


class ExcelActions:

    def __init__(self):
        self._current_path = None
        self._current_sheet = None
        self._current_row = 1
        self._current_col = 1
        self._clipboard = None
        self._workbook = None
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

    # ---- stateful Excel operations for RPA flow ----

    def open(self, path: str, sheet: str = None, **kwargs) -> dict:
        if self._workbook:
            self.close(False)
        if os.path.exists(path):
            self._workbook = openpyxl.load_workbook(path)
        else:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            self._workbook = openpyxl.Workbook()
            if sheet:
                self._workbook.active.title = sheet
        self._current_path = path
        self._current_sheet = sheet or self._workbook.sheetnames[0]
        self._current_row = 1
        self._current_col = 1
        return {"path": path, "sheet": self._current_sheet, "sheets": self._workbook.sheetnames}

    def activate_sheet(self, name: str, **kwargs) -> dict:
        if not self._workbook:
            raise RuntimeError("No workbook opened. Call excel.open first.")
        if name not in self._workbook.sheetnames:
            raise ValueError("Sheet not found: " + name)
        self._current_sheet = name
        return {"sheet": name}

    def _ws(self):
        if self._current_sheet not in self._workbook.sheetnames:
            self._workbook.create_sheet(title=self._current_sheet)
        return self._workbook[self._current_sheet]

    def _cell_ref(self):
        return openpyxl.utils.get_column_letter(self._current_col) + str(self._current_row)

    def select_cell(self, cell: str = None, row: int = None, column: int = None, **kwargs) -> dict:
        if cell:
            m = __import__("re").match(r"([A-Z]+)(\d+)", cell.upper())
            if m:
                self._current_col = openpyxl.utils.column_index_from_string(m.group(1))
                self._current_row = int(m.group(2))
        else:
            if row is not None: self._current_row = int(row)
            if column is not None: self._current_col = int(column)
        return {"row": self._current_row, "col": self._current_col, "cell": self._cell_ref()}

    def read_cell(self, **kwargs) -> dict:
        val = self._ws().cell(row=self._current_row, column=self._current_col).value
        return {"value": val, "cell": self._cell_ref()}

    def write_cell(self, value=None, cell: str = None, **kwargs) -> dict:
        if cell:
            self.select_cell(cell=cell)
        self._ws().cell(row=self._current_row, column=self._current_col, value=value)
        self._auto_save()
        return {"cell": self._cell_ref(), "value": value}

    def read_row(self, **kwargs) -> dict:
        ws = self._ws()
        vals = [ws.cell(row=self._current_row, column=c).value for c in range(1, ws.max_column + 1)]
        return {"row": self._current_row, "values": vals}

    def read_column(self, column: str = None, **kwargs) -> dict:
        col = openpyxl.utils.column_index_from_string(column) if column else self._current_col
        ws = self._ws()
        vals = [ws.cell(row=r, column=col).value for r in range(1, ws.max_row + 1)]
        return {"column": openpyxl.utils.get_column_letter(col), "values": vals}

    def write_row(self, values=None, **kwargs) -> dict:
        ws = self._ws()
        if values:
            for i, val in enumerate(values):
                ws.cell(row=self._current_row, column=self._current_col + i, value=val)
        self._auto_save()
        return {"row": self._current_row, "written": len(values) if values else 0}

    def read_range(self, start: str, end: str = None, **kwargs) -> dict:
        ws = self._ws()
        if not end: end = start
        mc, mr, xc, xr = openpyxl.utils.range_boundaries(start + ":" + end)
        rows = [[ws.cell(row=r, column=c).value for c in range(mc, xc + 1)] for r in range(mr, xr + 1)]
        return {"range": start + ":" + end, "rows": rows}

    def write_range(self, start: str, data=None, **kwargs) -> dict:
        ws = self._ws()
        m = __import__("re").match(r"([A-Z]+)(\d+)", start.upper())
        cs = openpyxl.utils.column_index_from_string(m.group(1))
        rs = int(m.group(2))
        if data:
            for ri, row_data in enumerate(data):
                items = row_data if isinstance(row_data, list) else [row_data]
                for ci, val in enumerate(items):
                    ws.cell(row=rs + ri, column=cs + ci, value=val)
        self._auto_save()
        return {"start": start, "written": len(data) if data else 0}

    def move_next_row(self, **kwargs) -> dict:
        self._current_row += 1
        return {"row": self._current_row, "col": self._current_col, "cell": self._cell_ref()}

    def move_prev_row(self, **kwargs) -> dict:
        self._current_row = max(1, self._current_row - 1)
        return {"row": self._current_row, "col": self._current_col, "cell": self._cell_ref()}

    def move_next_col(self, **kwargs) -> dict:
        self._current_col += 1
        return {"row": self._current_row, "col": self._current_col, "cell": self._cell_ref()}

    def move_prev_col(self, **kwargs) -> dict:
        self._current_col = max(1, self._current_col - 1)
        return {"row": self._current_row, "col": self._current_col, "cell": self._cell_ref()}

    def copy(self, **kwargs) -> dict:
        self._clipboard = self._ws().cell(row=self._current_row, column=self._current_col).value
        return {"copied": self._clipboard, "from": self._cell_ref()}

    def paste(self, **kwargs) -> dict:
        if self._clipboard is not None:
            self._ws().cell(row=self._current_row, column=self._current_col, value=self._clipboard)
            self._auto_save()
        return {"pasted": self._clipboard, "to": self._cell_ref()}

    def delete_row(self, **kwargs) -> dict:
        self._ws().delete_rows(self._current_row)
        self._current_row = max(1, self._current_row - 1)
        self._auto_save()
        return {"row": self._current_row, "cell": self._cell_ref()}

    def delete_column(self, column: str = None, **kwargs) -> dict:
        col = openpyxl.utils.column_index_from_string(column) if column else self._current_col
        self._ws().delete_cols(col)
        self._current_col = max(1, self._current_col - 1)
        self._auto_save()
        return {"col": self._current_col, "cell": self._cell_ref()}

    def get_row_count(self, **kwargs) -> dict:
        return {"rows": self._ws().max_row}

    def get_col_count(self, **kwargs) -> dict:
        return {"columns": self._ws().max_column}

    def create_sheet_stateful(self, name: str, **kwargs) -> dict:
        self._workbook.create_sheet(title=name)
        self._current_sheet = name
        self._auto_save()
        return {"sheet": name}

    def save(self, path: str = None, **kwargs) -> dict:
        p = path or self._current_path
        self._workbook.save(p)
        return {"saved": p}

    def close(self, save: bool = True, **kwargs) -> dict:
        if save and self._workbook and self._current_path:
            self._workbook.save(self._current_path)
        if self._workbook:
            self._workbook.close()
        self._workbook = None
        self._current_path = None
        self._current_sheet = None
        self._clipboard = None
        return {"closed": True}

    def _auto_save(self):
        if self._workbook and self._current_path:
            self._workbook.save(self._current_path)
