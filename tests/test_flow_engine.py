import pytest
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
