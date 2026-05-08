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
