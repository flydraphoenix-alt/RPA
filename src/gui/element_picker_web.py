"""
网页元素拾取器 GUI：整合所有模块的用户界面
"""

import sys
import os
import asyncio
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, 
    QLabel, QTextEdit, QSplitter, QMessageBox, QCheckBox, QListWidget, QListWidgetItem, 
    QApplication, QComboBox, QDialog, QInputDialog, QPlainTextEdit
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QEvent
from PyQt5.QtGui import QFont
import pyperclip

from src.gui.web_view_bridge import WebViewBridge
from src.locator.element_inspector import ElementInspector
from src.locator.table_locator import TableLocator
from src.locator.element_label_manager import ElementLabelManager
from src.locator.bookmark_manager import BookmarkManager
from src.flow.flow_generator_auto import FlowGeneratorAuto


# 获取或创建事件循环
def _get_event_loop():
    """获取或创建事件循环"""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError("Event loop is closed")
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop


def _run_async(coro):
    """同步运行异步协程"""
    loop = _get_event_loop()
    return loop.run_until_complete(coro)


class ElementPickerWeb(QWidget):
    """网页元素拾取器 GUI"""

    element_selected = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._web_view = None
        self._inspector = None
        self._table_locator = None
        self._label_manager = ElementLabelManager()
        self._bookmark_manager = BookmarkManager()
        self._flow_generator = FlowGeneratorAuto()
        self._current_url = None
        self._current_element = None
        self._current_xpath = None
        self._current_css = None
        self._auto_mode = False
        self._select_mode = False  # 默认浏览模式
        self._hover_timer = None
        
        self.initUI()
        self.destroyed.connect(self._cleanup)

    def append_log(self, message: str):
        """添加日志条目"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        self.log_view.appendPlainText(log_entry)
        # 自动滚动到底部
        self.log_view.verticalScrollBar().setValue(
            self.log_view.verticalScrollBar().maximum()
        )

    def initUI(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)
        
        # 顶部工具栏
        toolbar_layout = QHBoxLayout()
        
        toolbar_layout.addWidget(QLabel("URL:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("输入 URL，如 https://www.google.com")
        self.url_input.returnPressed.connect(self._on_open_page)
        toolbar_layout.addWidget(self.url_input)
        
        self.open_btn = QPushButton("打开页面")
        self.open_btn.clicked.connect(self._on_open_page)
        toolbar_layout.addWidget(self.open_btn)
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self._on_close_browser)
        self.close_btn.setEnabled(False)
        toolbar_layout.addWidget(self.close_btn)
        
        # 选择/浏览模式切换
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["选择模式（可悬停）", "浏览模式（可交互）"])
        self.mode_combo.setCurrentIndex(1)  # 默认为浏览模式（索引1）
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        toolbar_layout.addWidget(self.mode_combo)
        
        self.auto_mode_check = QCheckBox("自动流程模式")
        self.auto_mode_check.toggled.connect(self._on_auto_mode_toggled)
        toolbar_layout.addWidget(self.auto_mode_check)
        
        self.generate_flow_btn = QPushButton("生成流程")
        self.generate_flow_btn.clicked.connect(self._on_generate_flow)
        self.generate_flow_btn.setEnabled(False)
        toolbar_layout.addWidget(self.generate_flow_btn)
        
        self.clear_btn = QPushButton("清空")
        self.clear_btn.clicked.connect(self._on_clear)
        toolbar_layout.addWidget(self.clear_btn)
        
        layout.addLayout(toolbar_layout)
        
        # 主体：网页 + 信息面板
        splitter = QSplitter(Qt.Horizontal)
        
        # 网页视图
        self._web_view = WebViewBridge()
        self._web_view.page_loaded.connect(self._on_page_loaded)
        self._web_view.page_load_failed.connect(self._on_page_load_failed)
        splitter.addWidget(self._web_view)
        
        # 右侧信息面板
        info_layout = QVBoxLayout()
        
        # 元素信息显示
        info_layout.addWidget(QLabel("元素信息"))
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(200)
        self.info_text.setFont(QFont("Courier", 8))
        info_layout.addWidget(self.info_text)
        
        # 选择器显示和复制
        selector_layout = QHBoxLayout()
        selector_layout.addWidget(QLabel("选择器:"))
        self.selector_input = QLineEdit()
        self.selector_input.setReadOnly(True)
        self.selector_input.setPlaceholderText("XPath/CSS 将显示在这里")
        selector_layout.addWidget(self.selector_input)
        
        self.copy_xpath_btn = QPushButton("复制XPath")
        self.copy_xpath_btn.setMaximumWidth(80)
        self.copy_xpath_btn.clicked.connect(self._on_copy_xpath)
        self.copy_xpath_btn.setEnabled(False)
        selector_layout.addWidget(self.copy_xpath_btn)
        
        self.copy_css_btn = QPushButton("复制CSS")
        self.copy_css_btn.setMaximumWidth(80)
        self.copy_css_btn.clicked.connect(self._on_copy_css)
        self.copy_css_btn.setEnabled(False)
        selector_layout.addWidget(self.copy_css_btn)
        
        self.bookmark_btn = QPushButton("📌 加入书签")
        self.bookmark_btn.setMaximumWidth(80)
        self.bookmark_btn.clicked.connect(self._on_add_bookmark)
        self.bookmark_btn.setEnabled(False)
        selector_layout.addWidget(self.bookmark_btn)
        
        info_layout.addLayout(selector_layout)
        
        # 标签管理
        info_layout.addWidget(QLabel("标签管理"))
        self.label_input = QLineEdit()
        self.label_input.setPlaceholderText("输入标签名")
        info_layout.addWidget(self.label_input)
        
        self.save_label_btn = QPushButton("保存标签到此页")
        self.save_label_btn.clicked.connect(self._on_save_label)
        self.save_label_btn.setEnabled(False)
        info_layout.addWidget(self.save_label_btn)
        
        # 已标记的标签列表
        info_layout.addWidget(QLabel("页面标签列表"))
        self.labels_list = QListWidget()
        self.labels_list.setMaximumHeight(100)
        info_layout.addWidget(self.labels_list)
        
        # 书签管理
        info_layout.addWidget(QLabel("快速书签"))
        self.bookmarks_combo = QComboBox()
        self.bookmarks_combo.currentIndexChanged.connect(self._on_bookmark_selected)
        info_layout.addWidget(self.bookmarks_combo)
        
        bookmark_btn_layout = QHBoxLayout()
        
        self.add_bookmark_btn = QPushButton("➕ 添加")
        self.add_bookmark_btn.clicked.connect(self._on_add_bookmark_quick)
        self.add_bookmark_btn.setEnabled(False)
        bookmark_btn_layout.addWidget(self.add_bookmark_btn)
        
        self.use_bookmark_btn = QPushButton("使用书签")
        self.use_bookmark_btn.clicked.connect(self._on_use_bookmark)
        self.use_bookmark_btn.setEnabled(False)
        bookmark_btn_layout.addWidget(self.use_bookmark_btn)
        
        self.edit_bookmark_btn = QPushButton("编辑")
        self.edit_bookmark_btn.clicked.connect(self._on_edit_bookmark)
        self.edit_bookmark_btn.setEnabled(False)
        bookmark_btn_layout.addWidget(self.edit_bookmark_btn)
        
        self.delete_bookmark_btn = QPushButton("删除")
        self.delete_bookmark_btn.clicked.connect(self._on_delete_bookmark)
        self.delete_bookmark_btn.setEnabled(False)
        bookmark_btn_layout.addWidget(self.delete_bookmark_btn)
        
        info_layout.addLayout(bookmark_btn_layout)
        
        # 添加到流程按钮
        self.add_to_flow_btn = QPushButton("+ 添加到流程")
        self.add_to_flow_btn.clicked.connect(self._on_add_to_flow)
        self.add_to_flow_btn.setEnabled(False)
        info_layout.addWidget(self.add_to_flow_btn)
        
        info_layout.addStretch()
        
        info_widget = QWidget()
        info_widget.setLayout(info_layout)
        info_widget.setMaximumWidth(400)
        
        splitter.addWidget(info_widget)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter)
        
        # 日志显示区（放在底部，需要拖动分隔符才能看到）
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumHeight(50)  # 初始高度很小
        self.log_view.setFont(QFont("Courier", 8))
        self.log_view.setStyleSheet("color: #666; background-color: #f5f5f5; border-top: 1px solid #ccc;")
        self.append_log("系统就绪 - 输入 URL 后点\"打开页面\"")
        layout.addWidget(self.log_view)

    async def _open_page_async(self, url: str):
        """异步打开页面"""
        self._web_view.load_url(url)
        await asyncio.sleep(3)  # 等待页面加载

    def _on_open_page(self):
        """打开页面"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "错误", "请输入 URL")
            return
        
        # 修复 URL 格式（替换反斜杠为正斜杠）
        url = url.replace("\\", "/")
        
        if not url.startswith("http"):
            url = "https://" + url
        
        self.url_input.setText(url)
        self.append_log(f"正在加载: {url}")
        self._web_view.load_url(url)

    def _on_page_loaded(self):
        """页面加载完成"""
        self._current_url = self._web_view.get_current_url()
        title = self._web_view.get_current_title()
        self.append_log(f"页面已加载 - {self._current_url} | {title}")
        
        self.close_btn.setEnabled(True)
        self.save_label_btn.setEnabled(True)
        self.add_to_flow_btn.setEnabled(True)
        self.generate_flow_btn.setEnabled(self._auto_mode)
        self.bookmark_btn.setEnabled(True)
        self.append_log(f"✅ 页面加载成功")
        
        # 创建检查器（必须在设置悬停检测之前）
        self._inspector = ElementInspector(self._web_view.page())
        self._table_locator = TableLocator(self._web_view.page())
        
        # 注入悬停监听器（必须在使用悬停检测之前）
        self._web_view._inject_hover_listener()
        
        # 刷新标签列表
        self._refresh_labels_list()
        
        # 刷新书签列表
        self._refresh_bookmarks_list()
        
        # 根据当前模式设置悬停监听和点击事件（必须在创建检查器之后）
        if self._select_mode:
            self._setup_hover_detection()
            self._web_view.disable_clicks()  # 选择模式下禁用点击
        else:
            self._disable_hover_detection()
            self._web_view.enable_clicks()   # 浏览模式下启用点击

    def _on_page_load_failed(self, error_msg: str):
        """页面加载失败"""
        self.append_log(f"❌ 加载失败: {error_msg}")
        QMessageBox.critical(self, "加载失败", f"页面加载失败: {error_msg}")

    def _on_mode_changed(self, index: int):
        """模式切换"""
        self._select_mode = (index == 0)
        
        if self._select_mode:
            # 选择模式：启用悬停检测，禁用网页交互
            self.append_log("🎯 切换为选择模式 - 鼠标悬停检测元素，网页内容不可交互")
            self._setup_hover_detection()
            # 禁用点击导航
            if self._web_view:
                self._web_view.disable_clicks()
        else:
            # 浏览模式：禁用悬停检测，启用网页交互
            self.append_log("🌐 切换为浏览模式 - 可以点击网页链接和元素，建立流程")
            self._disable_hover_detection()
            # 启用点击导航
            if self._web_view:
                self._web_view.enable_clicks()

    def _setup_hover_detection(self):
        """设置悬停检测（通过定时轮询实现）"""
        if self._hover_timer:
            return  # 已经启用
        
        timer = QTimer()
        timer.timeout.connect(self._check_hovered_element)
        timer.start(500)  # 每 500ms 检查一次
        self._hover_timer = timer

    def _disable_hover_detection(self):
        """禁用悬停检测"""
        if self._hover_timer:
            self._hover_timer.stop()
            self._hover_timer = None
        
        self.info_text.clear()
        self.selector_input.clear()
        self.copy_xpath_btn.setEnabled(False)
        self.copy_css_btn.setEnabled(False)
        self.bookmark_btn.setEnabled(False)
        self.add_bookmark_btn.setEnabled(False)

    def _check_hovered_element(self):
        """检查当前悬停的元素"""
        if not self._web_view or not self._inspector or not self._select_mode:
            return
        
        # 获取悬停元素（通过 JavaScript）
        # 注意：callback 会被立即调用，即使结果是 undefined
        def on_hover_element(result):
            # 调试信息
            if result is None:
                return  # 没有悬停元素
            if isinstance(result, dict):
                self._on_element_hovered(result)
        
        self._web_view.page().runJavaScript(
            "window._hovered_element;",
            on_hover_element
        )

    def _on_element_hovered(self, element_info: dict):
        """元素悬停处理"""
        if element_info == self._current_element:
            return  # 防止重复更新
        
        self._current_element = element_info
        
        # 更新信息面板
        info_text = f"""Tag: {element_info.get('tag')}
ID: {element_info.get('id') or '-'}
Class: {element_info.get('class') or '-'}
Text: {element_info.get('text', '')[:50] or '-'}
Placeholder: {element_info.get('placeholder') or '-'}
Type: {element_info.get('type') or '-'}
在表格中: {'是' if element_info.get('in_table') else '否'}
可见: {'是' if element_info.get('visible') else '否'}"""
        
        self.info_text.setText(info_text)
        
        # 显示选择器
        xpath = element_info.get('xpath', '')
        css = element_info.get('css', '')
        
        if xpath:
            self.selector_input.setText(f"XPath: {xpath}")
        elif css:
            self.selector_input.setText(f"CSS: {css}")
        
        # 启用复制按钮
        self.copy_xpath_btn.setEnabled(bool(xpath))
        self.copy_css_btn.setEnabled(bool(css))
        
        # 启用【添加】书签按钮
        self.add_bookmark_btn.setEnabled(True)
        # 同时启用顶部的快速添加书签按钮
        self.bookmark_btn.setEnabled(True)
        
        # 保存当前选择的选择器
        self._current_xpath = xpath
        self._current_css = css

    def _on_save_label(self):
        """保存标签"""
        if not self._current_element or not self._current_url:
            QMessageBox.warning(self, "错误", "请先选择一个元素")
            return
        
        label_name = self.label_input.text().strip()
        if not label_name:
            QMessageBox.warning(self, "错误", "请输入标签名")
            return
        
        selector = self._current_element.get('id') or self._current_element.get('class') or 'unknown'
        
        self._label_manager.add_label(
            selector=selector,
            label_name=label_name,
            page_url=self._current_url,
            page_title=self._web_view.get_current_title()
        )
        
        QMessageBox.information(self, "成功", f"标签 '{label_name}' 已保存")
        self.label_input.clear()
        self._refresh_labels_list()

    def _refresh_labels_list(self):
        """刷新标签列表显示"""
        self.labels_list.clear()
        
        if self._current_url:
            labels = self._label_manager.list_labels_by_page(self._current_url)
            for label_info in labels:
                item = QListWidgetItem(label_info["label"])
                item.setData(Qt.UserRole, label_info)
                self.labels_list.addItem(item)

    def _refresh_bookmarks_list(self):
        """刷新书签列表"""
        self.bookmarks_combo.clear()
        self.bookmarks_combo.addItem("-- 选择书签 --", None)
        
        bookmarks = self._bookmark_manager.get_all_bookmarks()
        for bookmark in bookmarks:
            display_text = f"{bookmark['name']} ({bookmark['selector_type']})"
            self.bookmarks_combo.addItem(display_text, bookmark)
        
        if len(bookmarks) == 0:
            self.use_bookmark_btn.setEnabled(False)
            self.edit_bookmark_btn.setEnabled(False)
            self.delete_bookmark_btn.setEnabled(False)

    def _on_add_bookmark(self):
        """添加当前元素为书签"""
        if not self._current_element or not self._current_url:
            QMessageBox.warning(self, "错误", "请先选择一个元素")
            return
        
        # 获取书签名称
        name, ok = QInputDialog.getText(self, "添加书签", "输入书签名称:")
        if not ok or not name.strip():
            return
        
        name = name.strip()
        
        # 添加书签
        bookmark = self._bookmark_manager.add_bookmark(
            selector=self._current_xpath or self._current_css,
            name=name,
            page_url=self._current_url,
            page_title=self._web_view.get_current_title(),
            selector_type="xpath" if self._current_xpath else "css",
            description=f"Tag: {self._current_element.get('tag')}"
        )
        
        QMessageBox.information(self, "成功", f"书签 '{name}' 已添加")
        self._refresh_bookmarks_list()

    def _on_add_bookmark_quick(self):
        """快速书签区域的【添加】按钮 - 添加当前元素为书签"""
        # 直接调用 _on_add_bookmark 方法
        self._on_add_bookmark()

    def _on_bookmark_selected(self, index: int):
        """书签选择变化"""
        bookmark = self.bookmarks_combo.currentData()
        
        if bookmark:
            self.use_bookmark_btn.setEnabled(True)
            self.edit_bookmark_btn.setEnabled(True)
            self.delete_bookmark_btn.setEnabled(True)
        else:
            self.use_bookmark_btn.setEnabled(False)
            self.edit_bookmark_btn.setEnabled(False)
            self.delete_bookmark_btn.setEnabled(False)

    def _on_use_bookmark(self):
        """使用书签"""
        bookmark = self.bookmarks_combo.currentData()
        
        if not bookmark:
            QMessageBox.warning(self, "错误", "请选择一个书签")
            return
        
        selector = bookmark["selector"]
        selector_type = bookmark["selector_type"]
        
        # 复制到剪贴板
        try:
            pyperclip.copy(selector)
            QMessageBox.information(
                self, 
                "成功", 
                f"书签 '{bookmark['name']}' 的 {selector_type.upper()} 已复制到剪贴板"
            )
        except Exception as e:
            QMessageBox.warning(self, "错误", f"复制失败: {str(e)}")

    def _on_edit_bookmark(self):
        """编辑书签"""
        bookmark = self.bookmarks_combo.currentData()
        
        if not bookmark:
            QMessageBox.warning(self, "错误", "请选择一个书签")
            return
        
        # 弹出编辑对话框
        new_name, ok = QInputDialog.getText(
            self, 
            "编辑书签", 
            "输入新的书签名称:", 
            text=bookmark["name"]
        )
        
        if not ok or not new_name.strip():
            return
        
        # 更新书签
        self._bookmark_manager.update_bookmark(
            bookmark["id"],
            name=new_name.strip()
        )
        
        QMessageBox.information(self, "成功", "书签已更新")
        self._refresh_bookmarks_list()

    def _on_delete_bookmark(self):
        """删除书签"""
        bookmark = self.bookmarks_combo.currentData()
        
        if not bookmark:
            QMessageBox.warning(self, "错误", "请选择一个书签")
            return
        
        # 确认删除
        reply = QMessageBox.question(
            self, 
            "确认删除", 
            f"确定要删除书签 '{bookmark['name']}' 吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._bookmark_manager.delete_bookmark(bookmark["id"])
            QMessageBox.information(self, "成功", "书签已删除")
            self._refresh_bookmarks_list()

    def _on_auto_mode_toggled(self, checked: bool):
        """自动模式切换"""
        self._auto_mode = checked
        self.generate_flow_btn.setEnabled(checked and self._web_view and self._web_view.get_current_url())

    def _on_add_to_flow(self):
        """添加到流程"""
        if not self._current_element or not self._current_url:
            QMessageBox.warning(self, "错误", "请先选择一个元素")
            return
        
        if self._auto_mode:
            # 在自动模式下，记录操作
            self._flow_generator.record_click(self._current_element, self._current_url)
            QMessageBox.information(self, "成功", "已记录操作")
        else:
            # 手动模式：直接发出信号
            self.element_selected.emit(self._current_element)

    def _on_copy_xpath(self):
        """复制 XPath"""
        if self._current_xpath:
            try:
                pyperclip.copy(self._current_xpath)
                QMessageBox.information(self, "成功", "XPath 已复制到剪贴板")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"复制失败: {str(e)}")

    def _on_copy_css(self):
        """复制 CSS 选择器"""
        if self._current_css:
            try:
                pyperclip.copy(self._current_css)
                QMessageBox.information(self, "成功", "CSS 选择器已复制到剪贴板")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"复制失败: {str(e)}")

    def _on_generate_flow(self):
        """生成流程"""
        if self._flow_generator.get_action_count() == 0:
            QMessageBox.warning(self, "错误", "还没有记录任何操作")
            return
        
        steps = self._flow_generator.generate_steps()
        
        # 显示生成的步骤
        steps_text = "生成的流程步骤：\n\n"
        for i, step in enumerate(steps, 1):
            steps_text += f"{i}. {step.get('type', 'unknown')} - {step.get('selector', 'N/A')}\n"
        
        QMessageBox.information(self, "流程生成", steps_text)
        
        # 清空记录
        self._flow_generator.clear_sequence()

    def _on_close_browser(self):
        """关闭浏览器"""
        if self._web_view:
            self._web_view.close()
            self.close_btn.setEnabled(False)
            self.save_label_btn.setEnabled(False)
            self.add_to_flow_btn.setEnabled(False)
        self._disable_hover_detection()
        self.append_log("📴 浏览器已关闭")

    def _on_clear(self):
        """清空所有"""
        self._flow_generator.clear_sequence()
        self.label_input.clear()
        self.info_text.clear()
        QMessageBox.information(self, "成功", "已清空所有记录")

    def _cleanup(self):
        """清理资源"""
        self._disable_hover_detection()
        if self._web_view:
            self._web_view.close()
