import pytest
from unittest.mock import MagicMock
from src.core.step_runner import StepRunner, StepResult
from src.core.variable_manager import VariableManager
from src.core.error_handler import ErrorHandler
from src.models.step import Step


@pytest.fixture
def step_runner():
    browser_actions = MagicMock()
    excel_actions = MagicMock()
    system_actions = MagicMock()
    variable_manager = VariableManager()
    error_handler = ErrorHandler()
    return StepRunner(
        browser_actions=browser_actions,
        excel_actions=excel_actions,
        system_actions=system_actions,
        variable_manager=variable_manager,
        error_handler=error_handler,
    )


def test_route_browser_action(step_runner):
    step = Step(id="s1", action="browser.click", params={"locator": {"strategy": "css", "value": "#btn"}})
    route = step_runner._route_action(step)
    assert route == "browser"


def test_route_excel_action(step_runner):
    step = Step(id="s2", action="excel.read", params={"path": "test.xlsx"})
    route = step_runner._route_action(step)
    assert route == "excel"


def test_route_system_action(step_runner):
    step = Step(id="s3", action="system.wait", params={"milliseconds": 1000})
    route = step_runner._route_action(step)
    assert route == "system"


def test_route_flow_action(step_runner):
    step = Step(id="s4", action="flow.if", params={"condition": "true"})
    route = step_runner._route_action(step)
    assert route == "flow"


def test_route_unknown_action(step_runner):
    step = Step(id="s5", action="unknown.action", params={})
    route = step_runner._route_action(step)
    assert route is None


def test_resolve_params_with_variable(step_runner):
    step_runner.variable_manager.set_variable("url", "http://example.com")
    params = {"url": "${url}"}
    resolved = step_runner._resolve_params(params)
    assert resolved["url"] == "http://example.com"


def test_resolve_params_nested_dict(step_runner):
    step_runner.variable_manager.set_variable("name", "test")
    params = {"locator": {"strategy": "css", "value": "${name}"}}
    resolved = step_runner._resolve_params(params)
    assert resolved["locator"]["value"] == "test"


def test_resolve_params_no_variables():
    vm = VariableManager()
    eh = ErrorHandler()
    runner = StepRunner(
        browser_actions=MagicMock(),
        excel_actions=MagicMock(),
        system_actions=MagicMock(),
        variable_manager=vm,
        error_handler=eh,
    )
    params = {"key": "static_value"}
    resolved = runner._resolve_params(params)
    assert resolved["key"] == "static_value"