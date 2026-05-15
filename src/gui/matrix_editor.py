"""Matrix flow editor widget -- table + toolbar."""
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableView,
    QHeaderView, QFileDialog, QMessageBox, QLabel, QCheckBox,
    QMenu, QInputDialog
)
from PyQt5.QtCore import Qt, QModelIndex, pyqtSignal, QEvent
from PyQt5.QtGui import QCursor

from src.gui.matrix_model import (
    MatrixFlowModel, MatrixRow,
    COL_ROWNUM, COL_PAGE, COL_CONTROL, COL_ACTION, COL_CONDITION, COL_VALUE,
    COL_TIMEOUT, COL_RETRY, COL_ON_ERROR, COLUMN_COUNT,
)
from src.gui.matrix_delegates import (
    RowNumberDelegate, ActionDelegate,
    SpinBoxDelegate, PageDelegate, ControlDelegate, OnErrorDelegate,
)


class MatrixEditor(QWidget):
    status_message = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_file = None

        layout = QVBoxLayout(self)

        # Toolbar
        toolbar = QHBoxLayout()
        for text, slot in [
            ("新建", self._on_new), ("打开", self._on_open),
            ("保存", self._on_save), ("另存为", self._on_save_as),
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            toolbar.addWidget(btn)
        toolbar.addStretch()

        self.add_btn = QPushButton("+行")
        self.add_btn.clicked.connect(self._on_add_row)
        toolbar.addWidget(self.add_btn)
        self.del_btn = QPushButton("-行")
        self.del_btn.clicked.connect(self._on_del_row)
        toolbar.addWidget(self.del_btn)
        self.indent_btn = QPushButton("->缩进")
        self.indent_btn.clicked.connect(lambda: self._on_indent(1))
        toolbar.addWidget(self.indent_btn)
        self.outdent_btn = QPushButton("<-取消缩进")
        self.outdent_btn.clicked.connect(lambda: self._on_indent(-1))
        toolbar.addWidget(self.outdent_btn)
        self.adv_cb = QCheckBox("高级列")
        self.adv_cb.toggled.connect(self._on_toggle_advanced)
        toolbar.addWidget(self.adv_cb)

        toolbar.addStretch()
        for text, slot in [
            ("校验", self._on_validate), ("生成YAML", self._on_export_yaml),
        ]:
            btn = QPushButton(text)
            btn.clicked.connect(slot)
            toolbar.addWidget(btn)
        layout.addLayout(toolbar)

        # Table
        self.table = QTableView()
        self.model = MatrixFlowModel(self)
        self.table.setModel(self.model)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(True)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._on_context_menu)

        # Delegates
        self.table.setItemDelegateForColumn(COL_ROWNUM, RowNumberDelegate(self))
        self.table.setItemDelegateForColumn(COL_PAGE, PageDelegate(self))
        self.table.setItemDelegateForColumn(COL_CONTROL, ControlDelegate(self))
        self.table.setItemDelegateForColumn(COL_ACTION, ActionDelegate(self))
        self.table.setItemDelegateForColumn(COL_TIMEOUT, SpinBoxDelegate(0, 300, 30, self))
        self.table.setItemDelegateForColumn(COL_RETRY, SpinBoxDelegate(0, 10, 0, self))
        self.table.setItemDelegateForColumn(COL_ON_ERROR, OnErrorDelegate(self))

        for col in [COL_TIMEOUT, COL_RETRY, COL_ON_ERROR]:
            self.table.setColumnHidden(col, True)

        layout.addWidget(self.table)

        self.status_label = QLabel("Ctrl+Enter=add  Tab=indent  right-click=menu")
        self.status_label.setStyleSheet("color: #999; padding: 4px;")
        layout.addWidget(self.status_label)

        # Init with one empty row
        self.model.add_row()
        self._refresh_row_numbers()

    # --- helpers ---

    def _refresh_row_numbers(self):
        for i in range(self.model.rowCount()):
            row = self.model.get_row(i)
            if row:
                self.model.setData(
                    self.model.index(i, COL_ROWNUM),
                    f"{'  ' * row.indent}{i + 1}",
                    Qt.DisplayRole
                )

    def current_row_index(self):
        idx = self.table.currentIndex()
        return idx.row() if idx.isValid() else -1

    # --- toolbar slots ---

    def _on_new(self):
        self.model = MatrixFlowModel(self)
        self.table.setModel(self.model)
        self._current_file = None
        self.model.add_row()
        self._refresh_row_numbers()

    def _on_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open flow", "flows", "YAML (*.yaml *.yml);;All (*)"
        )
        if path:
            self._load_from_yaml(path)
            self._current_file = path

    def _on_save(self):
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as()

    def _on_save_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save flow", "flows", "YAML (*.yaml)"
        )
        if path:
            self._save_to_file(path)
            self._current_file = path

    def _save_to_file(self, path):
        try:
            from src.gui.matrix_export import matrix_to_yaml
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            yaml_text = matrix_to_yaml(self.model)
            with open(path, "w", encoding="utf-8") as f:
                f.write(yaml_text)
            self.model.mark_clean()
            self.status_label.setText(f"Saved: {os.path.basename(path)}")
        except ImportError:
            QMessageBox.warning(self, "N/A", "YAML export not available yet")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _load_from_yaml(self, path):
        try:
            from src.gui.matrix_export import yaml_to_matrix
            self.model = MatrixFlowModel(self)
            self.table.setModel(self.model)
            yaml_to_matrix(path, self.model)
            self._refresh_row_numbers()
            self.status_label.setText(f"Opened: {os.path.basename(path)}")
        except ImportError:
            QMessageBox.warning(self, "N/A", "YAML import not available yet")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _on_add_row(self):
        ri = self.current_row_index()
        indent = self.model.get_row(ri).indent if ri >= 0 else 0
        new_row = self.model.add_row(ri, indent)
        self._refresh_row_numbers()
        self.table.selectRow(new_row)

    def _on_del_row(self):
        ri = self.current_row_index()
        if ri >= 0:
            self.model.remove_row(ri)
            self._refresh_row_numbers()

    def _on_indent(self, delta):
        ri = self.current_row_index()
        if ri >= 0:
            self.model.set_indent(ri, delta)
            self._refresh_row_numbers()

    def _on_toggle_advanced(self, visible):
        for col in [COL_TIMEOUT, COL_RETRY, COL_ON_ERROR]:
            self.table.setColumnHidden(col, not visible)

    def _on_validate(self):
        errors = []
        rows = self.model.get_all_rows()
        for i, row in enumerate(rows):
            if row.action == "loop" and not row.value:
                errors.append(f"Row {i+1}: loop missing count")
            if row.action == "if" and not row.condition:
                errors.append(f"Row {i+1}: if missing condition")
        if errors:
            QMessageBox.warning(self, "Validation", "\n".join(errors))
        else:
            QMessageBox.information(self, "OK", f"{len(rows)} rows valid")

    def _on_export_yaml(self):
        try:
            from src.gui.matrix_export import matrix_to_yaml
            y = matrix_to_yaml(self.model)
            QMessageBox.information(self, "YAML Preview", y[:2000])
        except ImportError:
            QMessageBox.warning(self, "N/A", "YAML export not available yet")

    # --- context menu ---

    def _on_context_menu(self, pos):
        idx = self.table.indexAt(pos)
        menu = QMenu(self)
        ins_above = menu.addAction("Insert above")
        ins_below = menu.addAction("Insert below")
        menu.addSeparator()
        del_act = menu.addAction("Delete row")
        menu.addSeparator()
        goto_act = menu.addAction("Go to row...")
        action = menu.exec_(QCursor.pos())
        row = idx.row() if idx.isValid() else -1
        if action == ins_above:
            indent = self.model.get_row(row).indent if row >= 0 else 0
            self.model.add_row(row - 1, indent)
            self._refresh_row_numbers()
        elif action == ins_below:
            indent = self.model.get_row(row).indent if row >= 0 else 0
            self.model.add_row(row, indent)
            self._refresh_row_numbers()
        elif action == del_act and row >= 0:
            self.model.remove_row(row)
            self._refresh_row_numbers()
        elif action == goto_act:
            n, ok = QInputDialog.getInt(self, "Go to", "Row:", 1, 1, self.model.rowCount())
            if ok:
                self.table.selectRow(n - 1)

    # --- keyboard ---

    def eventFilter(self, obj, event):
        if obj is self.table and event.type() == QEvent.KeyPress:
            key = event.key()
            mods = event.modifiers()
            if key == Qt.Key_Return and mods == Qt.ControlModifier:
                self._on_add_row()
                return True
            if key == Qt.Key_Tab:
                self._on_indent(1)
                return True
            if key == Qt.Key_Backtab:
                self._on_indent(-1)
                return True
            if key == Qt.Key_Delete and mods == Qt.ControlModifier:
                self._on_del_row()
                return True
        return super().eventFilter(obj, event)

    def get_yaml_content(self):
        try:
            from src.gui.matrix_export import matrix_to_yaml
            return matrix_to_yaml(self.model)
        except ImportError:
            return ""

    def set_yaml_content(self, content: str):
        pass
