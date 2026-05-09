from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTreeWidget, QTreeWidgetItem, QGroupBox,
    QFormLayout, QLabel, QTextEdit, QSplitter, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from src.locator.selector_builder import SelectorBuilder
from src.locator.element_store import ElementStore


class ElementPicker(QWidget):
    element_selected = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self._selector_builder = SelectorBuilder()
        self._element_store = ElementStore()
        self._current_elements = []
        self._selected_element = None

        layout = QVBoxLayout(self)

        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("URL:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("输入目标页面 URL...")
        url_layout.addWidget(self.url_input)
        self.open_btn = QPushButton("打开页面")
        self.open_btn.clicked.connect(self._on_open_page)
        url_layout.addWidget(self.open_btn)
        self.scan_btn = QPushButton("扫描元素")
        self.scan_btn.clicked.connect(self._on_scan_elements)
        self.scan_btn.setEnabled(False)
        url_layout.addWidget(self.scan_btn)
        layout.addLayout(url_layout)

        splitter = QSplitter(Qt.Horizontal)

        left_group = QGroupBox("页面元素")
        left_layout = QVBoxLayout(left_group)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["元素", "类型", "ID/Name"])
        self.tree.setAlternatingRowColors(True)
        self.tree.currentItemChanged.connect(self._on_tree_selection)
        left_layout.addWidget(self.tree)
        splitter.addWidget(left_group)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        detail_group = QGroupBox("元素详情")
        self.detail_form = QFormLayout(detail_group)
        self.tag_label = QLabel("-")
        self.id_label = QLabel("-")
        self.name_label = QLabel("-")
        self.class_label = QLabel("-")
        self.text_label = QLabel("-")
        self.visible_label = QLabel("-")
        self.z_index_label = QLabel("-")
        self.frame_label = QLabel("-")
        self.detail_form.addRow("标签:", self.tag_label)
        self.detail_form.addRow("ID:", self.id_label)
        self.detail_form.addRow("Name:", self.name_label)
        self.detail_form.addRow("Class:", self.class_label)
        self.detail_form.addRow("文本:", self.text_label)
        self.detail_form.addRow("可见:", self.visible_label)
        self.detail_form.addRow("Z-Index:", self.z_index_label)
        self.detail_form.addRow("Frame:", self.frame_label)
        right_layout.addWidget(detail_group)

        selector_group = QGroupBox("推荐定位策略")
        selector_layout = QVBoxLayout(selector_group)
        self.selector_text = QTextEdit()
        self.selector_text.setReadOnly(True)
        self.selector_text.setMaximumHeight(120)
        selector_layout.addWidget(self.selector_text)
        right_layout.addWidget(selector_group)

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)
        layout.addWidget(splitter)

        btn_layout = QHBoxLayout()
        self.save_lib_btn = QPushButton("保存到元素库")
        self.save_lib_btn.clicked.connect(self._on_save_to_library)
        self.save_lib_btn.setEnabled(False)
        btn_layout.addWidget(self.save_lib_btn)
        self.export_yaml_btn = QPushButton("导出为 YAML 步骤")
        self.export_yaml_btn.clicked.connect(self._on_export_yaml)
        self.export_yaml_btn.setEnabled(False)
        btn_layout.addWidget(self.export_yaml_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def set_scanner(self, scanner):
        self._scanner = scanner
        self.scan_btn.setEnabled(True)

    def _on_open_page(self):
        QMessageBox.information(self, "提示",
            "请在流程执行中打开浏览器页面后使用扫描功能。\n"
            "当前为离线模式：可加载元素库中的已有元素。")

    def _on_scan_elements(self):
        QMessageBox.information(self, "提示",
            "扫描功能需在流程运行时通过 BrowserActions 触发。\n"
            "请在执行监控中运行包含扫描步骤的流程。")

    def display_elements(self, elements: list):
        self._current_elements = elements
        self.tree.clear()
        frames = {}
        for elem in elements:
            frame_name = elem.get("frame_name", "main")
            if frame_name not in frames:
                frames[frame_name] = QTreeWidgetItem(
                    self.tree, [f"iframe: {frame_name}", "", ""]
                )
            item = QTreeWidgetItem(frames[frame_name])
            tag = elem.get("tag", "")
            elem_id = elem.get("id", "") or elem.get("name", "")
            text = elem.get("text", "")[:30]
            item.setText(0, text or f"<{tag}>")
            item.setText(1, tag)
            item.setText(2, elem_id)
            item.setData(0, Qt.UserRole, elem)
        self.tree.expandAll()

    def load_from_element_store(self, site: str = None):
        self.tree.clear()
        if site is None:
            QMessageBox.information(self, "提示", "请指定站点名称以加载元素库")
            return
        elements = self._element_store.list_elements(site)
        if not elements:
            return
        site_item = QTreeWidgetItem(self.tree, [f"站点: {site}", "", ""])
        for page_name, elem_name, elem_data in elements:
            item = QTreeWidgetItem(site_item)
            item.setText(0, elem_name)
            item.setText(1, elem_data.get("strategy", ""))
            item.setText(2, elem_data.get("value", ""))
            item.setData(0, Qt.UserRole, elem_data)
        self.tree.expandAll()

    def _on_tree_selection(self, current, previous):
        if current is None:
            self._selected_element = None
            self.save_lib_btn.setEnabled(False)
            self.export_yaml_btn.setEnabled(False)
            return
        elem = current.data(0, Qt.UserRole)
        if elem is None:
            self._selected_element = None
            return
        self._selected_element = elem
        self._display_detail(elem)
        self.save_lib_btn.setEnabled(True)
        self.export_yaml_btn.setEnabled(True)

    def _display_detail(self, elem: dict):
        self.tag_label.setText(str(elem.get("tag", "-")))
        self.id_label.setText(str(elem.get("id") or "-"))
        self.name_label.setText(str(elem.get("name") or "-"))
        self.class_label.setText(str(elem.get("class") or "-"))
        self.text_label.setText(str((elem.get("text") or "")[:50]))
        self.visible_label.setText("是" if elem.get("visible") else "否")
        self.z_index_label.setText(str(elem.get("z_index", "-")))
        self.frame_label.setText(str(elem.get("frame_name", "-")))

        selectors = self._selector_builder.recommend_selector(elem)
        text_lines = []
        for s in selectors:
            text_lines.append(
                f"[{s['confidence']}] {s['strategy']}: {s['value']}  — {s['reason']}"
            )
        self.selector_text.setPlainText("\n".join(text_lines))

    def _on_save_to_library(self):
        if self._selected_element is None:
            return
        site = self.url_input.text() or "default"
        name = (
            self._selected_element.get("id")
            or self._selected_element.get("name")
            or f"elem_{id(self._selected_element)}"
        )
        selectors = self._selector_builder.recommend_selector(self._selected_element)
        if selectors:
            data = {
                "strategy": selectors[0]["strategy"],
                "value": selectors[0]["value"],
                "frame": self._selected_element.get("frame_name"),
                "description": self._selected_element.get("text", ""),
            }
            self._element_store.save_element(site, "default", name, data)
            QMessageBox.information(self, "成功", f"元素 '{name}' 已保存到元素库")

    def _on_export_yaml(self):
        if self._selected_element is None:
            return
        selectors = self._selector_builder.recommend_selector(self._selected_element)
        if not selectors:
            return
        yaml_str = (
            f"- id: element_{self._selected_element.get('tag', '')}\n"
            f"  action: browser.click\n"
            f"  params:\n"
            f"    locator:\n"
            f"      strategy: {selectors[0]['strategy']}\n"
            f"      value: \"{selectors[0]['value']}\"\n"
        )
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("YAML 步骤")
        msg.setText("生成的 YAML 步骤:")
        msg.setDetailedText(yaml_str)
        msg.exec_()
