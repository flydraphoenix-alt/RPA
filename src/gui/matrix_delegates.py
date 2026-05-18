"""Custom delegates for matrix table columns."""
import json
import os
from PyQt5.QtWidgets import (
    QStyledItemDelegate, QComboBox, QSpinBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPalette


class RowNumberDelegate(QStyledItemDelegate):
    def createEditor(self, parent, option, index):
        return None

    def paint(self, painter, option, index):
        option.displayAlignment = Qt.AlignCenter
        option.palette.setColor(QPalette.Text, QColor("#6A9955"))
        super().paint(painter, option, index)


class ComboDelegate(QStyledItemDelegate):
    def __init__(self, items, editable=True, parent=None):
        super().__init__(parent)
        self._items = list(items)
        self._editable = editable

    def createEditor(self, parent, option, index):
        cb = QComboBox(parent)
        cb.addItems(self._items)
        cb.setEditable(self._editable)
        cb.setCurrentText(index.data(Qt.EditRole) or "")
        return cb

    def setEditorData(self, editor, index):
        txt = index.data(Qt.EditRole) or ""
        editor.setCurrentText(txt)

    def setModelData(self, editor, model, index):
        model.setData(index, editor.currentText())


class SpinBoxDelegate(QStyledItemDelegate):
    def __init__(self, min_val, max_val, default, parent=None):
        super().__init__(parent)
        self._min = min_val
        self._max = max_val
        self._default = default

    def createEditor(self, parent, option, index):
        sb = QSpinBox(parent)
        sb.setRange(self._min, self._max)
        sb.setValue(int(index.data(Qt.EditRole) or self._default))
        return sb

    def setEditorData(self, editor, index):
        editor.setValue(int(index.data(Qt.EditRole) or self._default))

    def setModelData(self, editor, model, index):
        model.setData(index, editor.value())


class ActionDelegate(ComboDelegate):
    def __init__(self, parent=None):
        from src.gui.matrix_model import CONTROL_FLOW, CONTROL_ACTIONS
        super().__init__(CONTROL_FLOW + CONTROL_ACTIONS, editable=True, parent=parent)

    def createEditor(self, parent, option, index):
        from src.gui.matrix_model import CONTROL_FLOW, CONTROL_ACTIONS
        cb = QComboBox(parent)
        cb.addItem("-- control flow --")
        cb.model().item(0).setEnabled(False)
        for a in CONTROL_FLOW:
            cb.addItem(a)
        cb.addItem("-- actions --")
        cb.model().item(len(CONTROL_FLOW) + 1).setEnabled(False)
        for a in CONTROL_ACTIONS:
            cb.addItem(a)
        cb.setEditable(True)
        cb.setCurrentText(index.data(Qt.EditRole) or "")
        return cb


class OnErrorDelegate(ComboDelegate):
    def __init__(self, parent=None):
        super().__init__(["stop", "skip", "goto"], editable=True, parent=parent)


class PageDelegate(ComboDelegate):
    def __init__(self, parent=None):
        items = self._load_items()
        super().__init__(items, editable=True, parent=parent)

    @staticmethod
    def _load_items():
        items = []
        for path in ["elements/url_bookmarks.json"]:
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        for bm in json.load(f):
                            items.append(bm["url"])
                except (json.JSONDecodeError, IOError):
                    pass
        cpath = "elements/controls.json"
        if os.path.exists(cpath):
            try:
                with open(cpath, "r", encoding="utf-8") as f:
                    seen = set()
                    for c in json.load(f):
                        t = c.get("page_title", "")
                        if t and t not in seen:
                            items.append("@" + t)
                            seen.add(t)
            except (json.JSONDecodeError, IOError):
                pass
        return items

    def createEditor(self, parent, option, index):
        from src.gui.matrix_model import COL_ACTION
        current = index.data(Qt.EditRole) or ""
        action_idx = index.model().index(index.row(), COL_ACTION)
        action = (index.model().data(action_idx, Qt.EditRole) or "").strip()

        if action.startswith("excel."):
            items = ["data/input.xlsx", "data/output.xlsx"]
            # also include any .xlsx files from bookmarks
            for url in self._load_items():
                if ".xls" in url.lower():
                    items.append(url)
        else:
            items = self._load_items()

        if current and current not in items:
            items.insert(0, current)
        cb = QComboBox(parent)
        cb.addItems(items)
        cb.setEditable(True)
        cb.setCurrentText(current)
        return cb


class ControlDelegate(ComboDelegate):
    def __init__(self, parent=None):
        from src.gui.matrix_model import COL_ACTION
        self._col_action = COL_ACTION
        super().__init__([], editable=True, parent=parent)

    @staticmethod
    def _load_browser_items():
        items = []
        path = "elements/controls.json"
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    for c in json.load(f):
                        items.append(c["name"])
            except (json.JSONDecodeError, IOError):
                pass
        return items

    @staticmethod
    def _load_excel_items(action):
        # suggest based on action type
        if "range" in action or "write_row" in action:
            return ["A1:B10", "A1:A100", "A1:C1", "A1:E10", "A1:A"]
        elif "column" in action:
            return ["A", "B", "C", "D", "E", "F", "G", "H"]
        elif "activate_sheet" in action or "create_sheet" in action:
            return ["Sheet1", "Sheet2", "Sheet3"]
        elif "open" in action:
            return ["data/input.xlsx", "data/output.xlsx"]
        elif "row" in action:
            return ["1", "2", "3", "5", "10"]
        elif "cell" in action or "copy" in action or "paste" in action:
            return ["A1", "B1", "C1", "A2", "B2", "A3"]
        else:
            return ["A1", "B1", "C1", "A1:B10", "A1:A100"]

    def createEditor(self, parent, option, index):
        current = index.data(Qt.EditRole) or ""
        # read action column from same row
        action_idx = index.model().index(index.row(), self._col_action)
        action = (index.model().data(action_idx, Qt.EditRole) or "").strip()

        if action.startswith("excel."):
            parts = action.split(".", 1)
            method = parts[1] if len(parts) > 1 else ""
            items = self._load_excel_items(method)
        else:
            items = self._load_browser_items()

        if current and current not in items:
            items.insert(0, current)
        cb = QComboBox(parent)
        cb.addItems(items)
        cb.setEditable(True)
        cb.setCurrentText(current)
        return cb


class ConditionDelegate(ComboDelegate):
    def __init__(self, parent=None):
        items = self._load_items()
        super().__init__(items, editable=True, parent=parent)

    @staticmethod
    def _load_items():
        return [
            '"${var} == \"ok\""', '"${var} != \"\""',
            '"${n} > 0"', '"${n} >= 1"', '"${n} < 100"', '"${n} <= 0"',
            '"${text} contains \"keyword\""',
            '"${text} not_contains \"error\""',
            '"${text} starts_with \"http\""',
            '"${text} ends_with \".xlsx\""',
            '"${result} is_empty"', '"${list} not_empty"',
            '"${flag} is_true"', '"${flag} is_false"',
            '"${item} in_list [\"A\", \"B\"]"',
            '"${phone} matches \"^1[3-9]\""',
            '(${a} > 0) and (${b} < 100)',
            '(${x} == "a") or (${y} == "b")',
            "==  !=  >  <  >=  <=",
            "contains  not_contains  starts_with  ends_with",
            "is_empty  not_empty  is_true  is_false",
            "in_list  matches",
        ]
