from src.locator.selector_builder import SelectorBuilder


def test_recommend_by_id():
    builder = SelectorBuilder()
    element = {"tag": "input", "id": "username", "name": "user", "class": "form-input", "text": "", "xpath": "//input[@id='username']", "css": "#username"}
    result = builder.recommend_selector(element)
    assert result[0]["strategy"] == "id"
    assert result[0]["value"] == "username"
    assert result[0]["confidence"] == "high"


def test_recommend_by_testid_when_no_id():
    builder = SelectorBuilder()
    element = {"tag": "button", "id": "", "data_testid": "submit-btn", "name": "", "class": "btn", "text": "Submit"}
    result = builder.recommend_selector(element)
    assert result[0]["strategy"] == "data-testid"


def test_recommend_by_name():
    builder = SelectorBuilder()
    element = {"tag": "input", "id": "", "data_testid": "", "name": "email", "class": "form-input", "text": ""}
    result = builder.recommend_selector(element)
    assert result[0]["strategy"] == "name"


def test_recommend_by_text_when_button():
    builder = SelectorBuilder()
    element = {"tag": "button", "id": "", "data_testid": "", "name": "", "class": "btn", "text": "Login"}
    result = builder.recommend_selector(element)
    assert any(r["strategy"] == "text" for r in result)


def test_recommend_falls_back_to_css():
    builder = SelectorBuilder()
    element = {"tag": "div", "id": "", "data_testid": "", "name": "", "class": "container wrapper", "text": ""}
    result = builder.recommend_selector(element)
    assert result[-1]["strategy"] == "css"


def test_build_playwright_locator():
    builder = SelectorBuilder()
    locator = builder.build_playwright_locator({"strategy": "css", "value": "#btn"})
    assert locator == "#btn"

    locator = builder.build_playwright_locator({"strategy": "xpath", "value": "//button"})
    assert locator == "xpath=//button"

    locator = builder.build_playwright_locator({"strategy": "text", "value": "Submit"})
    assert locator == "text=Submit"