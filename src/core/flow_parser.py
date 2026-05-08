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
