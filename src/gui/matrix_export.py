"""Matrix <-> YAML converter."""
import yaml
from src.gui.matrix_model import MatrixRow


def matrix_to_yaml(model):
    """Convert matrix rows to YAML string."""
    controls = {c["name"]: c for c in _load_json("elements/controls.json")}

    flow = {
        "name": model.flow_name or "new_flow",
        "description": model.flow_desc or "",
        "variables": {},
        "steps": _rows_to_steps(model.get_all_rows(), controls),
    }
    return yaml.dump(flow, allow_unicode=True, default_flow_style=False, sort_keys=False)


def _load_json(path):
    import json, os
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return []


def _rows_to_steps(rows, controls):
    i = 0
    steps = []
    while i < len(rows):
        row = rows[i]
        step = _build_step(row, controls)
        if row.action == "if":
            i += 1
            if_step, i = _collect_block(rows, i)
            step["if"] = row.condition
            step["steps"] = _rows_to_steps(if_step, controls)
            else_step, i = _collect_else_block(rows, i)
            if else_step:
                step["else"] = None
                step["else_steps"] = _rows_to_steps(else_step, controls)
            steps.append(step)
            continue
        elif row.action == "loop":
            i += 1
            loop_step, i = _collect_block(rows, i, "endloop")
            step["loop"] = row.value
            step["steps"] = _rows_to_steps(loop_step, controls)
            steps.append(step)
            continue
        elif row.action in ("else", "end", "endloop", "break", "continue"):
            i += 1
            continue
        steps.append(step)
        i += 1
    return steps


def _build_step(row, controls):
    from src.gui.matrix_model import CONTROL_FLOW
    ctrl = controls.get(row.control, {})
    action = row.action
    # auto-prefix browser actions that don't have a module prefix
    if action and "." not in action and action not in CONTROL_FLOW:
        action = "browser." + action
    step = {"id": "step", "action": action}
    params = {}

    if row.action.startswith("excel."):
        if row.page:
            params["path"] = row.page
        if row.control:
            parts = row.action.split(".", 1)
            method = parts[1] if len(parts) > 1 else ""
            if "range" in method:
                params["start"] = row.control
            elif "column" in method:
                params["column"] = row.control
            elif "activate_sheet" in method or "create_sheet" in method:
                params["name"] = row.control
            elif "row" in method and "count" not in method:
                params["row"] = int(row.control) if row.control.isdigit() else row.control
            elif "open" in method:
                params["path"] = row.page
                if row.control:
                    params["sheet"] = row.control
            else:
                params["cell"] = row.control
    else:
        if row.page and action.endswith("navigate"):
            params["url"] = row.page
        if row.control and ctrl:
            params["locator"] = {"strategy": "css", "value": ctrl.get("css", "")}
            params["control_name"] = row.control

    if row.value:
        params["value"] = row.value
    if row.condition:
        params["condition"] = row.condition
    if row.timeout != 30:
        params["timeout"] = row.timeout
    if row.retry > 0:
        params["retry"] = row.retry
        params["retry_interval"] = row.retry_interval
    if row.on_error != "stop":
        params["on_error"] = row.on_error
    if params:
        step["params"] = params
    return step


def _collect_block(rows, start, end_action="end"):
    block = []
    if start == 0:
        return block, 0
    target_indent = rows[start - 1].indent
    i = start
    while i < len(rows):
        row = rows[i]
        if row.indent <= target_indent and row.action in (end_action, "end"):
            break
        block.append(row)
        i += 1
    return block, i + 1 if i < len(rows) else i


def _collect_else_block(rows, start):
    if start >= len(rows):
        return [], start
    row = rows[start]
    if row.action == "else":
        block, new_i = _collect_block(rows, start + 1, "end")
        return block, new_i
    return [], start


def yaml_to_matrix(path, model):
    """Load YAML and populate matrix model (in-place)."""
    with open(path, "r", encoding="utf-8") as f:
        flow = yaml.safe_load(f)
    model.flow_name = flow.get("name", "")
    model.flow_desc = flow.get("description", "")
    _steps_to_rows(flow.get("steps", []), model, indent=0)


def _steps_to_rows(steps, model, indent):
    for step in steps:
        row = _step_to_row(step, indent)
        model._rows.append(row)
        if "if" in step:
            _steps_to_rows(step.get("steps", []), model, indent + 1)
            if "else" in step or "else_steps" in step:
                else_s = {"action": "else"}
                r = _step_to_row(else_s, indent)
                model._rows.append(r)
                _steps_to_rows(step.get("else_steps", []), model, indent + 1)
            end_s = {"action": "end"}
            r = _step_to_row(end_s, indent)
            model._rows.append(r)
        elif "loop" in step:
            _steps_to_rows(step.get("steps", []), model, indent + 1)
            end_s = {"action": "endloop"}
            r = _step_to_row(end_s, indent)
            model._rows.append(r)


def _step_to_row(step, indent):
    params = step.get("params", {})
    action = step.get("action", "")

    if action.startswith("excel."):
        page = params.get("path", "")
        control = (params.get("cell") or params.get("start") or
                   params.get("column") or params.get("sheet") or
                   params.get("name") or "")
    else:
        page = params.get("url") or params.get("page", "")
        control = params.get("control_name", "")

    return MatrixRow(
        indent=indent,
        page=page,
        control=control,
        action=action,
        condition=step.get("if", "") or params.get("condition", ""),
        value=str(params.get("value", "") or step.get("loop", "")),
        timeout=params.get("timeout", 30),
        retry=params.get("retry", 0),
        retry_interval=params.get("retry_interval", 1000),
        on_error=params.get("on_error", "stop"),
    )
