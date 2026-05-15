"""Matrix flow model: MatrixRow dataclass and constants."""
from dataclasses import dataclass

COL_ROWNUM = 0
COL_PAGE = 1
COL_CONTROL = 2
COL_ACTION = 3
COL_CONDITION = 4
COL_VALUE = 5
COL_TIMEOUT = 6
COL_RETRY = 7
COL_ON_ERROR = 8
COLUMN_COUNT = 9

COLUMN_HEADERS = ["#", "页面", "控件", "动作", "条件", "值", "超时(s)", "重试", "出错动作"]

LOGIC_OPERATORS = [
    "==", "!=", ">", "<", ">=", "<=",
    "contains", "not_contains", "starts_with", "ends_with",
    "is_empty", "not_empty", "is_true", "is_false",
    "in_list", "matches",
]

CONTROL_ACTIONS = [
    "click", "dblclick", "right_click", "hover",
    "fill", "clear", "select",
    "copy", "paste",
    "extract_text", "extract_attr", "extract_table",
    "scroll_to", "drag_to", "upload", "press_key",
    "check_visible", "check_hidden", "check_enabled", "check_disabled", "check_exists",
    "wait_visible", "wait_disappear",
    "navigate", "switch_frame", "accept_alert", "dismiss_alert",
]

CONTROL_FLOW = ["if", "else", "end", "loop", "endloop", "break", "continue"]

ALL_ACTIONS = CONTROL_FLOW + CONTROL_ACTIONS

ON_ERROR_OPTIONS = ["stop", "skip", "goto"]


@dataclass
class MatrixRow:
    indent: int = 0
    page: str = ""
    control: str = ""
    action: str = ""
    condition: str = ""
    value: str = ""
    timeout: int = 30
    retry: int = 0
    retry_interval: int = 1000
    on_error: str = "stop"
    screenshot: bool = False
