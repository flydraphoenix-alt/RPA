from src.actions.browser_actions import BrowserActions


def test_init_creates_config():
    ba = BrowserActions(config={"timeout": 5000})
    assert ba.config["timeout"] == 5000


def test_init_default_config():
    ba = BrowserActions()
    assert ba.config["timeout"] == 30000


def test_build_locator_css():
    ba = BrowserActions()
    locator_dict = {"strategy": "css", "value": "#submit_btn"}
    result = ba.build_locator_string(locator_dict)
    assert result == "#submit_btn"


def test_build_locator_xpath():
    ba = BrowserActions()
    locator_dict = {"strategy": "xpath", "value": "//button[@id='btn']"}
    result = ba.build_locator_string(locator_dict)
    assert result == "xpath=//button[@id='btn']"


def test_build_locator_text():
    ba = BrowserActions()
    locator_dict = {"strategy": "text", "value": "Submit"}
    result = ba.build_locator_string(locator_dict)
    assert result == "text=Submit"


def test_build_locator_role():
    ba = BrowserActions()
    locator_dict = {"strategy": "role", "value": "button[name='Submit']"}
    result = ba.build_locator_string(locator_dict)
    assert result == "role=button[name='Submit']"


def test_build_locator_with_name_strategy():
    ba = BrowserActions()
    locator_dict = {"strategy": "name", "value": "username"}
    result = ba.build_locator_string(locator_dict)
    assert result == "[name='username']"


def test_build_locator_id():
    ba = BrowserActions()
    locator_dict = {"strategy": "id", "value": "login-btn"}
    result = ba.build_locator_string(locator_dict)
    assert result == "#login-btn"


def test_build_locator_with_data_testid():
    ba = BrowserActions()
    locator_dict = {"strategy": "data-testid", "value": "submit"}
    result = ba.build_locator_string(locator_dict)
    assert result == "[data-testid='submit']"


def test_build_locator_aria_label():
    ba = BrowserActions()
    locator_dict = {"strategy": "aria-label", "value": "Close"}
    result = ba.build_locator_string(locator_dict)
    assert result == "[aria-label='Close']"
