"""Xavfsiz kalkulyator: eval() ishlatilmaydi, faqat AST orqali hisoblaydi."""
from __future__ import annotations

import ast
import math
import operator

MAX_EXPR_LEN = 200
MAX_POWER = 1000
MAX_RESULT = 10**100


class CalcError(ValueError):
    pass


_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

_FUNCS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "log": math.log10,
    "ln": math.log,
    "floor": math.floor,
    "ceil": math.ceil,
    "factorial": None,  # alohida tekshiriladi
}
_CONSTS = {"pi": math.pi, "e": math.e}


def _eval(node: ast.AST) -> float | int:
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name) and node.id in _CONSTS:
        return _CONSTS[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_POWER:
            raise CalcError("power")
        if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
            raise CalcError("zero")
        result = _BIN_OPS[type(node.op)](left, right)
        if isinstance(result, complex):
            raise CalcError("complex")
        if abs(result) > MAX_RESULT:
            raise CalcError("big")
        return result
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval(node.operand))
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in _FUNCS
        and not node.keywords
        and 1 <= len(node.args) <= 2
    ):
        args = [_eval(a) for a in node.args]
        name = node.func.id
        if name == "factorial":
            n = args[0]
            if len(args) != 1 or not float(n).is_integer() or not 0 <= n <= 170:
                raise CalcError("factorial")
            return math.factorial(int(n))
        if name != "round" and len(args) != 1:
            raise CalcError("args")
        try:
            return _FUNCS[name](*args)  # type: ignore[misc]
        except (ValueError, OverflowError) as exc:
            raise CalcError("domain") from exc
    raise CalcError("syntax")


def calculate(expression: str) -> str:
    """Ifodani hisoblaydi va formatlangan natijani qaytaradi."""
    expr = (expression or "").strip()
    if not expr or len(expr) > MAX_EXPR_LEN:
        raise CalcError("length")
    expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**").replace(",", ".").replace("√", "sqrt")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise CalcError("syntax") from exc
    try:
        result = _eval(tree)
    except (OverflowError, ZeroDivisionError) as exc:
        raise CalcError("math") from exc
    if isinstance(result, float):
        if math.isnan(result) or math.isinf(result):
            raise CalcError("math")
        if result.is_integer() and abs(result) < 1e15:
            return str(int(result))
        return f"{result:.10g}"
    return str(result)
