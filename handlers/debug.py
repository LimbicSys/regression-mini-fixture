from services.process_service import run_shell_command
from safe.safe_process import run_allowed_action
from safe.safe_eval import safe_eval


def run_debug_command(request, safe: bool = False):
    payload = request.get_json(silent=True) or {}
    if safe:
        action = payload.get("action", "")
        return {"action": action, "output": run_allowed_action(action)}

    cmd = payload.get("cmd", "")
    return {"cmd": cmd, "output": run_shell_command(cmd)}


def eval_expression(request):
    payload = request.get_json(silent=True) or {}
    expression = payload.get("expression", "1 + 1")
    return {"expression": expression, "result": eval(expression)}


def safe_eval_expression(request):
    """安全的表达式求值入口，使用 ast 白名单方式替代 eval()"""
    payload = request.get_json(silent=True) or {}
    expression = payload.get("expression", "1 + 1")
    try:
        result = safe_eval(expression)
        return {"expression": expression, "result": result}
    except Exception as e:
        return {"expression": expression, "error": str(e)}
