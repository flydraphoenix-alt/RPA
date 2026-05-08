from src.models.variable import Variable


def test_variable_creation_with_defaults():
    var = Variable(name="test_var", type="string")
    assert var.name == "test_var"
    assert var.type == "string"
    assert var.default is None


def test_variable_creation_with_value():
    var = Variable(name="count", type="number", default=10)
    assert var.default == 10


def test_variable_string_type():
    var = Variable(name="path", type="string", default="./data/file.xlsx")
    assert var.type == "string"


def test_variable_boolean_type():
    var = Variable(name="flag", type="boolean", default=True)
    assert var.type == "boolean"
    assert var.default is True


def test_variable_list_type():
    var = Variable(name="items", type="list", default=["a", "b"])
    assert var.type == "list"
    assert var.default == ["a", "b"]


from src.models.locator import Locator


def test_locator_css_strategy():
    loc = Locator(strategy="css", value="#submit_btn")
    assert loc.strategy == "css"
    assert loc.value == "#submit_btn"
    assert loc.frame is None
    assert loc.index == 0


def test_locator_with_frame_and_z_index():
    loc = Locator(strategy="xpath", value="//button", frame="mainFrame", index=1, z_index=10)
    assert loc.frame == "mainFrame"
    assert loc.z_index == 10


def test_locator_all_strategies():
    strategies = ["css", "xpath", "text", "role", "id", "name", "data-testid", "aria-label"]
    for s in strategies:
        loc = Locator(strategy=s, value="test")
        assert loc.strategy == s


from src.models.step import Step


def test_step_basic():
    step = Step(id="click_btn", action="browser.click", params={"locator": {"strategy": "css", "value": "#btn"}})
    assert step.id == "click_btn"
    assert step.action == "browser.click"
    assert step.retry == 0


def test_step_with_output():
    step = Step(id="read_data", action="excel.read", params={}, output={"data": "result"})
    assert step.output == {"data": "result"}


def test_step_with_retry():
    step = Step(id="click_btn", action="browser.click", params={}, retry=3, retry_interval=2000)
    assert step.retry == 3
    assert step.retry_interval == 2000


def test_step_nested_steps():
    inner = Step(id="inner_click", action="browser.click", params={})
    outer = Step(id="loop", action="flow.loop", params={"items": "${data}"}, steps=[inner])
    assert len(outer.steps) == 1
    assert outer.steps[0].id == "inner_click"


from src.models.flow import FlowDefinition
from src.models.step import Step
from src.models.variable import Variable


def test_flow_definition_basic():
    flow = FlowDefinition(name="test_flow")
    assert flow.name == "test_flow"
    assert flow.description == ""
    assert flow.variables == {}
    assert flow.steps == []


def test_flow_definition_with_steps():
    step = Step(id="s1", action="browser.navigate", params={"url": "http://example.com"})
    flow = FlowDefinition(name="test", steps=[step])
    assert len(flow.steps) == 1
    assert flow.steps[0].id == "s1"


def test_flow_definition_with_variables():
    var = Variable(name="url", type="string", default="http://example.com")
    flow = FlowDefinition(name="test", variables={"url": var})
    assert "url" in flow.variables
    assert flow.variables["url"].default == "http://example.com"