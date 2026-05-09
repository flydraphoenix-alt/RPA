import os
import re
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QFileDialog, QLabel, QMessageBox, QToolBar
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor
from src.core.flow_parser import FlowParser, FlowParseError


class YAMLSyntaxHighlighter(QSyntaxHighlighter):
    def __init__(self, parent):
        super().__init__(parent)
        self._rules = []

        key_format = QTextCharFormat()
        key_format.setForeground(QColor("#569CD6"))
        key_format.setFontWeight(QFont.Bold)
        self._rules.append((r"^\s*[\w\-]+(?=\s*:)", key_format))

        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#CE9178"))
        self._rules.append((r'"[^"]*"', string_format))
        self._rules.append((r"'[^']*'", string_format))

        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#B5CEA8"))
        self._rules.append((r"\b\d+\.?\d*\b", number_format))

        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#6A9955"))
        self._rules.append((r"#.*$", comment_format))

        var_format = QTextCharFormat()
        var_format.setForeground(QColor("#DCDCAA"))
        self._rules.append((r"\$\{[^}]+\}", var_format))

        boolean_format = QTextCharFormat()
        boolean_format.setForeground(QColor("#569CD6"))
        self._rules.append((r"\b(true|false)\b", boolean_format))

    def highlightBlock(self, text):
        for pattern, fmt in self._rules:
            for match in re.finditer(pattern, text, re.MULTILINE):
                start = match.start()
                length = match.end() - start
                self.setFormat(start, length, fmt)


class FlowEditor(QWidget):
    def __init__(self):
        super().__init__()
        self._parser = FlowParser()
        self._current_file = None

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()
        self.new_btn = QPushButton("新建")
        self.new_btn.clicked.connect(self._on_new)
        toolbar.addWidget(self.new_btn)
        self.open_btn = QPushButton("打开")
        self.open_btn.clicked.connect(self._on_open)
        toolbar.addWidget(self.open_btn)
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self._on_save)
        toolbar.addWidget(self.save_btn)
        self.save_as_btn = QPushButton("另存为")
        self.save_as_btn.clicked.connect(self._on_save_as)
        toolbar.addWidget(self.save_as_btn)
        toolbar.addStretch()
        self.validate_btn = QPushButton("校验")
        self.validate_btn.clicked.connect(self._on_validate)
        toolbar.addWidget(self.validate_btn)
        layout.addLayout(toolbar)

        self.editor = QTextEdit()
        self.editor.setFont(QFont("Consolas", 11))
        self.editor.setStyleSheet(
            "background-color: #1E1E1E; color: #D4D4D4;"
            "selection-background-color: #264F78;"
        )
        self.highlighter = YAMLSyntaxHighlighter(self.editor.document())
        self._set_default_content()
        layout.addWidget(self.editor)

        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("color: #999; padding: 4px;")
        layout.addWidget(self.status_label)

    def _set_default_content(self):
        template = (
            'name: "\u65b0\u6d41\u7a0b"\n'
            'description: ""\n'
            "variables:\n"
            "  example_var:\n"
            "    type: string\n"
            '    default: ""\n'
            "\n"
            "steps:\n"
            "  - id: step_1\n"
            "    action: browser.navigate\n"
            "    params:\n"
            '      url: "http://example.com"\n'
        )
        self.editor.setPlainText(template)

    def _on_new(self):
        reply = QMessageBox.question(
            self, "新建", "是否清除当前内容？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._current_file = None
            self._set_default_content()
            self.status_label.setText("新建流程")

    def _on_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "打开流程文件", "flows",
            "YAML Files (*.yaml *.yml);;All Files (*)"
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.editor.setPlainText(f.read())
                self._current_file = path
                self.status_label.setText(f"已打开: {os.path.basename(path)}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"无法打开文件: {e}")

    def _on_save(self):
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as()

    def _on_save_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "保存流程文件", "flows",
            "YAML Files (*.yaml);;All Files (*)"
        )
        if path:
            self._save_to_file(path)
            self._current_file = path

    def _save_to_file(self, path):
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.toPlainText())
            self.status_label.setText(f"已保存: {os.path.basename(path)}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法保存文件: {e}")

    def _on_validate(self):
        yaml_text = self.editor.toPlainText()
        try:
            flow = self._parser.parse_string(yaml_text)
            errors = self._parser.validate(flow)
            if errors:
                msg = "\n".join(errors)
                self.status_label.setText(f"校验失败: {msg}")
                self.status_label.setStyleSheet("color: red; padding: 4px;")
                QMessageBox.warning(self, "校验结果", msg)
            else:
                self.status_label.setText(
                    f"校验通过 - 流程: {flow.name}, 步骤数: {len(flow.steps)}"
                )
                self.status_label.setStyleSheet("color: green; padding: 4px;")
                QMessageBox.information(self, "校验结果", "流程定义有效!")
        except FlowParseError as e:
            self.status_label.setText(f"解析错误: {e}")
            self.status_label.setStyleSheet("color: red; padding: 4px;")
            QMessageBox.critical(self, "语法错误", str(e))
        except Exception as e:
            self.status_label.setText("未知错误")
            self.status_label.setStyleSheet("color: red; padding: 4px;")
            QMessageBox.critical(self, "错误", str(e))

    def get_yaml_content(self) -> str:
        return self.editor.toPlainText()

    def set_yaml_content(self, content: str):
        self.editor.setPlainText(content)
