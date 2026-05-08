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
