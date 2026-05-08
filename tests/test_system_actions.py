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
