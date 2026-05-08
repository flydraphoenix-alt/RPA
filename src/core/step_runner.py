import asyncio
from typing import Any, Optional

from src.core.variable_manager import VariableManager
from src.core.error_handler import ErrorHandler
from src.models.step import Step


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

    async def _run_browser_action(self, step, params: dict) -> Any:
        action_name = step.action.split(".")[1]
        method = getattr(self.browser_actions, action_name, None)
        if method is None:
            raise AttributeError(f"Browser action not found: {action_name}")
        if asyncio.iscoroutinefunction(method):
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
        from src.core.expression_eval import safe_eval
        action_name = step.action.split(".")[1]
        if action_name == "if":
            condition = params.get("condition", "")
            result = safe_eval(condition, self.variable_manager.get_variables())
            return {"condition_result": result}
        elif action_name == "loop":
            items = params.get("items", [])
            return {"loop_count": len(items) if hasattr(items, '__len__') else 0}
        elif action_name == "call":
            return {"call_result": None}
        raise ValueError(f"Unknown flow action: {action_name}")

    async def run_steps(self, steps: list, context: dict = None) -> list:
        results = []
        for step in steps:
            result = await self.run_step(step, context)
            results.append(result)
            if not result.success and result.error:
                break
        return results