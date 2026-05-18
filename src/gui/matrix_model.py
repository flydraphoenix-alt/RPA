"""Matrix flow model: MatrixRow dataclass and constants."""
from dataclasses import dataclass

COL_ROWNUM = 0
COL_PAGE = 1
COL_CONTROL = 2
COL_ACTION = 3
COL_CONDITION = 4
COL_VALUE = 5
COL_TIMEOUT = 6
COL_RETRY = 7
COL_ON_ERROR = 8
COLUMN_COUNT = 9

COLUMN_HEADERS = ["#", "页面", "控件", "动作", "条件", "值", "超时(s)", "重试", "出错动作"]

LOGIC_OPERATORS = [
    "==", "!=", ">", "<", ">=", "<=",
    "contains", "not_contains", "starts_with", "ends_with",
    "is_empty", "not_empty", "is_true", "is_false",
    "in_list", "matches",
]

CONTROL_ACTIONS = [
    "click", "dblclick", "right_click", "hover",
    "fill", "clear", "select",
    "copy", "paste",
    "extract_text", "extract_attr", "extract_table",
    "scroll_to", "drag_to", "upload", "press_key",
    "check_visible", "check_hidden", "check_enabled", "check_disabled", "check_exists",
    "wait_visible", "wait_disappear",
    "navigate", "switch_frame", "accept_alert", "dismiss_alert",
    # ---- excel operations ----
    "excel.open", "excel.activate_sheet", "excel.select_cell",
    "excel.read_cell", "excel.write_cell", "excel.read_row", "excel.read_column",
    "excel.write_row", "excel.read_range", "excel.write_range",
    "excel.move_next_row", "excel.move_prev_row",
    "excel.move_next_col", "excel.move_prev_col",
    "excel.copy", "excel.paste", "excel.delete_row", "excel.delete_column",
    "excel.get_row_count", "excel.get_col_count",
    "excel.get_sheet_names", "excel.create_sheet", "excel.save", "excel.close",
]

CONTROL_FLOW = ["if", "else", "end", "loop", "endloop", "break", "continue"]

ALL_ACTIONS = CONTROL_FLOW + CONTROL_ACTIONS

ON_ERROR_OPTIONS = ["stop", "skip", "goto"]


@dataclass
class MatrixRow:
    indent: int = 0
    page: str = ""
    control: str = ""
    action: str = ""
    condition: str = ""
    value: str = ""
    timeout: int = 30
    retry: int = 0
    retry_interval: int = 1000
    on_error: str = "stop"
    screenshot: bool = False


from PyQt5.QtCore import QAbstractTableModel, QModelIndex, Qt
from PyQt5.QtGui import QColor


class MatrixFlowModel(QAbstractTableModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._rows = []
        self._flow_name = ""
        self._flow_desc = ""
        self._dirty = False

    def rowCount(self, parent=QModelIndex()):
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()):
        return COLUMN_COUNT

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        row = self._rows[index.row()]
        col = index.column()
        if role in (Qt.DisplayRole, Qt.EditRole):
            if col == COL_ROWNUM:
                return f"{'  ' * row.indent}{index.row() + 1}"
            return self._get_value(row, col)
        if role == Qt.TextAlignmentRole and col == COL_ROWNUM:
            return Qt.AlignCenter
        if role == Qt.ForegroundRole and col == COL_ROWNUM:
            return QColor("#6A9955")
        if role == Qt.UserRole:
            return row.indent
        return None

    def _get_value(self, row, col):
        return {
            COL_ROWNUM: "",
            COL_PAGE: row.page,
            COL_CONTROL: row.control,
            COL_ACTION: row.action,
            COL_CONDITION: row.condition,
            COL_VALUE: row.value,
            COL_TIMEOUT: row.timeout,
            COL_RETRY: row.retry,
            COL_ON_ERROR: row.on_error,
        }.get(col, "")

    def setData(self, index, value, role=Qt.EditRole):
        if not index.isValid() or role != Qt.EditRole:
            return False
        row = self._rows[index.row()]
        col = index.column()
        if col == COL_PAGE:
            row.page = str(value)
        elif col == COL_CONTROL:
            row.control = str(value)
        elif col == COL_ACTION:
            row.action = str(value)
        elif col == COL_CONDITION:
            row.condition = str(value)
        elif col == COL_VALUE:
            row.value = str(value)
        elif col == COL_TIMEOUT:
            try:
                row.timeout = int(value)
            except (ValueError, TypeError):
                pass
        elif col == COL_RETRY:
            try:
                row.retry = int(value)
            except (ValueError, TypeError):
                pass
        elif col == COL_ON_ERROR:
            row.on_error = str(value)
        self._dirty = True
        self.dataChanged.emit(index, index)
        return True

    def flags(self, index):
        f = super().flags(index)
        if index.column() == COL_ROWNUM:
            return f & ~Qt.ItemIsEditable
        return f | Qt.ItemIsEditable

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return COLUMN_HEADERS[section] if section < len(COLUMN_HEADERS) else ""
        return super().headerData(section, orientation, role)

    # -- row operations --

    def add_row(self, after_index=-1, indent=0):
        new_row = MatrixRow(indent=indent)
        pos = after_index + 1
        if pos < 0 or pos > len(self._rows):
            pos = len(self._rows)
        self.beginInsertRows(QModelIndex(), pos, pos)
        self._rows.insert(pos, new_row)
        self.endInsertRows()
        self._dirty = True
        return pos

    def remove_row(self, row_index):
        if 0 <= row_index < len(self._rows):
            self.beginRemoveRows(QModelIndex(), row_index, row_index)
            del self._rows[row_index]
            self.endRemoveRows()
            self._dirty = True

    def set_indent(self, row_index, delta):
        if 0 <= row_index < len(self._rows):
            row = self._rows[row_index]
            new_indent = max(0, row.indent + delta)
            if new_indent != row.indent:
                row.indent = new_indent
                self._dirty = True
                self.dataChanged.emit(
                    self.index(row_index, 0),
                    self.index(row_index, COLUMN_COUNT - 1)
                )

    def get_row(self, index):
        return self._rows[index] if 0 <= index < len(self._rows) else None

    def get_all_rows(self):
        return list(self._rows)

    @property
    def flow_name(self):
        return self._flow_name

    @flow_name.setter
    def flow_name(self, val):
        self._flow_name = val

    @property
    def flow_desc(self):
        return self._flow_desc

    @flow_desc.setter
    def flow_desc(self, val):
        self._flow_desc = val

    @property
    def dirty(self):
        return self._dirty

    def mark_clean(self):
        self._dirty = False
