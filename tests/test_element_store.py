import pytest
from src.locator.element_store import ElementStore


@pytest.fixture
def store(tmp_path):
    store_path = str(tmp_path / "elements")
    return ElementStore(store_path=store_path)


def test_save_and_load_element(store):
    store.save_element(
        site="oa_system",
        page="login",
        element_name="submit_btn",
        element_data={
            "strategy": "css",
            "value": "#submit",
            "description": "登录按钮"
        }
    )
    result = store.load_element("oa_system", "login", "submit_btn")
    assert result["strategy"] == "css"
    assert result["value"] == "#submit"


def test_list_elements_by_site(store):
    store.save_element("oa_system", "login", "btn1", {"strategy": "css", "value": "#btn1"})
    store.save_element("oa_system", "login", "btn2", {"strategy": "css", "value": "#btn2"})
    elements = store.list_elements("oa_system", "login")
    assert len(elements) == 2


def test_delete_element(store):
    store.save_element("oa_system", "login", "btn1", {"strategy": "css", "value": "#btn1"})
    store.delete_element("oa_system", "login", "btn1")
    result = store.load_element("oa_system", "login", "btn1")
    assert result is None


def test_export_to_yaml_step(store):
    store.save_element("oa_system", "login", "submit_btn", {
        "strategy": "css",
        "value": "#submit",
        "frame": None,
        "description": "登录按钮"
    })
    yaml_str = store.export_to_yaml_step(
        site="oa_system",
        page="login",
        element_name="submit_btn",
        action="browser.click"
    )
    assert "#submit" in yaml_str
    assert "browser.click" in yaml_str