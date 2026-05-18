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
            await self._browser_actions.start()
            results = await self._step_runner.run_steps(flow.steps, context={})
            success = all(r.success for r in results)
            error = None
            if not success:
                for r in results:
                    if not r.success and r.error:
                        error = r.error
                        break
                error = error or "步骤执行失败（无详细错误）"
            return FlowResult(
                success=success,
                variables=self._variable_manager.get_variables(),
                logs=self._logs,
                error=error,
            )
        except Exception as e:
            return FlowResult(success=False, error=str(e))
        finally:
            self._running = False
            await self._browser_actions.close()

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
            await self._browser_actions.start()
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
            await self._browser_actions.close()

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
