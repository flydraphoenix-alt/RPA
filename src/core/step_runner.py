from typing import Any, Optional
from src.models.step import Step


class StepResult:
    def __init__(self, success: bool, output: dict = None, error: str = None):
        self.success = success
        self.output = output or {}
        self.error = error


class StepRunner:
    def __init__(self, browser_actions=None, excel_actions=None,
                 system_actions=None, variable_manager=None,
                 error_handler=None):
        self._browser_actions = browser_actions
        self._excel_actions = excel_actions
        self._system_actions = system_actions
        self.variable_manager = variable_manager
        self._error_handler = error_handler
        self._log_callback = None

    def set_log_callback(self, callback):
        self._log_callback = callback

    def _route_action(self, step: Step) -> str:
        action = step.action
        if "." not in action:
            return None
        module = action.split(".", 1)[0]
        if module in ("browser", "excel", "system", "flow"):
            return module
        return None

    def _resolve_params(self, params: dict) -> dict:
        if not isinstance(params, dict):
            return params
        resolved = {}
        for key, value in params.items():
            if isinstance(value, str):
                resolved[key] = self.variable_manager.resolve_template(value)
            elif isinstance(value, dict):
                resolved[key] = self._resolve_params(value)
            else:
                resolved[key] = value
        return resolved

    async def run_steps(self, steps: list, context: dict = None) -> list:
        results = []
        for i, step in enumerate(steps):
            if self._log_callback:
                self._log_callback(step.id, step.action, step.params, "执行中")
            result = await self._run_step(step, context or {})
            if self._log_callback:
                status = "成功" if result.success else "失败"
                detail = result.output if result.success else result.error
                self._log_callback(step.id, step.action, detail, status)
            results.append(result)
            if not result.success:
                break
        return results

    async def _run_step(self, step: Step, context: dict) -> StepResult:
        try:
            action = step.action
            # auto-prefix bare browser actions
            if "." not in action:
                handler = self._get_handler("browser." + action)
                if handler is not None:
                    action = "browser." + action
                else:
                    handler = self._get_handler(action)
            else:
                handler = self._get_handler(action)

            if handler is None:
                return StepResult(success=False, error=f"Unknown action: {step.action}")

            if action.startswith("browser."):
                resolved = self._resolve_params(step.params)
                result = await handler(**resolved)
            elif action.startswith("excel."):
                resolved = self._resolve_params(step.params)
                result = handler(**resolved)
            elif action.startswith("system."):
                resolved = self._resolve_params(step.params)
                result = handler(**resolved)
            else:
                return StepResult(success=False, error=f"Unknown action prefix: {step.action}")

            if isinstance(result, dict) and step.output:
                self.variable_manager.set_from_output(step.output, result)

            return StepResult(success=True, output=result if isinstance(result, dict) else {})
        except Exception as e:
            return StepResult(success=False, error=str(e))

    def _get_handler(self, action: str):
        parts = action.split(".", 1)
        if len(parts) != 2:
            return None
        module, method = parts
        if module == "browser":
            return getattr(self._browser_actions, method, None)
        elif module == "excel":
            return getattr(self._excel_actions, method, None)
        elif module == "system":
            return getattr(self._system_actions, method, None)
        return None
