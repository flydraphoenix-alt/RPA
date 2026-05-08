import pytest
from src.core.flow_parser import FlowParser, FlowParseError


def test_parse_file(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    assert flow.name == "测试采购流程"
    assert flow.description == "从Excel读取数据填入Web系统"


def test_parse_variables(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    assert "excel_path" in flow.variables
    assert flow.variables["excel_path"].type == "string"
    assert flow.variables["excel_path"].default == "./data/test.xlsx"
    assert "max_count" in flow.variables
    assert flow.variables["max_count"].type == "number"


def test_parse_steps(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    assert len(flow.steps) == 4
    assert flow.steps[0].id == "open_page"
    assert flow.steps[0].action == "browser.navigate"
    assert flow.steps[1].id == "read_data"
    assert flow.steps[1].action == "excel.read"


def test_parse_nested_steps(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    loop_step = flow.steps[2]
    assert loop_step.action == "flow.loop"
    assert len(loop_step.steps) == 1
    assert loop_step.steps[0].id == "fill_name"


def test_parse_step_params(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    nav_step = flow.steps[0]
    assert nav_step.params["url"] == "http://example.com"


def test_parse_step_output(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    read_step = flow.steps[1]
    assert read_step.output == {"data": "suppliers"}


def test_parse_step_retry(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    fill_step = flow.steps[2].steps[0]
    assert fill_step.retry == 2


def test_validate_unique_ids(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    errors = parser.validate(flow)
    assert len(errors) == 0


def test_validate_duplicate_ids():
    parser = FlowParser()
    yaml_str = """
name: test
steps:
  - id: dup
    action: browser.navigate
    params:
      url: http://a.com
  - id: dup
    action: browser.navigate
    params:
      url: http://b.com
"""
    flow = parser.parse_string(yaml_str)
    errors = parser.validate(flow)
    assert any("duplicate" in e.lower() for e in errors)


def test_validate_missing_required_fields():
    parser = FlowParser()
    yaml_str = """
name: test
steps:
  - action: browser.navigate
    params:
      url: http://a.com
"""
    flow = parser.parse_string(yaml_str)
    errors = parser.validate(flow)
    assert any("id" in e.lower() for e in errors)


def test_to_yaml_roundtrip(sample_flow_path):
    parser = FlowParser()
    flow = parser.parse_file(sample_flow_path)
    yaml_str = parser.to_yaml(flow)
    flow2 = parser.parse_string(yaml_str)
    assert flow2.name == flow.name
    assert len(flow2.steps) == len(flow.steps)


@pytest.fixture
def sample_flow_path():
    import os
    return os.path.join(os.path.dirname(__file__), "data", "sample_flow.yaml")
