import ast
import operator

# 允许的操作符映射
_ALLOWED_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_ALLOWED_COMPARE = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


class UnsafeExpressionError(ValueError):
    pass


def safe_eval(expression: str, context: dict | None = None) -> object:
    """
    安全的表达式求值器。
    仅允许基本算术、比较和字面量操作，禁止函数调用、属性访问等危险操作。
    """
    if context is None:
        context = {}

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError:
        raise UnsafeExpressionError("invalid syntax")

    return _eval_node(tree.body, context)


def _eval_node(node, context):
    if isinstance(node, ast.Constant):
        return node.value

    elif isinstance(node, ast.Name):
        if node.id in context:
            return context[node.id]
        raise UnsafeExpressionError(f"unknown variable: {node.id}")

    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPS:
            raise UnsafeExpressionError(f"unsupported unary operator: {op_type.__name__}")
        operand = _eval_node(node.operand, context)
        return _ALLOWED_OPS[op_type](operand)

    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPS:
            raise UnsafeExpressionError(f"unsupported binary operator: {op_type.__name__}")
        left = _eval_node(node.left, context)
        right = _eval_node(node.right, context)
        return _ALLOWED_OPS[op_type](left, right)

    elif isinstance(node, ast.Compare):
        if len(node.ops) != 1 or len(node.comparators) != 1:
            raise UnsafeExpressionError("only simple comparisons are allowed")
        op_type = type(node.ops[0])
        if op_type not in _ALLOWED_COMPARE:
            raise UnsafeExpressionError(f"unsupported comparison operator: {op_type.__name__}")
        left = _eval_node(node.left, context)
        right = _eval_node(node.comparators[0], context)
        return _ALLOWED_COMPARE[op_type](left, right)

    else:
        raise UnsafeExpressionError(f"unsupported expression type: {type(node).__name__}")
