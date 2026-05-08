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
