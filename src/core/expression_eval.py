import re
import ast
import operator


ALLOWED_OPERATORS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.And: lambda a, b: a and b,
    ast.Or: lambda a, b: a or b,
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
}

ALLOWED_UNARY = {
    ast.Not: operator.not_,
    ast.USub: operator.neg,
}


def _resolve_value(expr_str: str, variables: dict):
    pattern = re.compile(r'\$\{([^}]+)\}')

    def replacer(match):
        var_path = match.group(1)
        parts = var_path.split('.')
        value = variables.get(parts[0])
        for part in parts[1:]:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                return match.group(0)
        if value is None:
            return match.group(0)
        if isinstance(value, bool):
            return str(value)
        if isinstance(value, str):
            return repr(value)
        return str(value)

    return pattern.sub(replacer, expr_str)


def safe_eval(expression: str, variables: dict) -> bool:
    try:
        resolved = _resolve_value(expression, variables)
        tree = ast.parse(resolved, mode='eval')
        result = _eval_node(tree.body, variables)
        return bool(result)
    except Exception:
        return False


def _eval_node(node, variables):
    if isinstance(node, ast.Constant):
        return node.value
    elif isinstance(node, ast.Name):
        if node.id == 'true':
            return True
        if node.id == 'false':
            return False
        return variables.get(node.id, node.id)
    elif isinstance(node, ast.Compare):
        left = _eval_node(node.left, variables)
        for op, comparator in zip(node.ops, node.comparators):
            right = _eval_node(comparator, variables)
            op_func = ALLOWED_OPERATORS.get(type(op))
            if op_func is None:
                raise ValueError(f"Unsupported operator: {type(op)}")
            left = op_func(left, right)
        return left
    elif isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            result = True
            for value in node.values:
                result = result and _eval_node(value, variables)
            return result
        elif isinstance(node.op, ast.Or):
            result = False
            for value in node.values:
                result = result or _eval_node(value, variables)
            return result
    elif isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand, variables)
        op_func = ALLOWED_UNARY.get(type(node.op))
        if op_func:
            return op_func(operand)
    elif isinstance(node, ast.Str):
        return node.s
    raise ValueError(f"Unsupported node: {type(node)}")
