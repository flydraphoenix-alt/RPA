import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QStackedWidget, QStatusBar, QLabel, QSplitter, QApplication
)
from PyQt5.QtCore import Qt, QCoreApplication

# 尝试导入 QWebEngineProfile（不同版本的 PyQt5 位置不同）
try:
    from PyQt5.QtWebEngineWidgets import QWebEngineProfile
except ImportError:
    try:
        from PyQt5.QtWebEngineCore import QWebEngineProfile
    except ImportError:
        QWebEngineProfile = None

from src.actions.browser_actions import BrowserActions
from src.gui.element_picker import ElementPicker
from src.gui.element_picker_web import ElementPickerWeb
from src.gui.matrix_editor import MatrixEditor
from src.gui.run_monitor import RunMonitor
from src.gui.log_viewer import LogViewer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RPA 流程自动化系统")
        self.resize(1200, 800)

        self._browser_actions = BrowserActions(config={
            "headless": False,
            "timeout": 30000,
        })

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)

        self.nav_list = QListWidget()
        self.nav_list.addItems(["元素拾取", "网页选择器", "流程编辑器", "执行监控", "日志查看器"])
        self.nav_list.setFixedWidth(140)
        self.nav_list.currentRowChanged.connect(self._on_nav_changed)
        splitter.addWidget(self.nav_list)

        self.stack = QStackedWidget()
        self.element_picker = ElementPicker(browser_actions=self._browser_actions)
        self.element_picker_web = ElementPickerWeb()
        self.flow_editor = MatrixEditor()
        self.run_monitor = RunMonitor(browser_actions=self._browser_actions)
        self.log_viewer = LogViewer()
        self.stack.addWidget(self.element_picker)
        self.stack.addWidget(self.element_picker_web)
        self.stack.addWidget(self.flow_editor)
        self.stack.addWidget(self.run_monitor)
        self.stack.addWidget(self.log_viewer)
        splitter.addWidget(self.stack)

        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)

        self.status_bar = QStatusBar()
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        self.setStatusBar(self.status_bar)

        self.nav_list.setCurrentRow(0)

    def _on_nav_changed(self, index):
        self.stack.setCurrentIndex(index)

    def show_element_picker(self):
        self.nav_list.setCurrentRow(0)

    def show_element_picker_web(self):
        self.nav_list.setCurrentRow(1)

    def show_flow_editor(self):
        self.nav_list.setCurrentRow(2)

    def show_run_monitor(self):
        self.nav_list.setCurrentRow(3)

    def show_log_viewer(self):
        self.nav_list.setCurrentRow(4)

    def set_status(self, text):
        self.status_label.setText(text)

    def closeEvent(self, event):
        self.element_picker._poll_timer.stop()
        self.element_picker._disable_pick_mode_silent()
        if self._browser_actions:
            try:
                from src.gui.element_picker import _run_async
                _run_async(self._browser_actions.close())
            except Exception:
                pass
        event.accept()


def run_gui():
    # 禁用 QtWebEngine 缓存以避免权限问题
    # 在创建 QApplication 之前配置
    os.environ['QTWEBENGINE_CHROMIUM_FLAGS'] = '--disable-gpu-shader-disk-cache'
    
    app = QApplication(sys.argv)
    
    # 尝试禁用缓存（如果 QWebEngineProfile 可用）
    if QWebEngineProfile is not None:
        try:
            profile = QWebEngineProfile.defaultProfile()
            profile.setCachePath("")  # 设置为空禁用缓存
            profile.setPersistentStoragePath("")  # 禁用持久存储
        except Exception as e:
            # 如果出错，继续运行（这个只是为了抑制警告）
            pass
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    run_gui()
