import os
import glob
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QLabel, QComboBox, QFileDialog, QGroupBox
)
from PyQt5.QtCore import Qt


class LogViewer(QWidget):
    def __init__(self):
        super().__init__()
        self._log_dir = "./output/logs/"
        self._current_log = None

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        toolbar.addWidget(QLabel("日志目录:"))
        self.dir_label = QLabel(self._log_dir)
        self.dir_label.setStyleSheet("color: #569CD6;")
        toolbar.addWidget(self.dir_label)
        self.browse_btn = QPushButton("浏览")
        self.browse_btn.clicked.connect(self._on_browse_dir)
        toolbar.addWidget(self.browse_btn)
        toolbar.addStretch()
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self._on_refresh)
        toolbar.addWidget(self.refresh_btn)
        layout.addLayout(toolbar)

        file_layout = QHBoxLayout()
        file_layout.addWidget(QLabel("日志文件:"))
        self.file_combo = QComboBox()
        self.file_combo.setMinimumWidth(300)
        self.file_combo.currentTextChanged.connect(self._on_file_selected)
        file_layout.addWidget(self.file_combo)
        layout.addLayout(file_layout)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setFont(QLabel().font())
        layout.addWidget(self.log_view)

        info_group = QGroupBox("日志信息")
        info_layout = QHBoxLayout(info_group)
        self.line_count_label = QLabel("行数: 0")
        info_layout.addWidget(self.line_count_label)
        self.size_label = QLabel("大小: 0 B")
        info_layout.addWidget(self.size_label)
        info_layout.addStretch()
        layout.addWidget(info_group)

        self._refresh_file_list()

    def _on_browse_dir(self):
        path = QFileDialog.getExistingDirectory(
            self, "选择日志目录", self._log_dir
        )
        if path:
            self._log_dir = path
            self.dir_label.setText(path)
            self._refresh_file_list()

    def _on_refresh(self):
        self._refresh_file_list()

    def _refresh_file_list(self):
        self.file_combo.clear()
        if os.path.isdir(self._log_dir):
            log_files = sorted(
                glob.glob(os.path.join(self._log_dir, "*")),
                key=os.path.getmtime, reverse=True
            )
            for f in log_files:
                if os.path.isfile(f):
                    self.file_combo.addItem(os.path.basename(f), f)
        if self.file_combo.count() == 0:
            self.file_combo.addItem("(无日志文件)")

    def _on_file_selected(self, text):
        file_path = self.file_combo.currentData()
        if file_path and os.path.isfile(file_path):
            try:
                with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                self.log_view.setPlainText(content)
                self.line_count_label.setText(
                    f"行数: {len(content.splitlines())}"
                )
                size = os.path.getsize(file_path)
                if size < 1024:
                    self.size_label.setText(f"大小: {size} B")
                elif size < 1024 * 1024:
                    self.size_label.setText(f"大小: {size / 1024:.1f} KB")
                else:
                    self.size_label.setText(f"大小: {size / 1024 / 1024:.1f} MB")
                self.log_view.moveCursor(self.log_view.textCursor().End)
            except Exception:
                self.log_view.setPlainText("(无法读取文件)")

    def show_log(self, content: str):
        self.log_view.setPlainText(content)
        self.line_count_label.setText(f"行数: {len(content.splitlines())}")
        self.log_view.moveCursor(self.log_view.textCursor().End)
