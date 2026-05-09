import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from src.locator.scanner import PageScanner, SCAN_JS_TEMPLATE


def test_scanner_init():
    mock_page = MagicMock()
    scanner = PageScanner(mock_page)
    assert scanner.page is mock_page


def test_scan_js_template_structure():
    assert "querySelectorAll" in SCAN_JS_TEMPLATE
    assert "tagName" in SCAN_JS_TEMPLATE
    assert "getBoundingClientRect" in SCAN_JS_TEMPLATE
    assert "frames" in SCAN_JS_TEMPLATE


def test_extract_interactive_elements():
    elements = [
        {"tag": "button", "type": "submit", "id": "btn1", "name": "", "class": "btn", "text": "Submit", "xpath": "//button[@id='btn1']", "css": "#btn1", "bounding_box": {"x": 0, "y": 0, "w": 100, "h": 30}, "z_index": "auto", "visible": True, "enabled": True, "aria_label": None, "data_testid": None, "placeholder": None},
        {"tag": "input", "type": "text", "id": "", "name": "username", "class": "form-input", "text": "", "xpath": "//input[@name='username']", "css": "[name='username']", "bounding_box": {"x": 0, "y": 50, "w": 200, "h": 30}, "z_index": "auto", "visible": True, "enabled": True, "aria_label": None, "data_testid": None, "placeholder": "Enter username"},
    ]
    tags = ["button", "a", "input", "select", "textarea"]
    filtered = [e for e in elements if e["tag"] in tags]
    assert len(filtered) == 2


@pytest.mark.asyncio
async def test_scan_all_elements():
    mock_page = AsyncMock()
    mock_page.evaluate.return_value = [
        {
            "url": "http://example.com",
            "title": "Test Page",
            "frames": [
                {
                    "name": "main",
                    "elements": [
                        {"tag": "button", "type": "button", "id": "submit", "name": "", "class": "btn", "text": "Submit", "xpath": "//button[@id='submit']", "css": "#submit", "bounding_box": {"x": 0, "y": 0, "w": 100, "h": 30}, "z_index": "auto", "visible": True, "enabled": True, "aria_label": None, "data_testid": None, "placeholder": None},
                    ]
                }
            ]
        }
    ]
    scanner = PageScanner(mock_page)
    result = await scanner.scan_all_elements()
    assert len(result) == 1
    assert result[0]["tag"] == "button"
    assert result[0]["id"] == "submit"


@pytest.mark.asyncio
async def test_highlight_element():
    mock_page = AsyncMock()
    scanner = PageScanner(mock_page)
    await scanner.highlight_element({"css": "#btn"})
    mock_page.evaluate.assert_called()


@pytest.mark.asyncio
async def test_remove_highlight():
    mock_page = AsyncMock()
    scanner = PageScanner(mock_page)
    await scanner.remove_highlight({"css": "#btn"})
    mock_page.evaluate.assert_called()


@pytest.mark.asyncio
async def test_scan_handles_iframes():
    mock_page = AsyncMock()
    mock_page.evaluate.return_value = [
        {
            "url": "http://example.com",
            "title": "Page with iframe",
            "frames": [
                {"name": "main", "elements": []},
                {"name": "frame1", "elements": [
                    {"tag": "input", "type": "text", "id": "inner_input", "name": "", "class": "", "text": "", "xpath": "//input[@id='inner_input']", "css": "#inner_input", "bounding_box": {"x": 0, "y": 0, "w": 100, "h": 20}, "z_index": "auto", "visible": True, "enabled": True, "aria_label": None, "data_testid": None, "placeholder": None},
                ]}
            ]
        }
    ]
    scanner = PageScanner(mock_page)
    result = await scanner.scan_all_elements()
    assert len(result) == 1
    assert result[0]["id"] == "inner_input"


def test_relevant_tags():
    from src.locator.scanner import RELEVANT_TAGS
    assert "button" in RELEVANT_TAGS
    assert "input" in RELEVANT_TAGS
    assert "select" in RELEVANT_TAGS
    assert "textarea" in RELEVANT_TAGS
    assert "a" in RELEVANT_TAGS
