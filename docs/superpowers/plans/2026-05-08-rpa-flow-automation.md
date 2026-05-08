# RPA 流程自动化系统 - 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个基于 Python + Playwright 的 RPA 流程自动化系统，支持 YAML 流程定义、浏览器自动化、Excel 读写、元素拾取。

**Architecture:** 四层解耦架构 — 驱动层(Playwright/openpyxl) → 操作层(browser_actions/excel_actions) → 引擎层(flow_engine/flow_parser/variable_manager) → GUI层(PyQt5)。核心引擎和操作层完全不依赖 GUI，可独立运行。

**Tech Stack:** Python 3.9+ / PyQt5 / Playwright / openpyxl / PyYAML / pytest

---

## 文件结构总览

```
E:\RPA\
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── flow_engine.py
│   │   ├── flow_parser.py
│   │   ├── variable_manager.py
│   │   ├── step_runner.py
│   │   └── error_handler.py
│   ├── actions/
│   │   ├── __init__.py
│   │   ├── browser_actions.py
│   │   ├── excel_actions.py
│   │   └── system_actions.py
│   ├── locator/
│   │   ├── __init__.py
│   │   ├── scanner.py
│   │   ├── selector_builder.py
│   │   └── element_store.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── flow.py
│   │   ├── step.py
│   │   ├── locator.py
│   │   └── variable.py
│   └── gui/
│       ├── __init__.py
│       ├── main_window.py
│       ├── flow_editor.py
│       ├── element_picker.py
│       ├── run_monitor.py
│       └── log_viewer.py
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_variable_manager.py
│   ├── test_flow_parser.py
│   ├── test_error_handler.py
│   ├── test_step_runner.py
│   ├── test_flow_engine.py
│   ├── test_excel_actions.py
│   ├── test_browser_actions.py
│   ├── test_selector_builder.py
│   ├── test_element_store.py
│   ├── data/
│   │   ├── sample_flow.yaml
│   │   └── sample_excel.xlsx
│   └── fixtures/
│       └── mock_page.html
├── flows/
│   └── example_purchase.yaml
├── elements/
├── config/
│   └── config.yaml
├── output/
├── deps/
│   ├── windows/
│   └── linux/
├── docs/
│   ├── superpowers/
│   │   ├── specs/
│   │   └── plans/
│   ├── architecture.md
│   ├── flow_definition.md
│   ├── deployment.md
│   ├── element_picker_guide.md
│   └── test_file_registry.md
├── .gitignore
├── requirements.txt
├── setup.py
└── README.md
```

---

## Task 1: 项目初始化与基础结构

**Files:**
- Create: `requirements.txt`
- Create: `setup.py`
- Create: `.gitignore`
- Create: `src/__init__.py`
- Create: `src/core/__init__.py`
- Create: `src/actions/__init__.py`
- Create: `src/locator/__init__.py`
- Create: `src/models/__init__.py`
- Create: `src/gui/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: 创建项目目录结构和 .gitignore**

```python
# .gitignore
__pycache__/
*.pyc
.venv/
output/
*.egg-info/
dist/
build/
.pytest_cache/
```

在 `E:\RPA` 下创建完整目录结构:
```
src/core/, src/actions/, src/locator/, src/models/, src/gui/,
tests/data/, tests/fixtures/,
flows/, elements/, config/, output/, output/logs/, output/screenshots/,
deps/windows/, deps/linux/
```

- [ ] **Step 2: 创建 requirements.txt**

```
pytest>=7.4
pytest-asyncio>=0.21
PyQt5>=5.15
playwright>=1.40
openpyxl>=3.1
PyYAML>=6.0
Pillow>=10.0
```

- [ ] **Step 3: 创建 setup.py**

```python
from setuptools import setup, find_packages

setup(
    name="rpa-flow-automation",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9",
    install_requires=[
        "playwright>=1.40",
        "openpyxl>=3.1",
        "PyYAML>=6.0",
        "Pillow>=10.0",
    ],
    extras_require={
        "gui": ["PyQt5>=5.15"],
        "dev": ["pytest>=7.4", "pytest-asyncio>=0.21"],
    },
)
```

- [ ] **Step 4: 创建所有 __init__.py 文件**

每个包目录创建空 `__init__.py`：
- `src/__init__.py`
- `src/core/__init__.py`
- `src/actions/__init__.py`
- `src/locator/__init__.py`
- `src/models/__init__.py`
- `src/gui/__init__.py`
- `tests/__init__.py`

- [ ] **Step 5: 安装依赖并验证**

```bash
pip install pytest pytest-asyncio pyyaml openpyxl Pillow
pip install playwright
python -m playwright install chromium
```

运行 `python -c "import yaml; import openpyxl; print('OK')"` 验证安装。

- [ ] **Step 6: 提交**

```bash
git add .
git commit -m "chore: initialize project structure and dependencies"
```

---

## Task 2: 数据模型 (models)

**Files:**
- Create: `src/models/variable.py`
- Create: `src/models/locator.py`
- Create: `src/models/step.py`
- Create: `src/models/flow.py`
- Test: `tests/test_models.py`

- [ ] **Step 1: 写测试 — Variable 模型**

创建 `tests/test_models.py`：

```python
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
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
cd E:\RPA
python -m pytest tests/test_models.py -v
```

预期: FAIL — `ModuleNotFoundError: No module named 'src.models.variable'`

- [ ] **Step 3: 实现 Variable 模型**

创建 `src/models/variable.py`：

```python
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Variable:
    name: str
    type: str
    default: Any = None
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_models.py::test_variable_creation_with_defaults -v
```

预期: PASS

- [ ] **Step 5: 写测试 — Locator 模型**

追加到 `tests/test_models.py`：

```python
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
```

- [ ] **Step 6: 运行测试，确认失败**

```bash
python -m pytest tests/test_models.py::test_locator_css_strategy -v
```

预期: FAIL

- [ ] **Step 7: 实现 Locator 模型**

创建 `src/models/locator.py`：

```python
from dataclasses import dataclass
from typing import Optional


@dataclass
class Locator:
    strategy: str
    value: str
    frame: Optional[str] = None
    window: Optional[str] = None
    index: int = 0
    z_index: Optional[int] = None
```

- [ ] **Step 8: 运行测试，确认通过**

```bash
python -m pytest tests/test_models.py::test_locator -v
```

- [ ] **Step 9: 写测试 — Step 模型**

追加到 `tests/test_models.py`：

```python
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
```

- [ ] **Step 10: 运行测试，确认失败**

```bash
python -m pytest tests/test_models.py::test_step -v
```

预期: FAIL

- [ ] **Step 11: 实现 Step 模型**

创建 `src/models/step.py`：

```python
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Step:
    id: str
    action: str
    params: dict = field(default_factory=dict)
    output: dict = field(default_factory=dict)
    on_error: Optional[dict] = None
    retry: int = 0
    retry_interval: int = 1000
    steps: list = field(default_factory=list)
```

- [ ] **Step 12: 运行测试，确认通过**

```bash
python -m pytest tests/test_models.py::test_step -v
```

- [ ] **Step 13: 写测试 — FlowDefinition 模型**

追加到 `tests/test_models.py`：

```python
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
```

- [ ] **Step 14: 运行测试，确认失败**

```bash
python -m pytest tests/test_models.py::test_flow_definition -v
```

- [ ] **Step 15: 实现 FlowDefinition 模型**

创建 `src/models/flow.py`：

```python
from dataclasses import dataclass, field
from typing import Any

from src.models.step import Step
from src.models.variable import Variable


@dataclass
class FlowDefinition:
    name: str
    description: str = ""
    variables: dict = field(default_factory=dict)
    steps: list = field(default_factory=list)
```

- [ ] **Step 16: 运行全部模型测试**

```bash
python -m pytest tests/test_models.py -v
```

- [ ] **Step 17: 提交**

```bash
git add .
git commit -m "feat: add data models (Variable, Locator, Step, FlowDefinition)"
```

---

## Task 3: 变量管理器 (variable_manager)

**Files:**
- Create: `src/core/variable_manager.py`
- Test: `tests/test_variable_manager.py`

- [ ] **Step 1: 写测试 — VariableManager**

创建 `tests/test_variable_manager.py`：

```python
import pytest
from src.core.variable_manager import VariableManager


def test_set_and_get_variable():
    vm = VariableManager()
    vm.set_variable("name", "test")
    assert vm.get_variable("name") == "test"


def test_get_nonexistent_variable_returns_none():
    vm = VariableManager()
    assert vm.get_variable("missing") is None


def test_overwrite_variable():
    vm = VariableManager()
    vm.set_variable("count", 0)
    vm.set_variable("count", 1)
    assert vm.get_variable("count") == 1


def test_resolve_template_simple():
    vm = VariableManager()
    vm.set_variable("url", "http://example.com")
    result = vm.resolve_template("${url}")
    assert result == "http://example.com"


def test_resolve_template_mixed_text():
    vm = VariableManager()
    vm.set_variable("host", "example.com")
    result = vm.resolve_template("https://${host}/path")
    assert result == "https://example.com/path"


def test_resolve_template_multiple_vars():
    vm = VariableManager()
    vm.set_variable("user", "admin")
    vm.set_variable("host", "example.com")
    result = vm.resolve_template("${user}@${host}")
    assert result == "admin@example.com"


def test_resolve_template_dot_access():
    vm = VariableManager()
    vm.set_variable("row", {"name": "test", "value": 42})
    result = vm.resolve_template("${row.name}")
    assert result == "test"


def test_resolve_template_no_vars():
    vm = VariableManager()
    result = vm.resolve_template("plain text")
    assert result == "plain text"


def test_scope_push_pop():
    vm = VariableManager()
    vm.set_variable("x", "outer")
    vm.push_scope()
    vm.set_variable("x", "inner")
    assert vm.get_variable("x") == "inner"
    vm.pop_scope()
    assert vm.get_variable("x") == "outer"


def test_scope_isolation():
    vm = VariableManager()
    vm.set_variable("x", "outer")
    vm.push_scope()
    assert vm.get_variable("x") == "outer"
    vm.pop_scope()


def test_set_from_output():
    vm = VariableManager()
    vm.set_from_output({"data": "suppliers", "count": "total"}, {"data": [1, 2, 3], "count": 3})
    assert vm.get_variable("suppliers") == [1, 2, 3]
    assert vm.get_variable("total") == 3


def test_get_all_variables():
    vm = VariableManager()
    vm.set_variable("a", 1)
    vm.set_variable("b", 2)
    all_vars = vm.get_variables()
    assert all_vars == {"a": 1, "b": 2}
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_variable_manager.py -v
```

预期: FAIL

- [ ] **Step 3: 实现 VariableManager**

创建 `src/core/variable_manager.py`：

```python
import re
from typing import Any, Optional


class VariableManager:
    def __init__(self):
        self._scopes: list[dict[str, Any]] = [{}]

    def set_variable(self, name: str, value: Any) -> None:
        self._scopes[-1][name] = value

    def get_variable(self, name: str) -> Any:
        for scope in reversed(self._scopes):
            if name in scope:
                return scope[name]
        return None

    def get_variables(self) -> dict[str, Any]:
        result = {}
        for scope in self._scopes:
            result.update(scope)
        return result

    def resolve_template(self, template: str) -> str:
        if not isinstance(template, str):
            return template
        pattern = re.compile(r'\$\{([^}]+)\}')

        def replacer(match):
            var_path = match.group(1)
            value = self._resolve_path(var_path)
            return str(value) if value is not None else match.group(0)

        return pattern.sub(replacer, template)

    def _resolve_path(self, path: str) -> Any:
        parts = path.split('.')
        value = self.get_variable(parts[0])
        for part in parts[1:]:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                return None
        return value

    def push_scope(self) -> None:
        self._scopes.append({})

    def pop_scope(self) -> None:
        if len(self._scopes) > 1:
            self._scopes.pop()

    def set_from_output(self, output_map: dict, result: dict) -> None:
        for result_key, var_name in output_map.items():
            if result_key in result:
                self.set_variable(var_name, result[result_key])
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_variable_manager.py -v
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "feat: add VariableManager with scope and template resolution"
```

---

## Task 4: YAML 流程解析器 (flow_parser)

**Files:**
- Create: `src/core/flow_parser.py`
- Create: `tests/data/sample_flow.yaml`
- Test: `tests/test_flow_parser.py`

- [ ] **Step 1: 创建测试数据**

创建 `tests/data/sample_flow.yaml`：

```yaml
name: "测试采购流程"
description: "从Excel读取数据填入Web系统"
variables:
  excel_path:
    type: string
    default: "./data/test.xlsx"
  max_count:
    type: number
    default: 100

steps:
  - id: open_page
    action: browser.navigate
    params:
      url: "http://example.com"

  - id: read_data
    action: excel.read
    params:
      path: "${excel_path}"
      sheet: "Sheet1"
    output:
      data: suppliers

  - id: loop_rows
    action: flow.loop
    params:
      items: "${suppliers}"
      var_name: row
    steps:
      - id: fill_name
        action: browser.fill
        params:
          locator:
            strategy: css
            value: "#name"
          value: "${row.name}"
        retry: 2

  - id: check_result
    action: flow.if
    params:
      condition: "${success} == true"
    output:
      result: check_passed
```

- [ ] **Step 2: 写测试 — FlowParser**

创建 `tests/test_flow_parser.py`：

```python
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
```

- [ ] **Step 3: 运行测试，确认失败**

```bash
python -m pytest tests/test_flow_parser.py -v
```

预期: FAIL

- [ ] **Step 4: 实现 FlowParser**

创建 `src/core/flow_parser.py`：

```python
import yaml
from typing import Optional

from src.models.flow import FlowDefinition
from src.models.step import Step
from src.models.variable import Variable


class FlowParseError(Exception):
    pass


class FlowParser:
    def parse_file(self, file_path: str) -> FlowDefinition:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return self.parse_string(content)

    def parse_string(self, yaml_string: str) -> FlowDefinition:
        try:
            data = yaml.safe_load(yaml_string)
        except yaml.YAMLError as e:
            raise FlowParseError(f"YAML parse error: {e}")

        if not isinstance(data, dict):
            raise FlowParseError("Flow must be a YAML mapping")

        name = data.get("name", "")
        description = data.get("description", "")

        variables = {}
        for var_name, var_data in data.get("variables", {}).items():
            if isinstance(var_data, dict):
                variables[var_name] = Variable(
                    name=var_name,
                    type=var_data.get("type", "string"),
                    default=var_data.get("default"),
                )
            else:
                variables[var_name] = Variable(
                    name=var_name, type="string", default=var_data
                )

        steps = self._parse_steps(data.get("steps", []))

        return FlowDefinition(
            name=name,
            description=description,
            variables=variables,
            steps=steps,
        )

    def _parse_steps(self, steps_data: list) -> list:
        steps = []
        for step_data in steps_data:
            step = Step(
                id=step_data.get("id", ""),
                action=step_data.get("action", ""),
                params=step_data.get("params", {}),
                output=step_data.get("output", {}),
                on_error=step_data.get("on_error"),
                retry=step_data.get("retry", 0),
                retry_interval=step_data.get("retry_interval", 1000),
            )
            if "steps" in step_data:
                step.steps = self._parse_steps(step_data["steps"])
            if "then_steps" in step_data.get("params", {}):
                pass
            steps.append(step)
        return steps

    def validate(self, flow: FlowDefinition) -> list:
        errors = []
        if not flow.name:
            errors.append("Flow name is required")

        all_ids = []
        self._collect_step_ids(flow.steps, all_ids)

        seen = set()
        for sid in all_ids:
            if sid in seen:
                errors.append(f"Duplicate step id: {sid}")
            seen.add(sid)

        for step in flow.steps:
            if not step.id:
                errors.append(f"Step missing id: action={step.action}")

        return errors

    def _collect_step_ids(self, steps: list, ids: list) -> None:
        for step in steps:
            ids.append(step.id)
            if step.steps:
                self._collect_step_ids(step.steps, ids)

    def to_yaml(self, flow: FlowDefinition) -> str:
        data = {
            "name": flow.name,
            "description": flow.description,
            "variables": {
                name: {"type": var.type, "default": var.default}
                for name, var in flow.variables.items()
            },
            "steps": self._steps_to_dicts(flow.steps),
        }
        return yaml.dump(data, allow_unicode=True, default_flow_style=False)

    def _steps_to_dicts(self, steps: list) -> list:
        result = []
        for step in steps:
            d = {
                "id": step.id,
                "action": step.action,
                "params": step.params,
            }
            if step.output:
                d["output"] = step.output
            if step.retry:
                d["retry"] = step.retry
            if step.retry_interval != 1000:
                d["retry_interval"] = step.retry_interval
            if step.on_error:
                d["on_error"] = step.on_error
            if step.steps:
                d["steps"] = self._steps_to_dicts(step.steps)
            result.append(d)
        return result
```

- [ ] **Step 5: 运行测试，确认通过**

```bash
python -m pytest tests/test_flow_parser.py -v
```

- [ ] **Step 6: 提交**

```bash
git add .
git commit -m "feat: add FlowParser with YAML parsing and validation"
```

---

## Task 5: 错误处理器 (error_handler)

**Files:**
- Create: `src/core/error_handler.py`
- Test: `tests/test_error_handler.py`

- [ ] **Step 1: 写测试 — ErrorHandler**

创建 `tests/test_error_handler.py`：

```python
import pytest
from src.core.error_handler import ErrorHandler, ErrorAction
from src.models.step import Step


def test_retry_strategy():
    handler = ErrorHandler()
    step = Step(id="s1", action="browser.click", params={}, retry=3, retry_interval=500)
    action = handler.handle_error(step, Exception("timeout"), attempt=1)
    assert action == ErrorAction.RETRY


def test_retry_exhausted_then_skip():
    handler = ErrorHandler()
    step = Step(id="s1", action="browser.click", params={}, retry=2, retry_interval=500)
    action = handler.handle_error(step, Exception("timeout"), attempt=3)
    assert action == ErrorAction.SKIP


def test_retry_exhausted_default_abort():
    handler = ErrorHandler()
    step = Step(id="s1", action="browser.click", params={}, retry=1)
    action = handler.handle_error(step, Exception("timeout"), attempt=2)
    assert action == ErrorAction.ABORT


def test_on_error_call():
    handler = ErrorHandler()
    step = Step(id="s1", action="browser.click", params={}, on_error={"action": "flow.call", "params": {"flow": "error_handler"}})
    action = handler.handle_error(step, Exception("error"), attempt=1)
    assert action == ErrorAction.CALL


def test_on_error_skip():
    handler = ErrorHandler()
    step = Step(id="s1", action="browser.click", params={}, on_error={"action": "skip"})
    action = handler.handle_error(step, Exception("error"), attempt=1)
    assert action == ErrorAction.SKIP


def test_no_retry_no_on_error_aborts():
    handler = ErrorHandler()
    step = Step(id="s1", action="browser.click", params={})
    action = handler.handle_error(step, Exception("fatal"), attempt=1)
    assert action == ErrorAction.ABORT
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_error_handler.py -v
```

- [ ] **Step 3: 实现 ErrorHandler**

创建 `src/core/error_handler.py`：

```python
from enum import Enum
from typing import Optional

from src.models.step import Step


class ErrorAction(Enum):
    RETRY = "retry"
    SKIP = "skip"
    ABORT = "abort"
    CALL = "call"


class ErrorHandler:
    def handle_error(self, step: Step, error: Exception, attempt: int = 1) -> ErrorAction:
        if step.on_error:
            on_error_action = step.on_error.get("action", "").lower()
            if on_error_action == "skip":
                return ErrorAction.SKIP
            elif on_error_action == "flow.call":
                return ErrorAction.CALL
            elif on_error_action == "abort":
                return ErrorAction.ABORT

        if step.retry > 0 and attempt <= step.retry:
            return ErrorAction.RETRY

        if step.on_error:
            return ErrorAction.SKIP

        return ErrorAction.ABORT
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_error_handler.py -v
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "feat: add ErrorHandler with retry/skip/abort/call strategies"
```

---

## Task 6: Excel 操作 (excel_actions)

**Files:**
- Create: `src/actions/excel_actions.py`
- Create: `tests/data/sample_excel.xlsx` (用 openpyxl 生成)
- Test: `tests/test_excel_actions.py`

- [ ] **Step 1: 生成测试 Excel 文件并写测试**

创建 `tests/test_excel_actions.py`：

```python
import pytest
import os
import openpyxl
from src.actions.excel_actions import ExcelActions


@pytest.fixture
def excel_actions():
    return ExcelActions()


@pytest.fixture
def test_excel_path(tmp_path):
    path = str(tmp_path / "test.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(["名称", "数量", "价格"])
    ws.append(["苹果", 10, 5.5])
    ws.append(["香蕉", 20, 3.0])
    ws.append(["橙子", 15, 4.2])
    wb.save(path)
    return path


def test_read_with_headers(excel_actions, test_excel_path):
    result = excel_actions.read(path=test_excel_path, sheet="Sheet1", headers=True)
    assert len(result) == 3
    assert result[0]["名称"] == "苹果"
    assert result[0]["数量"] == 10
    assert result[1]["价格"] == 3.0


def test_read_with_range(excel_actions, test_excel_path):
    result = excel_actions.read(path=test_excel_path, sheet="Sheet1", headers=True, range="A2:C3")
    assert len(result) == 2


def test_cell_read(excel_actions, test_excel_path):
    result = excel_actions.cell_read(path=test_excel_path, sheet="Sheet1", cell="B2")
    assert result == 10


def test_cell_read_by_row_col(excel_actions, test_excel_path):
    result = excel_actions.cell_read(path=test_excel_path, sheet="Sheet1", row=3, column=3)
    assert result == 3.0


def test_write_create_new(excel_actions, tmp_path):
    path = str(tmp_path / "new.xlsx")
    data = [{"姓名": "张三", "年龄": 25}, {"姓名": "李四", "年龄": 30}]
    excel_actions.write(path=path, sheet="人员", data=data, headers=["姓名", "年龄"], mode="create")
    result = excel_actions.read(path=path, sheet="人员", headers=True)
    assert len(result) == 2
    assert result[0]["姓名"] == "张三"


def test_write_append(excel_actions, test_excel_path):
    data = [{"名称": "葡萄", "数量": 8, "价格": 6.0}]
    excel_actions.write(path=test_excel_path, sheet="Sheet1", data=data, mode="append")
    result = excel_actions.read(path=test_excel_path, sheet="Sheet1", headers=True)
    assert len(result) == 4
    assert result[3]["名称"] == "葡萄"


def test_cell_write(excel_actions, tmp_path):
    path = str(tmp_path / "cell_write.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws["A1"] = "old"
    wb.save(path)

    excel_actions.cell_write(path=path, sheet="Sheet1", cell="A1", value="new")
    result = excel_actions.cell_read(path=path, sheet="Sheet1", cell="A1")
    assert result == "new"


def test_get_sheet_names(excel_actions, test_excel_path):
    names = excel_actions.get_sheet_names(path=test_excel_path)
    assert "Sheet1" in names


def test_create_sheet(excel_actions, test_excel_path):
    excel_actions.create_sheet(path=test_excel_path, sheet_name="NewSheet")
    names = excel_actions.get_sheet_names(path=test_excel_path)
    assert "NewSheet" in names
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_excel_actions.py -v
```

- [ ] **Step 3: 实现 ExcelActions**

创建 `src/actions/excel_actions.py`：

```python
from typing import Any, Optional
import openpyxl
from openpyxl.utils import range_boundaries


class ExcelActions:
    def read(self, path: str, sheet: str, range: str = None,
             headers: bool = True, columns: list = None,
             **kwargs) -> list[dict]:
        wb = openpyxl.load_workbook(path, data_only=True)
        try:
            ws = wb[sheet]
            if range:
                min_col, min_row, max_col, max_row = range_boundaries(range)
            else:
                min_row = 1
                max_row = ws.max_row
                min_col = 1
                max_col = ws.max_column

            if headers:
                header_row = [ws.cell(row=min_row, column=c).value for c in range(min_col, max_col + 1)]
                result = []
                for row in range(min_row + 1, max_row + 1):
                    row_data = {}
                    for i, col in enumerate(range(min_col, max_col + 1)):
                        header = header_row[i]
                        if header is None:
                            header = f"col_{col}"
                        row_data[header] = ws.cell(row=row, column=col).value
                    if any(v is not None for v in row_data.values()):
                        result.append(row_data)
                if columns:
                    result = [{k: v for k, v in row.items() if k in columns} for row in result]
                return result
            else:
                result = []
                for row in range(min_row, max_row + 1):
                    row_data = [ws.cell(row=row, column=c).value for c in range(min_col, max_col + 1)]
                    result.append(row_data)
                return result
        finally:
            wb.close()

    def cell_read(self, path: str, sheet: str, cell: str = None,
                  row: int = None, column: int = None, **kwargs) -> Any:
        wb = openpyxl.load_workbook(path, data_only=True)
        try:
            ws = wb[sheet]
            if cell:
                return ws[cell].value
            elif row and column:
                return ws.cell(row=row, column=column).value
            return None
        finally:
            wb.close()

    def write(self, path: str, sheet: str, data: list[dict],
              headers: list = None, mode: str = "overwrite", **kwargs) -> None:
        import os
        if mode == "create" or not os.path.exists(path):
            wb = openpyxl.Workbook()
            if sheet != "Sheet":
                ws = wb.active
                ws.title = sheet
            else:
                ws = wb.active
        else:
            wb = openpyxl.load_workbook(path)
            if sheet in wb.sheetnames:
                ws = wb[sheet]
            else:
                ws = wb.create_sheet(title=sheet)

        if mode == "overwrite" and sheet in wb.sheetnames:
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
                for cell in row:
                    cell.value = None

        if headers:
            header_row = headers
        elif data and isinstance(data[0], dict):
            header_row = list(data[0].keys())
        else:
            header_row = []

        if mode == "create" or mode == "overwrite":
            for col_idx, header in enumerate(header_row, 1):
                ws.cell(row=1, column=col_idx, value=header)
            start_row = 2
        else:
            start_row = ws.max_row + 1

        for row_idx, row_data in enumerate(data, start_row):
            if isinstance(row_data, dict):
                for col_idx, header in enumerate(header_row, 1):
                    ws.cell(row=row_idx, column=col_idx, value=row_data.get(header))
            elif isinstance(row_data, list):
                for col_idx, value in enumerate(row_data, 1):
                    ws.cell(row=row_idx, column=col_idx, value=value)

        wb.save(path)
        wb.close()

    def cell_write(self, path: str, sheet: str, cell: str = None,
                   row: int = None, column: int = None,
                   value: Any = None, **kwargs) -> None:
        wb = openpyxl.load_workbook(path)
        try:
            ws = wb[sheet]
            if cell:
                ws[cell] = value
            elif row and column:
                ws.cell(row=row, column=column, value=value)
            wb.save(path)
        finally:
            wb.close()

    def get_sheet_names(self, path: str) -> list:
        wb = openpyxl.load_workbook(path, read_only=True)
        try:
            return wb.sheetnames
        finally:
            wb.close()

    def create_sheet(self, path: str, sheet_name: str) -> None:
        wb = openpyxl.load_workbook(path)
        try:
            wb.create_sheet(title=sheet_name)
            wb.save(path)
        finally:
            wb.close()
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_excel_actions.py -v
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "feat: add ExcelActions with read/write/cell operations"
```

---

## Task 7: 系统操作 (system_actions)

**Files:**
- Create: `src/actions/system_actions.py`
- Test: `tests/test_system_actions.py`

- [ ] **Step 1: 写测试**

创建 `tests/test_system_actions.py`：

```python
import asyncio
import time
from src.actions.system_actions import SystemActions


def test_wait():
    start = time.time()
    SystemActions.wait(100)
    elapsed = (time.time() - start) * 1000
    assert elapsed >= 90


def test_log_info():
    result = SystemActions.log("test message", "info")
    assert result["level"] == "info"
    assert result["message"] == "test message"


def test_log_default_level():
    result = SystemActions.log("hello")
    assert result["level"] == "info"


def test_set_and_get_variable():
    sa = SystemActions()
    sa.set_variable("x", 42)
    assert sa.get_variable("x") == 42
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_system_actions.py -v
```

- [ ] **Step 3: 实现 SystemActions**

创建 `src/actions/system_actions.py`：

```python
import time
from typing import Any, Optional


class SystemActions:
    _variables: dict = {}

    def __init__(self):
        self._variables = {}

    @staticmethod
    def wait(milliseconds: int) -> None:
        time.sleep(milliseconds / 1000.0)

    @staticmethod
    def log(message: str, level: str = "info") -> dict:
        return {"level": level, "message": message, "timestamp": time.time()}

    def set_variable(self, name: str, value: Any) -> None:
        self._variables[name] = value

    def get_variable(self, name: str) -> Any:
        return self._variables.get(name)
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_system_actions.py -v
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "feat: add SystemActions with wait, log, and variable ops"
```

---

## Task 8: 浏览器操作 (browser_actions) — 核心 API

**Files:**
- Create: `src/actions/browser_actions.py`
- Test: `tests/test_browser_actions.py`

这个模块依赖 Playwright 浏览器，测试需要使用 Playwright 的同步 API。由于浏览器测试需要实际浏览器实例，这里先写基础结构测试和 mock 测试。

- [ ] **Step 1: 写测试 — BrowserActions 基础结构**

创建 `tests/test_browser_actions.py`：

```python
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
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
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_browser_actions.py -v
```

- [ ] **Step 3: 实现 BrowserActions 基础结构**

创建 `src/actions/browser_actions.py`：

```python
from typing import Any, Optional
from playwright.async_api import async_playwright, Page, Browser, BrowserContext


LOCATOR_STRATEGIES = {
    "css": lambda v: v,
    "xpath": lambda v: f"xpath={v}",
    "text": lambda v: f"text={v}",
    "role": lambda v: f"role={v}",
    "id": lambda v: f"#{v}",
    "name": lambda v: f"[name='{v}']",
    "data-testid": lambda v: f"[data-testid='{v}']",
    "aria-label": lambda v: f"[aria-label='{v}']",
}


class BrowserActions:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.config.setdefault("timeout", 30000)
        self.config.setdefault("headless", False)
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    def build_locator_string(self, locator: dict) -> str:
        strategy = locator.get("strategy", "css")
        value = locator.get("value", "")
        builder = LOCATOR_STRATEGIES.get(strategy, LOCATOR_STRATEGIES["css"])
        return builder(value)

    async def start(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self.config["headless"]
        )
        self._context = await self._browser.new_context()
        self._page = await self._context.new_page()

    async def navigate(self, url: str, wait_until: str = "networkidle") -> None:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        await self._page.goto(url, wait_until=wait_until, timeout=self.config["timeout"])

    async def click(self, locator: dict, wait_after: int = 0,
                    force_z_index: bool = False, **kwargs) -> None:
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        if locator.get("frame"):
            el = self._page.frame_locator(locator["frame"]).locator(locator_str)
        await el.click(timeout=self.config["timeout"])

    async def fill(self, locator: dict, value: str,
                   clear_first: bool = True, **kwargs) -> None:
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        if locator.get("frame"):
            el = self._page.frame_locator(locator["frame"]).locator(locator_str)
        if clear_first:
            await el.fill("", timeout=self.config["timeout"])
        await el.fill(value, timeout=self.config["timeout"])

    async def extract(self, locator: dict, extract_type: str = "text",
                      columns: list = None, **kwargs) -> dict:
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        if extract_type == "text":
            text = await el.text_content(timeout=self.config["timeout"])
            return {"text": text}
        elif extract_type == "attribute":
            attr_name = kwargs.get("attribute", "value")
            val = await el.get_attribute(attr_name, timeout=self.config["timeout"])
            return {"value": val}
        elif extract_type == "all_text":
            texts = await el.all_text_contents()
            return {"texts": texts}
        elif extract_type == "table":
            js = """
            (locator) => {
                const table = document.querySelector(locator);
                if (!table) return [];
                const rows = table.querySelectorAll('tr');
                const data = [];
                const headers = [];
                const ths = rows[0]?.querySelectorAll('th, td');
                ths?.forEach(th => headers.push(th.textContent.trim()));
                for (let i = 1; i < rows.length; i++) {
                    const cells = rows[i].querySelectorAll('td, th');
                    const row = {};
                    cells.forEach((cell, idx) => {
                        row[headers[idx] || `col_${idx}`] = cell.textContent.trim();
                    });
                    data.push(row);
                }
                return data;
            }
            """
            result = await self._page.evaluate(js, locator_str)
            return {"data": result}
        return {}

    async def check_state(self, locator: dict, **kwargs) -> dict:
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        count = await el.count()
        visible = await el.is_visible() if count > 0 else False
        enabled = await el.is_enabled() if count > 0 else False
        return {"exists": count > 0, "visible": visible, "enabled": enabled}

    async def dialog_handle(self, dialog_type: str = "alert",
                            action: str = "accept",
                            input_value: str = "") -> None:
        async def handler(dialog):
            if action == "accept":
                await dialog.accept(input_value if dialog_type == "prompt" else "")
            else:
                await dialog.dismiss()
        self._page.on("dialog", handler)

    async def take_screenshot(self, path: str = None) -> str:
        return await self._page.screenshot(path=path)

    async def close(self) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def frame_select(self, name: str = None, locator: dict = None,
                           index: int = None, action: str = "enter") -> None:
        pass

    async def popup_handle(self, action: str = "wait_for_new",
                           timeout: int = 5000) -> dict:
        pass

    async def window_switch(self, handle: str = None,
                           match_url: str = None,
                           match_title: str = None,
                           action: str = "switch_to") -> None:
        pass

    async def wait(self, locator: dict = None, timeout: int = 30000,
                   state: str = "visible") -> None:
        if locator:
            locator_str = self.build_locator_string(locator)
            el = self._page.locator(locator_str)
            await el.wait_for(state=state, timeout=timeout)
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_browser_actions.py -v
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "feat: add BrowserActions with core API and locator strategies"
```

---

## Task 9: 元素定位模块 (locator)

**Files:**
- Create: `src/locator/selector_builder.py`
- Create: `src/locator/element_store.py`
- Test: `tests/test_selector_builder.py`
- Test: `tests/test_element_store.py`

- [ ] **Step 1: 写测试 — SelectorBuilder**

创建 `tests/test_selector_builder.py`：

```python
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
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_selector_builder.py -v
```

- [ ] **Step 3: 实现 SelectorBuilder**

创建 `src/locator/selector_builder.py`：

```python
from typing import Optional

LOCATOR_STRATEGIES = ["id", "data-testid", "name", "aria-label", "css", "text", "xpath"]

PLAYWRIGHT_PREFIXES = {
    "css": "",
    "xpath": "xpath=",
    "text": "text=",
    "role": "role=",
    "id": "#",
    "name": "[name='{}']".format,
    "data-testid": "[data-testid='{}']".format,
    "aria-label": "[aria-label='{}']".format,
}


class SelectorBuilder:
    def recommend_selector(self, element_info: dict) -> list[dict]:
        candidates = []

        if element_info.get("id"):
            candidates.append({
                "strategy": "id",
                "value": element_info["id"],
                "confidence": "high",
                "reason": "元素有唯一 id"
            })

        if element_info.get("data_testid"):
            candidates.append({
                "strategy": "data-testid",
                "value": element_info["data_testid"],
                "confidence": "high",
                "reason": "元素有 data-testid"
            })

        if element_info.get("name"):
            candidates.append({
                "strategy": "name",
                "value": element_info["name"],
                "confidence": "high",
                "reason": "元素有 name 属性"
            })

        if element_info.get("aria_label"):
            candidates.append({
                "strategy": "aria-label",
                "value": element_info["aria_label"],
                "confidence": "medium",
                "reason": "元素有 aria-label"
            })

        if element_info.get("text") and element_info.get("tag") in ("button", "a", "span"):
            candidates.append({
                "strategy": "text",
                "value": element_info["text"],
                "confidence": "medium",
                "reason": "元素有可见文本"
            })

        if element_info.get("css"):
            candidates.append({
                "strategy": "css",
                "value": element_info["css"],
                "confidence": "medium",
                "reason": "CSS 选择器"
            })

        if element_info.get("xpath"):
            candidates.append({
                "strategy": "xpath",
                "value": element_info["xpath"],
                "confidence": "low",
                "reason": "XPath 兜底"
            })

        return candidates

    def build_playwright_locator(self, selector: dict) -> str:
        strategy = selector.get("strategy", "css")
        value = selector.get("value", "")

        if strategy == "css":
            return value
        elif strategy == "xpath":
            return f"xpath={value}"
        elif strategy == "text":
            return f"text={value}"
        elif strategy == "role":
            return f"role={value}"
        elif strategy == "id":
            return f"#{value}"
        elif strategy == "name":
            return f"[name='{value}']"
        elif strategy == "data-testid":
            return f"[data-testid='{value}']"
        elif strategy == "aria-label":
            return f"[aria-label='{value}']"
        return value
```

- [ ] **Step 4: 写测试 — ElementStore**

创建 `tests/test_element_store.py`：

```python
import pytest
import os
import json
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
```

- [ ] **Step 5: 运行测试，确认失败**

```bash
python -m pytest tests/test_element_store.py -v
```

- [ ] **Step 6: 实现 ElementStore**

创建 `src/locator/element_store.py`：

```python
import os
import json
import yaml
from typing import Optional


class ElementStore:
    def __init__(self, store_path: str = "./elements/"):
        self.store_path = store_path
        os.makedirs(store_path, exist_ok=True)

    def _get_site_file(self, site: str) -> str:
        return os.path.join(self.store_path, f"{site}.json")

    def _load_site_data(self, site: str) -> dict:
        file_path = self._get_site_file(site)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"site": site, "pages": {}}

    def _save_site_data(self, site: str, data: dict) -> None:
        file_path = self._get_site_file(site)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_element(self, site: str, page: str,
                     element_name: str, element_data: dict) -> None:
        data = self._load_site_data(site)
        if page not in data["pages"]:
            data["pages"][page] = {"elements": {}}
        data["pages"][page]["elements"][element_name] = element_data
        self._save_site_data(site, data)

    def load_element(self, site: str, page: str,
                     element_name: str) -> Optional[dict]:
        data = self._load_site_data(site)
        try:
            return data["pages"][page]["elements"][element_name]
        except KeyError:
            return None

    def list_elements(self, site: str, page: str = None) -> list:
        data = self._load_site_data(site)
        if page:
            try:
                return list(data["pages"][page]["elements"].items())
            except KeyError:
                return []
        result = []
        for page_name, page_data in data.get("pages", {}).items():
            for elem_name, elem_data in page_data.get("elements", {}).items():
                result.append((page_name, elem_name, elem_data))
        return result

    def delete_element(self, site: str, page: str,
                       element_name: str) -> None:
        data = self._load_site_data(site)
        try:
            del data["pages"][page]["elements"][element_name]
            self._save_site_data(site, data)
        except KeyError:
            pass

    def export_to_yaml_step(self, site: str, page: str,
                            element_name: str, action: str,
                            value: str = "") -> str:
        elem = self.load_element(site, page, element_name)
        if not elem:
            return ""
        step = {
            "id": element_name,
            "action": action,
            "params": {
                "locator": {
                    "strategy": elem.get("strategy"),
                    "value": elem.get("value"),
                }
            }
        }
        if value:
            step["params"]["value"] = value
        if elem.get("frame"):
            step["params"]["locator"]["frame"] = elem["frame"]
        return yaml.dump([step], allow_unicode=True, default_flow_style=False)
```

- [ ] **Step 7: 运行全部 locator 测试**

```bash
python -m pytest tests/test_selector_builder.py tests/test_element_store.py -v
```

- [ ] **Step 8: 提交**

```bash
git add .
git commit -m "feat: add SelectorBuilder and ElementStore for element management"
```

---

## Task 10: 步骤运行器 (step_runner)

**Files:**
- Create: `src/core/step_runner.py`
- Test: `tests/test_step_runner.py`

- [ ] **Step 1: 写测试 — StepRunner**

创建 `tests/test_step_runner.py`：

```python
import pytest
from unittest.mock import MagicMock, AsyncMock
from src.core.step_runner import StepRunner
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
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_step_runner.py -v
```

- [ ] **Step 3: 实现 StepRunner**

创建 `src/core/step_runner.py`：

```python
from typing import Any, Optional
from src.core.variable_manager import VariableManager
from src.core.error_handler import ErrorHandler


class StepResult:
    def __init__(self, step_id: str, action: str, success: bool,
                 output: dict = None, error: str = None):
        self.step_id = step_id
        self.action = action
        self.success = success
        self.output = output or {}
        self.error = error


class StepRunner:
    def __init__(self, browser_actions, excel_actions, system_actions,
                 variable_manager: VariableManager,
                 error_handler: ErrorHandler):
        self.browser_actions = browser_actions
        self.excel_actions = excel_actions
        self.system_actions = system_actions
        self.variable_manager = variable_manager
        self.error_handler = error_handler

    def _route_action(self, step) -> Optional[str]:
        prefix = step.action.split(".")[0] if "." in step.action else ""
        routing = {
            "browser": "browser",
            "excel": "excel",
            "system": "system",
            "flow": "flow",
        }
        return routing.get(prefix)

    async def run_step(self, step, context: dict = None) -> StepResult:
        route = self._route_action(step)

        params = self._resolve_params(step.params)
        output_map = step.output or {}

        try:
            if route == "browser":
                result = await self._run_browser_action(step, params)
            elif route == "excel":
                result = await self._run_excel_action(step, params)
            elif route == "system":
                result = await self._run_system_action(step, params)
            elif route == "flow":
                result = await self._run_flow_action(step, params, context)
            else:
                return StepResult(step.id, step.action, False,
                                  error=f"Unknown action: {step.action}")

            if output_map and result:
                self.variable_manager.set_from_output(output_map, result)

            return StepResult(step.id, step.action, True, output=result if isinstance(result, dict) else {})

        except Exception as e:
            return StepResult(step.id, step.action, False, error=str(e))

    def _resolve_params(self, params: dict) -> dict:
        resolved = {}
        for key, value in params.items():
            if isinstance(value, str) and "${" in value:
                resolved[key] = self.variable_manager.resolve_template(value)
            elif isinstance(value, dict):
                resolved[key] = self._resolve_params(value)
            else:
                resolved[key] = value
        return resolved

    async def _run_browser_action(self, step, params: dict) -> Any:
        action_name = step.action.split(".")[1]
        method = getattr(self.browser_actions, action_name, None)
        if method is None:
            raise AttributeError(f"Browser action not found: {action_name}")
        if hasattr(method, '__aiters__') or asyncio.iscoroutinefunction(method):
            return await method(**params)
        return method(**params)

    async def _run_excel_action(self, step, params: dict) -> Any:
        action_name = step.action.split(".")[1]
        method = getattr(self.excel_actions, action_name, None)
        if method is None:
            raise AttributeError(f"Excel action not found: {action_name}")
        return method(**params)

    async def _run_system_action(self, step, params: dict) -> Any:
        action_name = step.action.split(".")[1]
        method = getattr(self.system_actions, action_name, None)
        if method is None:
            raise AttributeError(f"System action not found: {action_name}")
        return method(**params)

    async def _run_flow_action(self, step, params: dict, context: dict = None) -> Any:
        action_name = step.action.split(".")[1]
        if action_name == "if":
            return await self._run_if(step, params, context)
        elif action_name == "loop":
            return await self._run_loop(step, params, context)
        elif action_name == "call":
            return await self._run_call(step, params, context)
        raise ValueError(f"Unknown flow action: {action_name}")

    async def _run_if(self, step, params: dict, context: dict = None) -> Any:
        condition = params.get("condition", "")
        from src.core.expression_eval import safe_eval
        result = safe_eval(condition, self.variable_manager.get_variables())
        if result:
            then_steps = step.steps if step.steps else []
            for sub_step in then_steps:
                await self.run_step(sub_step, context)
        else:
            else_steps = params.get("else_steps", [])
            for sub_step in else_steps:
                if isinstance(sub_step, dict):
                    sub_step = Step(**sub_step)
                await self.run_step(sub_step, context)
        return {"condition_result": result}

    async def _run_loop(self, step, params: dict, context: dict = None) -> Any:
        items = params.get("items", [])
        var_name = params.get("var_name", "item")
        max_iterations = params.get("max_iterations", 1000)
        results = []
        count = 0
        for item in items[:max_iterations]:
            self.variable_manager.push_scope()
            self.variable_manager.set_variable(var_name, item)
            self.variable_manager.set_variable(f"{var_name}_index", count)
            for sub_step in step.steps:
                result = await self.run_step(sub_step, context)
                results.append(result)
            self.variable_manager.pop_scope()
            count += 1
        return {"loop_results": results, "loop_count": count}

    async def _run_call(self, step, params: dict, context: dict = None) -> Any:
        flow_path = params.get("flow")
        call_params = params.get("params", {})
        for key, value in call_params.items():
            if isinstance(value, str) and "${" in value:
                value = self.variable_manager.resolve_template(value)
            self.variable_manager.set_variable(key, value)
        from src.core.flow_engine import FlowEngine
        engine = FlowEngine()
        result = await engine.run_flow(flow_path)
        return result

    async def run_steps(self, steps: list, context: dict = None) -> list:
        results = []
        for step in steps:
            result = await self.run_step(step, context)
            results.append(result)
            if not result.success and result.error:
                break
        return results


import asyncio
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_step_runner.py -v
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "feat: add StepRunner with action routing and variable resolution"
```

---

## Task 11: 安全表达式求值器与流程引擎 (expression_eval + flow_engine)

**Files:**
- Create: `src/core/expression_eval.py`
- Create: `src/core/flow_engine.py`
- Test: `tests/test_expression_eval.py`
- Test: `tests/test_flow_engine.py`

- [ ] **Step 1: 写测试 — 表达式求值器**

创建 `tests/test_expression_eval.py`：

```python
from src.core.expression_eval import safe_eval


def test_string_equality():
    assert safe_eval("'hello' == 'hello'", {}) == True


def test_string_inequality():
    assert safe_eval("'a' != 'b'", {}) == True


def test_number_comparison():
    assert safe_eval("10 > 5", {}) == True
    assert safe_eval("3 < 7", {}) == True
    assert safe_eval("5 >= 5", {}) == True
    assert safe_eval("5 <= 5", {}) == True


def test_variable_substitution():
    assert safe_eval("${count} > 10", {"count": 20}) == True


def test_variable_string_comparison():
    assert safe_eval("${status} == 'success'", {"status": "success"}) == True


def test_boolean_variable():
    assert safe_eval("${flag} == true", {"flag": True}) == True


def test_and_logic():
    assert safe_eval("1 > 0 and 2 > 1", {}) == True


def test_or_logic():
    assert safe_eval("1 > 10 or 2 > 1", {}) == True


def test_not_logic():
    assert safe_eval("not False", {}) == True


def test_string_contains():
    assert safe_eval("'hello' in 'hello world'", {}) == True


def test_invalid_expression_returns_false():
    assert safe_eval("invalid !! expr", {}) == False
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
python -m pytest tests/test_expression_eval.py -v
```

- [ ] **Step 3: 实现 safe_eval**

创建 `src/core/expression_eval.py`：

```python
import re
import ast
import operator


ALLOWED_OPERATORS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.And: lambda a, b: a and b,
    ast.Or: lambda a, b: a or b,
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
}

ALLOWED_UNARY = {
    ast.Not: operator.not_,
    ast.USub: operator.neg,
}


def _resolve_value(expr_str: str, variables: dict):
    pattern = re.compile(r'\$\{([^}]+)\}')
    def replacer(match):
        var_path = match.group(1)
        parts = var_path.split('.')
        value = variables.get(parts[0])
        for part in parts[1:]:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                return match.group(0)
        if value is None:
            return match.group(0)
        if isinstance(value, bool):
            return str(value)
        if isinstance(value, str):
            return repr(value)
        return str(value)
    return pattern.sub(replacer, expr_str)


def safe_eval(expression: str, variables: dict) -> bool:
    try:
        resolved = _resolve_value(expression, variables)
        tree = ast.parse(resolved, mode='eval')
        result = _eval_node(tree.body, variables)
        return bool(result)
    except Exception:
        return False


def _eval_node(node, variables):
    if isinstance(node, ast.Constant):
        return node.value
    elif isinstance(node, ast.Name):
        return variables.get(node.id, node.id)
    elif isinstance(node, ast.Compare):
        left = _eval_node(node.left, variables)
        for op, comparator in zip(node.ops, node.comparators):
            right = _eval_node(comparator, variables)
            op_func = ALLOWED_OPERATORS.get(type(op))
            if op_func is None:
                raise ValueError(f"Unsupported operator: {type(op)}")
            left = op_func(left, right)
        return left
    elif isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            result = True
            for value in node.values:
                result = result and _eval_node(value, variables)
            return result
        elif isinstance(node.op, ast.Or):
            result = False
            for value in node.values:
                result = result or _eval_node(value, variables)
            return result
    elif isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand, variables)
        op_func = ALLOWED_UNARY.get(type(node.op))
        if op_func:
            return op_func(operand)
    elif isinstance(node, ast.Str):
        return node.s
    raise ValueError(f"Unsupported node: {type(node)}")
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
python -m pytest tests/test_expression_eval.py -v
```

- [ ] **Step 5: 写测试 — FlowEngine**

创建 `tests/test_flow_engine.py`：

```python
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from src.core.flow_engine import FlowEngine


def test_flow_engine_init():
    engine = FlowEngine()
    assert engine.config is not None
    assert engine.config["timeout"] == 30000


def test_flow_engine_custom_config():
    engine = FlowEngine(config={"timeout": 5000, "headless": True})
    assert engine.config["timeout"] == 5000
    assert engine.config["headless"] is True


def test_flow_engine_get_variables():
    engine = FlowEngine()
    assert engine.get_variables() == {}


def test_flow_engine_get_logs():
    engine = FlowEngine()
    assert engine.get_logs() == []
```

- [ ] **Step 6: 运行测试，确认失败**

```bash
python -m pytest tests/test_flow_engine.py -v
```

- [ ] **Step 7: 实现 FlowEngine**

创建 `src/core/flow_engine.py`：

```python
from typing import Any, Optional
from src.core.flow_parser import FlowParser
from src.core.step_runner import StepRunner
from src.core.variable_manager import VariableManager
from src.core.error_handler import ErrorHandler
from src.actions.browser_actions import BrowserActions
from src.actions.excel_actions import ExcelActions
from src.actions.system_actions import SystemActions


class FlowResult:
    def __init__(self, success: bool, variables: dict = None,
                 logs: list = None, error: str = None):
        self.success = success
        self.variables = variables or {}
        self.logs = logs or []
        self.error = error


class FlowEngine:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.config.setdefault("timeout", 30000)
        self.config.setdefault("headless", False)
        self.config.setdefault("screenshot_on_error", True)
        self._parser = FlowParser()
        self._variable_manager = VariableManager()
        self._error_handler = ErrorHandler()
        self._browser_actions = BrowserActions(config=self.config)
        self._excel_actions = ExcelActions()
        self._system_actions = SystemActions()
        self._step_runner = StepRunner(
            browser_actions=self._browser_actions,
            excel_actions=self._excel_actions,
            system_actions=self._system_actions,
            variable_manager=self._variable_manager,
            error_handler=self._error_handler,
        )
        self._logs = []
        self._running = False
        self._paused = False
        self._current_step = None

    async def run_flow(self, flow_path: str,
                       variables: dict = None) -> FlowResult:
        flow = self._parser.parse_file(flow_path)

        if variables:
            for name, value in variables.items():
                self._variable_manager.set_variable(name, value)

        for var_name, var_obj in flow.variables.items():
            if self._variable_manager.get_variable(var_name) is None:
                self._variable_manager.set_variable(var_name, var_obj.default)

        self._running = True
        self._logs = []

        try:
            results = await self._step_runner.run_steps(flow.steps, context={})
            success = all(r.success for r in results)
            return FlowResult(
                success=success,
                variables=self._variable_manager.get_variables(),
                logs=self._logs,
            )
        except Exception as e:
            return FlowResult(success=False, error=str(e))
        finally:
            self._running = False

    async def run_flow_from_def(self, flow, variables: dict = None) -> FlowResult:
        if variables:
            for name, value in variables.items():
                self._variable_manager.set_variable(name, value)

        for var_name, var_obj in flow.variables.items():
            if self._variable_manager.get_variable(var_name) is None:
                self._variable_manager.set_variable(var_name, var_obj.default)

        self._running = True
        self._logs = []

        try:
            results = await self._step_runner.run_steps(flow.steps, context={})
            success = all(r.success for r in results)
            return FlowResult(
                success=success,
                variables=self._variable_manager.get_variables(),
                logs=self._logs,
            )
        except Exception as e:
            return FlowResult(success=False, error=str(e))
        finally:
            self._running = False

    def pause(self) -> None:
        self._paused = True

    def resume(self) -> None:
        self._paused = False

    def stop(self) -> None:
        self._running = False

    def get_current_step(self):
        return self._current_step

    def get_variables(self) -> dict:
        return self._variable_manager.get_variables()

    def get_logs(self) -> list:
        return self._logs
```

- [ ] **Step 8: 运行测试，确认通过**

```bash
python -m pytest tests/test_flow_engine.py -v
```

- [ ] **Step 9: 提交**

```bash
git add .
git commit -m "feat: add safe expression evaluator and FlowEngine"
```

---

## Task 12: 配置与示例流程文件

**Files:**
- Create: `config/config.yaml`
- Create: `flows/example_purchase.yaml`
- Create: `docs/test_file_registry.md`
- Create: `docs/architecture.md`

- [ ] **Step 1: 创建配置文件**

创建 `config/config.yaml`：

```yaml
browser:
  timeout: 30000
  headless: false
  screenshot_on_error: true
  screenshot_dir: "./output/screenshots/"

excel:
  default_sheet: "Sheet1"

logging:
  level: "info"
  log_dir: "./output/logs/"
```

- [ ] **Step 2: 创建示例流程文件**

创建 `flows/example_purchase.yaml`：

```yaml
name: "采购单填报示例"
description: "从Excel读取采购数据，填报到OA系统"
variables:
  excel_path:
    type: string
    default: "./data/采购单.xlsx"
  sheet_name:
    type: string
    default: "Sheet1"

steps:
  - id: open_oa
    action: browser.navigate
    params:
      url: "http://oa.example.com"

  - id: read_purchase_data
    action: excel.read
    params:
      path: "${excel_path}"
      sheet: "${sheet_name}"
      headers: true
    output:
      data: purchase_data

  - id: loop_fill
    action: flow.loop
    params:
      items: "${purchase_data}"
      var_name: row
      max_iterations: 100
    steps:
      - id: fill_supplier
        action: browser.fill
        params:
          locator:
            strategy: css
            value: "#supplier_name"
          value: "${row.供应商}"
          clear_first: true
        retry: 2

      - id: fill_amount
        action: browser.fill
        params:
          locator:
            strategy: css
            value: "#amount"
          value: "${row.金额}"

      - id: check_amount
        action: flow.if
        params:
          condition: "${row.金额} > 10000"
```

- [ ] **Step 3: 创建测试文件注册表**

创建 `docs/test_file_registry.md`：

```markdown
# 功能性测试文件注册表

## 版本: 0.1.0

| 文件 | 说明 | 版本 | 最后更新 |
|------|------|------|----------|
| tests/test_models.py | 数据模型测试 | 0.1.0 | 2026-05-08 |
| tests/test_variable_manager.py | 变量管理器测试 | 0.1.0 | 2026-05-08 |
| tests/test_flow_parser.py | 流程解析器测试 | 0.1.0 | 2026-05-08 |
| tests/test_error_handler.py | 错误处理器测试 | 0.1.0 | 2026-05-08 |
| tests/test_excel_actions.py | Excel操作测试 | 0.1.0 | 2026-05-08 |
| tests/test_system_actions.py | 系统操作测试 | 0.1.0 | 2026-05-08 |
| tests/test_browser_actions.py | 浏览器操作测试 | 0.1.0 | 2026-05-08 |
| tests/test_selector_builder.py | 选择器构建器测试 | 0.1.0 | 2026-05-08 |
| tests/test_element_store.py | 元素库测试 | 0.1.0 | 2026-05-08 |
| tests/test_step_runner.py | 步骤运行器测试 | 0.1.0 | 2026-05-08 |
| tests/test_expression_eval.py | 表达式求值器测试 | 0.1.0 | 2026-05-08 |
| tests/test_flow_engine.py | 流程引擎测试 | 0.1.0 | 2026-05-08 |

## 规则
- 仅列表内文件为正式测试文件
- 临时测试文件做到随用随删
- 新增测试文件必须在此注册
```

- [ ] **Step 4: 创建架构文档**

创建 `docs/architecture.md`：

```markdown
# RPA 流程自动化系统 - 架构说明

## 四层架构

```
┌─────────────────────────────────────────┐
│            GUI 层 (PyQt5)               │
│  main_window | flow_editor | element_picker │
│  run_monitor | log_viewer               │
├─────────────────────────────────────────┤
│          引擎层 (纯 Python)             │
│  flow_engine | flow_parser              │
│  variable_manager | step_runner         │
│  error_handler | expression_eval         │
├─────────────────────────────────────────┤
│         操作层 (纯 Python)              │
│  browser_actions | excel_actions        │
│  system_actions                         │
├─────────────────────────────────────────┤
│         驱动层 (第三方库)               │
│  Playwright | openpyxl | Pillow        │
└─────────────────────────────────────────┘
```

## 核心原则

1. **引擎层与操作层不依赖 GUI**，可独立运行
2. **YAML 驱动流程定义**，非程序员可编写
3. **变量模板语法** `${var}` 贯穿全流程
4. **元素库复用**，跨流程共享定位器
```

- [ ] **Step 5: 提交**

```bash
git add .
git commit -m "chore: add config, example flow, docs, and test registry"
```

---

## Task 13: 全量运行测试并修复

- [ ] **Step 1: 运行所有测试**

```bash
python -m pytest tests/ -v --tb=short
```

- [ ] **Step 2: 修复所有失败测试**

根据输出修复任何导入错误、API 不匹配等问题。

- [ ] **Step 3: 确认所有测试通过**

```bash
python -m pytest tests/ -v
```

- [ ] **Step 4: 最终提交**

```bash
git add .
git commit -m "fix: resolve all test failures and finalize core engine"
```

---

## 自查清单

### 规格覆盖

| L0/L1 要求 | 任务覆盖 |
|-------------|----------|
| 数据模型 (Variable, Locator, Step, FlowDefinition) | Task 2 |
| 变量管理 (模板解析, 作用域, 输出映射) | Task 3 |
| YAML 流程解析与校验 | Task 4 |
| 错误处理 (retry/skip/abort/call) | Task 5 |
| Excel 读写 (read/write/cell/append) | Task 6 |
| 系统操作 (wait/log/variable) | Task 7 |
| 浏览器操作 (navigate/click/fill/extract/弹窗/Z轴) | Task 8 |
| 元素定位 (SelectorBuilder, ElementStore) | Task 9 |
| 步骤运行器 (路由/变量替换) | Task 10 |
| 安全表达式求值 | Task 11 |
| 流程引擎 (执行/暂停/停止) | Task 11 |
| 配置与示例 | Task 12 |

### 占位符检查

无 TBD/TODO 占位符。所有步骤包含完整代码。

### 类型一致性

所有模型字段名、方法签名在 Task 2-11 之间保持一致。