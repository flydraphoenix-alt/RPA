from typing import Optional
from playwright.async_api import Page


RELEVANT_TAGS = {"button", "a", "input", "select", "textarea", "form", "table"}

HIGHLIGHT_STYLE = """
    border: 3px solid red !important;
    outline: 3px solid red !important;
    background-color: rgba(255, 0, 0, 0.1) !important;
"""

SCAN_JS_TEMPLATE = """
() => {
    const relevantTags = ['button', 'a', 'input', 'select', 'textarea', 'form', 'table', 'option', 'span', 'div', 'label', 'li', 'td', 'th', 'tr'];
    const results = [];

    function scanFrame(frameName) {
        const elements = [];
        const allElements = document.querySelectorAll('*');
        for (let el of allElements) {
            const tag = el.tagName.toLowerCase();
            if (!relevantTags.includes(tag)) continue;
            const rect = el.getBoundingClientRect();
            const style = window.getComputedStyle(el);
            if (rect.width === 0 && rect.height === 0) continue;
            if (style.display === 'none' || style.visibility === 'hidden') continue;

            let xpath = '';
            if (el.id) {
                xpath = `//${tag}[@id='${el.id}']`;
            } else if (el.className && typeof el.className === 'string') {
                const classes = el.className.trim().split(/\\s+/).join('.');
                xpath = `//${tag}[contains(@class, '${classes}')]`;
            } else {
                const parent = el.parentElement;
                const siblings = parent ? parent.querySelectorAll(tag) : [];
                const index = Array.from(siblings).indexOf(el) + 1;
                xpath = `//${tag}[${index}]`;
            }

            let css = '';
            if (el.id) {
                css = `#${el.id}`;
            } else if (el.name) {
                css = `[name='${el.name}']`;
            } else if (el.className && typeof el.className === 'string') {
                const classes = el.className.trim().split(/\\s+/).join('.');
                css = `${tag}.${classes}`;
            } else {
                css = `${tag}`;
            }

            elements.push({
                tag: tag,
                type: el.type || '',
                id: el.id || '',
                name: el.name || '',
                class: el.className || '',
                placeholder: el.placeholder || '',
                text: (el.textContent || '').trim().substring(0, 100),
                xpath: xpath,
                css: css,
                bounding_box: {
                    x: rect.x,
                    y: rect.y,
                    w: rect.width,
                    h: rect.height
                },
                z_index: style.zIndex || 'auto',
                visible: style.visibility !== 'hidden',
                enabled: !el.disabled,
                aria_label: el.getAttribute('aria-label') || '',
                data_testid: el.getAttribute('data-testid') || '',
                frame_name: frameName,
            });
        }
        return elements;
    }

    function scanDocument(doc, frameName) {
        const elements = [];

        function scanNode(node) {
            if (node.nodeType !== 1) return;
            const tag = node.tagName.toLowerCase();
            if (!relevantTags.includes(tag)) {
                for (let child of node.children) scanNode(child);
                return;
            }
            const style = window.getComputedStyle(node);
            const rect = node.getBoundingClientRect();
            if (style.display === 'none' || style.visibility === 'hidden') return;

            let xpath = '';
            if (node.id) {
                xpath = `//${tag}[@id='${node.id}']`;
            } else {
                xpath = `${tag}`;
            }

            let css = '';
            if (node.id) {
                css = `#${node.id}`;
            } else {
                css = `${tag}`;
            }

            elements.push({
                tag: tag,
                type: node.type || '',
                id: node.id || '',
                name: node.name || '',
                class: typeof node.className === 'string' ? node.className : '',
                placeholder: node.placeholder || '',
                text: (node.textContent || '').trim().substring(0, 100),
                xpath: xpath,
                css: css,
                bounding_box: {
                    x: rect.x,
                    y: rect.y,
                    w: rect.width,
                    h: rect.height
                },
                z_index: style.zIndex || 'auto',
                visible: style.visibility !== 'hidden',
                enabled: !node.disabled,
                aria_label: node.getAttribute('aria-label') || '',
                data_testid: node.getAttribute('data-testid') || '',
                frame_name: frameName,
            });
        }

        for (let child of doc.children || doc.childNodes) {
            scanNode(child);
        }
        return elements;
    }

    const mainElements = {
        url: window.location.href,
        title: document.title,
        frames: [{ name: 'main', elements: scanDocument(document, 'main') }]
    };

    results.push(mainElements);

    for (let frame of document.querySelectorAll('iframe')) {
        try {
            const frameDoc = frame.contentDocument || frame.contentWindow?.document;
            if (frameDoc) {
                const frameName = frame.name || frame.id || frame.src || 'unknown';
                results.push({
                    url: frame.src || window.location.href,
                    title: frameDoc.title || '',
                    frames: [{ name: frameName, elements: scanDocument(frameDoc, frameName) }]
                });
            }
        } catch (e) {
            // Cross-origin iframe access denied
        }
    }

    return results;
}
"""

HIGHLIGHT_JS = """
(element, css, duration) => {
    let el;
    try {
        el = document.querySelector(css);
    } catch (e) {
        if (element.xpath && element.xpath.startsWith('//')) {
            try {
                el = document.evaluate(element.xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
            } catch (e2) {}
        }
    }
    if (!el) return false;
    const origOutline = el.style.outline;
    const origBg = el.style.backgroundColor;
    el.style.outline = '3px solid red';
    el.style.backgroundColor = 'rgba(255, 0, 0, 0.2)';
    setTimeout(() => {
        el.style.outline = origOutline;
        el.style.backgroundColor = origBg;
    }, duration);
    return true;
}
"""

REMOVE_HIGHLIGHT_JS = """
(element, css) => {
    let el;
    try { el = document.querySelector(css); } catch (e) {}
    if (!el) {
        try {
            el = document.evaluate(element.xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
        } catch (e2) {}
    }
    if (!el) return false;
    el.style.outline = '';
    el.style.backgroundColor = '';
    return true;
}
"""


class PageScanner:
    def __init__(self, page: Page):
        self.page = page
        self._current_scan = []

    async def scan_all_elements(self) -> list[dict]:
        results = await self.page.evaluate(SCAN_JS_TEMPLATE)
        all_elements = []
        for result in results:
            for frame in result.get("frames", []):
                frame_name = frame.get("name", "main")
                for elem in frame.get("elements", []):
                    elem["frame_name"] = frame_name
                    if elem.get("tag") in RELEVANT_TAGS:
                        all_elements.append(elem)
        self._current_scan = all_elements
        return all_elements

    async def highlight_element(self, locator: dict, duration: int = 3000) -> bool:
        value = locator.get("css", locator.get("value", ""))
        try:
            return await self.page.evaluate(HIGHLIGHT_JS, locator, value, duration)
        except Exception:
            return False

    async def remove_highlight(self, locator: dict) -> bool:
        value = locator.get("css", locator.get("value", ""))
        try:
            return await self.page.evaluate(REMOVE_HIGHLIGHT_JS, locator, value)
        except Exception:
            return False

    async def get_element_z_index(self, locator: dict) -> int:
        value = locator.get("css", locator.get("value", ""))
        z = await self.page.evaluate(
            """(css) => {
                const el = document.querySelector(css);
                if (!el) return 0;
                const style = window.getComputedStyle(el);
                return parseInt(style.zIndex) || 0;
            }""",
            value
        )
        return z

    async def check_element_visible(self, locator: dict) -> dict:
        value = locator.get("css", locator.get("value", ""))
        result = await self.page.evaluate(
            """(css) => {
                const el = document.querySelector(css);
                if (!el) return {visible: false, obscured: false, obscured_by: [], z_index: 0};
                const rect = el.getBoundingClientRect();
                const style = window.getComputedStyle(el);
                const zIndex = parseInt(style.zIndex) || 0;
                if (style.display === 'none' || style.visibility === 'hidden') {
                    return {visible: false, obscured: false, obscured_by: [], z_index: 0};
                }
                const centerX = rect.x + rect.width / 2;
                const centerY = rect.y + rect.height / 2;
                const topElement = document.elementFromPoint(centerX, centerY);
                const obscured = topElement !== el && !el.contains(topElement);
                const obscuredBy = [];
                if (obscured && topElement) {
                    obscuredBy.push(topElement.tagName.toLowerCase());
                }
                return {
                    visible: true,
                    obscured: obscured,
                    obscured_by: obscuredBy,
                    z_index: zIndex
                };
            }""",
            value
        )
        return result

    def get_current_scan(self) -> list[dict]:
        return self._current_scan
