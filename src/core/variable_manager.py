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
