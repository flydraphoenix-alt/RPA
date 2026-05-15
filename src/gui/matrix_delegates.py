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
        current = index.data(Qt.EditRole) or ""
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
        super().__init__(self._load_items(), editable=True, parent=parent)

    @staticmethod
    def _load_items():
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

    def createEditor(self, parent, option, index):
        current = index.data(Qt.EditRole) or ""
        items = self._load_items()
        if current and current not in items:
            items.insert(0, current)
        cb = QComboBox(parent)
        cb.addItems(items)
        cb.setEditable(True)
        cb.setCurrentText(current)
        return cb
