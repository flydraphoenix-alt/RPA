"""
网页视图桥接器：管理 QWebEngineView、JavaScript 注入、页面控制
"""

from PyQt5.QtWidgets import QWidget
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEnginePage
from PyQt5.QtCore import pyqtSignal, QUrl
from typing import Optional, Callable, Any
import asyncio


class CustomWebEnginePage(QWebEnginePage):
    """自定义 QWebEnginePage 用于处理所有导航请求"""
    
    def acceptNavigationRequest(self, request, navigationType):
        """
        接受所有导航请求
        
        Args:
            request: 导航请求对象
            navigationType: 导航类型
            
        Returns:
            True 允许导航
        """
        # 始终允许导航
        return True


class WebViewBridge(QWebEngineView):
    """
    网页视图桥接器。
    职责：管理 QWebEngineView、注入 JS、页面控制、事件回调
    """

    # 信号定义
    page_loaded = pyqtSignal()
    page_load_failed = pyqtSignal(str)
    element_hovered = pyqtSignal(dict)  # 元素悬停事件

    def __init__(self, parent=None):
        """
        初始化 WebViewBridge
        
        Args:
            parent: 父 widget
        """
        super().__init__(parent)
        self._current_url = None
        self._current_title = None
        self._hover_callback = None
        
        # 使用自定义页面来处理所有导航请求
        self._page = CustomWebEnginePage(self)
        self.setPage(self._page)
        
        # 启用所有必要的特性以支持导航
        settings = self._page.settings()
        settings.setAttribute(settings.JavascriptEnabled, True)
        settings.setAttribute(settings.LocalStorageEnabled, True)
        
        # 设置页面加载完成信号
        self._page.loadFinished.connect(self._on_page_loaded)
        
        # 设置标题变化信号
        self.titleChanged.connect(self._on_title_changed)
        
        # 设置 URL 变化信号
        self.urlChanged.connect(self._on_url_changed)

    def _on_page_loaded(self, ok: bool) -> None:
        """
        页面加载完成回调
        
        Args:
            ok: 是否成功加载
        """
        if ok:
            self._current_url = self.url().toString()
            self._current_title = self.title()
            self.page_loaded.emit()
            # 页面加载成功后注入悬停监听
            self._inject_hover_listener()
        else:
            error_msg = "Failed to load page"
            self.page_load_failed.emit(error_msg)

    def _on_title_changed(self, title: str) -> None:
        """
        标题变化回调
        
        Args:
            title: 新标题
        """
        self._current_title = title

    def _on_url_changed(self, url: QUrl) -> None:
        """
        URL 变化回调
        
        Args:
            url: 新 URL
        """
        self._current_url = url.toString()

    def load_url(self, url: str) -> None:
        """
        加载页面
        
        Args:
            url: 页面 URL
        """
        self.load(QUrl(url))

    def get_current_url(self) -> Optional[str]:
        """
        获取当前页面 URL
        
        Returns:
            当前 URL 字符串
        """
        return self._current_url

    def get_current_title(self) -> Optional[str]:
        """
        获取当前页面标题
        
        Returns:
            当前页面标题
        """
        return self._current_title

    def get_page_context(self) -> dict:
        """
        获取页面上下文信息
        
        Returns:
            包含 url、title、timestamp 的字典
        """
        from datetime import datetime
        
        return {
            "url": self._current_url,
            "title": self._current_title,
            "timestamp": datetime.now().isoformat()
        }

    def set_hover_listener(self, callback: Callable[[dict], None]) -> None:
        """
        设置悬停监听回调函数
        
        Args:
            callback: 回调函数，接收元素信息字典
        """
        self._hover_callback = callback
        self._inject_hover_listener()

    def _inject_hover_listener(self) -> None:
        """
        注入 JavaScript 悬停监听器和选择器生成器
        """
        js_code = """
        (function() {
            // 防止重复注入
            if (window._rpa_hover_listener_injected) {
                return;
            }
            window._rpa_hover_listener_injected = true;
            
            // XPath 生成函数
            window._generateXPath = function(element) {
                if (element.id)
                    return "//*[@id='" + element.id + "']";
                if (element === document.body)
                    return "/html/body";
                
                const names = [];
                while (element.parentElement) {
                    let name = element.localName;
                    if (element.id) {
                        names.unshift('*[@id="' + element.id + '"]');
                        break;
                    } else {
                        if (element === element.ownerDocument.documentElement)
                            name = 'html';
                        
                        let sibling = element;
                        let count = 1;
                        while (sibling = sibling.previousElementSibling) {
                            if (sibling.localName === name) count++;
                        }
                        
                        if (count > 1)
                            names.unshift(name + "[" + count + "]");
                        else
                            names.unshift(name);
                    }
                    element = element.parentElement;
                }
                return "/" + names.join("/");
            };
            
            // CSS 选择器生成函数
            window._generateCSSPath = function(element) {
                if (element.id)
                    return '#' + element.id;
                
                const path = [];
                while (element.parentElement) {
                    let selector = element.localName;
                    if (element.id) {
                        selector += '#' + element.id;
                        path.unshift(selector);
                        break;
                    } else {
                        let sibling = element;
                        let index = 1;
                        while (sibling = sibling.previousElementSibling) {
                            if (sibling.localName === selector) index++;
                        }
                        
                        if (element.className)
                            selector += '.' + element.className.split(' ').join('.');
                        
                        if (index > 1)
                            selector += ':nth-of-type(' + index + ')';
                        
                        path.unshift(selector);
                    }
                    element = element.parentElement;
                }
                return path.join(' > ');
            };
            
            let lastHovered = null;
            let hoverTimeout;
            
            document.addEventListener('mouseover', function(event) {
                if (hoverTimeout) clearTimeout(hoverTimeout);
                
                const target = event.target;
                if (target === lastHovered || target === document || target === document.documentElement) {
                    return;
                }
                lastHovered = target;
                
                // 防止频繁更新，200ms 延迟
                hoverTimeout = setTimeout(function() {
                    const text = (target.textContent || '').trim().substring(0, 100);
                    const ariaLabel = target.getAttribute('aria-label') || '';
                    const title = target.title || '';
                    const placeholder = target.placeholder || '';
                    
                    const elementInfo = {
                        tag: target.tagName.toLowerCase(),
                        id: target.id || null,
                        class: target.className || null,
                        text: text,
                        placeholder: placeholder,
                        title: title,
                        ariaLabel: ariaLabel,
                        type: target.type || null,
                        xpath: window._generateXPath(target),
                        css: window._generateCSSPath(target),
                        visible: target.offsetParent !== null
                    };
                    
                    window._hovered_element = elementInfo;
                }, 100);
            }, true);
            
            document.addEventListener('mouseout', function(event) {
                lastHovered = null;
                if (hoverTimeout) clearTimeout(hoverTimeout);
            }, true);
        })();
        """
        
        self.page().runJavaScript(js_code)

    def highlight_element(self, selector: str, color: str = "blue", width: int = 2) -> None:
        """
        在网页上高亮指定元素
        
        Args:
            selector: 元素选择器（CSS 或 XPath）
            color: 高亮颜色
            width: 边框宽度
        """
        js_code = f"""
        (function() {{
            let element;
            try {{
                element = document.querySelector('{selector}');
            }} catch {{
                const result = document.evaluate(
                    '{selector}',
                    document,
                    null,
                    XPathResult.FIRST_ORDERED_NODE_TYPE,
                    null
                );
                element = result.singleNodeValue;
            }}
            
            if (element) {{
                // 移除旧的高亮
                const oldHighlight = document.getElementById('rpa-highlight-box');
                if (oldHighlight) {{
                    oldHighlight.remove();
                }}
                
                // 添加新的高亮
                element.style.outline = '{width}px solid {color}';
                element.style.outlineOffset = '2px';
                element.style.boxShadow = '0 0 5px {color}';
                
                // 滚动到元素
                element.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
            }}
        }})();
        """
        
        self.page().runJavaScript(js_code)

    def setup_click_control(self, enabled: bool = False) -> None:
        """
        设置点击事件控制
        在浏览模式下，使用 JavaScript 处理超链接点击
        
        Args:
            enabled: 是否启用点击（True 为浏览模式，False 为选择模式）
        """
        if enabled:
            # 浏览模式：移除覆盖层，启用链接点击
            js_code = """
            (function() {
                // 移除覆盖层
                const overlay = document.getElementById('rpa-click-overlay');
                if (overlay) {
                    overlay.remove();
                }
                
                // 启用所有链接导航
                document.querySelectorAll('a').forEach(function(link) {
                    if (!link._rpa_enabled) {
                        link._rpa_enabled = true;
                        link.style.pointerEvents = 'auto';
                    }
                });
            })();
            """
        else:
            # 选择模式：添加覆盖层阻止点击
            js_code = """
            (function() {
                let overlay = document.getElementById('rpa-click-overlay');
                if (!overlay) {
                    overlay = document.createElement('div');
                    overlay.id = 'rpa-click-overlay';
                    overlay.style.cssText = `
                        position: fixed;
                        top: 0;
                        left: 0;
                        right: 0;
                        bottom: 0;
                        z-index: 999999;
                        background: transparent;
                        pointer-events: auto;
                        cursor: default;
                    `;
                    document.documentElement.appendChild(overlay);
                }
            })();
            """
        
        self.page().runJavaScript(js_code)

    def disable_clicks(self) -> None:
        """
        禁用点击导航（选择模式）
        """
        self.setup_click_control(enabled=False)

    def enable_clicks(self) -> None:
        """
        启用点击导航（浏览模式）
        """
        self.setup_click_control(enabled=True)

    def remove_highlight(self) -> None:
        """
        移除所有高亮
        """
        js_code = """
        (function() {
            document.querySelectorAll('*').forEach(el => {
                el.style.outline = '';
                el.style.outlineOffset = '';
                el.style.boxShadow = '';
            });
        })();
        """
        
        self.page().runJavaScript(js_code)

    def execute_script(self, code: str, callback: Optional[Callable[[Any], None]] = None) -> None:
        """
        执行 JavaScript 代码
        
        Args:
            code: JavaScript 代码
            callback: 回调函数，接收脚本执行结果
        """
        if callback:
            self.page().runJavaScript(code, callback)
        else:
            self.page().runJavaScript(code)

    def execute_script_async(self, code: str) -> 'asyncio.Future':
        """
        异步执行 JavaScript 代码
        
        Args:
            code: JavaScript 代码
            
        Returns:
            Future 对象
        """
        future = asyncio.Future()
        
        def callback(result):
            if not future.done():
                future.set_result(result)
        
        self.execute_script(code, callback)
        return future

    def close(self) -> None:
        """
        关闭网页视图，清理资源
        """
        # 移除高亮（检查页面是否可用）
        try:
            self.remove_highlight()
        except Exception:
            pass
        
        # 清理信号连接
        try:
            self._page.loadFinished.disconnect()
            self.titleChanged.disconnect()
            self.urlChanged.disconnect()
        except Exception:
            pass
        
        # 清空引用
        self._current_url = None
        self._current_title = None
        self._hover_callback = None

    def reload(self) -> None:
        """
        重新加载当前页面
        """
        QWebEngineView.reload(self)

    def go_back(self) -> None:
        """
        返回上一页
        """
        QWebEngineView.back(self)

    def go_forward(self) -> None:
        """
        前进到下一页
        """
        QWebEngineView.forward(self)
