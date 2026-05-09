import asyncio, functools
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QTreeWidget, QTreeWidgetItem, QGroupBox,
    QFormLayout, QLabel, QTextEdit, QSplitter, QMessageBox, QApplication
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from src.locator.selector_builder import SelectorBuilder
from src.locator.element_store import ElementStore
from src.locator.scanner import PageScanner


def _run_async(coro):
    """Run an async coroutine synchronously without blocking the Qt event loop."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


class ElementPicker(QWidget):
    element_selected = pyqtSignal(dict)

    def __init__(self, browser_actions=None):
        super().__init__()
        self._browser_actions = browser_actions
        self._scanner = None
        self._selector_builder = SelectorBuilder()
        self._element_store = ElementStore()
        self._current_elements = []
        self._selected_element = None
        self._page_loaded = False
        self._highlight_timer = None
        self._last_highlighted = None

        layout = QVBoxLayout(self)

        url_layout = QHBoxLayout()
        url_layout.addWidget(QLabel("URL:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("输入目标页面 URL...")
        self.url_input.returnPressed.connect(self._on_open_page)
        url_layout.addWidget(self.url_input)
        self.open_btn = QPushButton("打开页面")
        self.open_btn.clicked.connect(self._on_open_page)
        url_layout.addWidget(self.open_btn)
        self.scan_btn = QPushButton("扫描元素")
        self.scan_btn.clicked.connect(self._on_scan_elements)
        self.scan_btn.setEnabled(False)
        url_layout.addWidget(self.scan_btn)
        self.close_btn = QPushButton("关闭浏览器")
        self.close_btn.clicked.connect(self._on_close_browser)
        self.close_btn.setEnabled(False)
        url_layout.addWidget(self.close_btn)
        layout.addLayout(url_layout)

        self.status_label = QLabel("离线模式 - 输入 URL 后点\"打开页面\"进入在线模式")
        self.status_label.setStyleSheet("color: #999; padding: 2px;")
        layout.addWidget(self.status_label)

        splitter = QSplitter(Qt.Horizontal)

        # Left: element tree
        left_group = QGroupBox("页面元素")
        left_layout = QVBoxLayout(left_group)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["元素", "类型", "ID/Name"])
        self.tree.setAlternatingRowColors(True)
        self.tree.currentItemChanged.connect(self._on_tree_selection)
        self.tree.setMouseTracking(True)
        left_layout.addWidget(self.tree)
        splitter.addWidget(left_group)

        # Right: element details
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
        self.load_lib_btn = QPushButton("加载元素库")
        self.load_lib_btn.clicked.connect(self._on_load_library)
        btn_layout.addWidget(self.load_lib_btn)
        layout.addLayout(btn_layout)

    def _on_open_page(self):
        """Open URL in Playwright browser (online mode)."""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "提示", "请输入 URL")
            return
        if not url.startswith("http"):
            url = "https://" + url
            self.url_input.setText(url)

        self.status_label.setText(f"正在打开 {url}...")
        self.status_label.setStyleSheet("color: #DCDCAA; padding: 2px;")
        QApplication.processEvents()

        try:
            _run_async(self._open_page_async(url))
        except Exception as e:
            self.status_label.setText(f"打开页面失败: {e}")
            self.status_label.setStyleSheet("color: #F44747; padding: 2px;")
            return

        self._page_loaded = True
        self.scan_btn.setEnabled(True)
        self.close_btn.setEnabled(True)
        self.status_label.setText(f"页面已打开 - {url}")
        self.status_label.setStyleSheet("color: #4EC9B0; padding: 2px;")

        # Auto-scan after page load
        QTimer.singleShot(500, self._on_scan_elements)

    async def _open_page_async(self, url):
        if self._browser_actions is None:
            raise RuntimeError("BrowserActions 未初始化")
        if self._browser_actions._browser is not None:
            await self._browser_actions.close()
        await self._browser_actions.start()
        await self._browser_actions.navigate(url)
        self._scanner = PageScanner(self._browser_actions._page)

    def _on_scan_elements(self):
        """Scan all interactive elements on the current page."""
        if self._scanner is None or not self._page_loaded:
            QMessageBox.information(self, "提示", "请先打开页面")
            return

        self.status_label.setText("正在扫描页面元素...")
        self.status_label.setStyleSheet("color: #DCDCAA; padding: 2px;")
        QApplication.processEvents()

        try:
            elements = _run_async(self._scanner.scan_all_elements())
        except Exception as e:
            self.status_label.setText(f"扫描失败: {e}")
            self.status_label.setStyleSheet("color: #F44747; padding: 2px;")
            return

        self.display_elements(elements)
        self.status_label.setText(f"已扫描到 {len(elements)} 个元素")
        self.status_label.setStyleSheet("color: #4EC9B0; padding: 2px;")

    def _on_close_browser(self):
        """Close the browser session."""
        if self._browser_actions:
            try:
                _run_async(self._browser_actions.close())
            except Exception:
                pass
        self._scanner = None
        self._page_loaded = False
        self._current_elements = []
        self.tree.clear()
        self.scan_btn.setEnabled(False)
        self.close_btn.setEnabled(False)
        self.save_lib_btn.setEnabled(False)
        self.export_yaml_btn.setEnabled(False)
        self.status_label.setText("离线模式 - 输入 URL 后点\"打开页面\"进入在线模式")
        self.status_label.setStyleSheet("color: #999; padding: 2px;")

    # --- element display and interaction ---

    def display_elements(self, elements: list):
        self._current_elements = elements
        self.tree.clear()
        frames = {}
        for elem in elements:
            frame_name = elem.get("frame_name", "main")
            if frame_name not in frames:
                frames[frame_name] = QTreeWidgetItem(
                    self.tree, [f"iframe: {frame_name}", str(len([e for e in elements if e.get('frame_name') == frame_name])), ""]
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

        # Highlight element in browser (online mode only)
        if self._page_loaded and self._scanner and elem:
            self._highlight_in_browser(elem)

    def _highlight_in_browser(self, elem: dict):
        """Highlight element in the browser (online mode)."""
        if self._last_highlighted:
            try:
                _run_async(self._scanner.remove_highlight(self._last_highlighted))
            except Exception:
                pass
        try:
            _run_async(self._scanner.highlight_element(elem, duration=3000))
            self._last_highlighted = elem
        except Exception:
            pass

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

    def _on_load_library(self):
        site = self.url_input.text() or "default"
        self.tree.clear()
        elements = self._element_store.list_elements(site)
        if not elements:
            QMessageBox.information(self, "提示", f"站点 '{site}' 无已保存元素")
            return
        site_item = QTreeWidgetItem(self.tree, [f"站点: {site}", "", ""])
        for page_name, elem_name, elem_data in elements:
            item = QTreeWidgetItem(site_item)
            item.setText(0, elem_name)
            item.setText(1, elem_data.get("strategy", ""))
            item.setText(2, elem_data.get("value", ""))
            item.setData(0, Qt.UserRole, elem_data)
        self.tree.expandAll()
        self.status_label.setText(f"已加载元素库: {site} ({len(elements)} 个元素)")
        self.status_label.setStyleSheet("color: #4EC9B0; padding: 2px;")
