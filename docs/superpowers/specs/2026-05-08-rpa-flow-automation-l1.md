# RPA 流程自动化系统 - L1 实现细节文档

## 1. 读取界面（元素拾取器）实现细节

### 1.1 实现流程

```
用户输入URL → Playwright打开页面 → 注入扫描脚本 
    → 收集全量元素数据 → 展示在PyQt5树状列表
    → 用户浏览列表/悬停 → 发送高亮指令到Playwright 
    → 浏览器内元素红色边框闪烁 → 用户确认选择
    → 推荐定位策略 → 保存到元素库/导出YAML步骤
```

### 1.2 接口函数

#### scanner.py - 页面元素扫描器

```python
class PageScanner:
    def __init__(self, page: Page):
        """初始化扫描器
        
        参数:
            page: Playwright Page 对象
        """

    async def scan_all_elements(self) -> list[dict]:
        """扫描页面所有可交互元素
        
        注入JS脚本，遍历页面所有 iframe，
        收集每个可交互元素的: tag, type, id, name, class,
        placeholder, text, xpath, css_selector, bounding_box,
        z_index, visible, enabled, aria_label, data_testid
        
        返回: 元素信息列表
        """

    async def highlight_element(self, locator: dict) -> None:
        """在浏览器中高亮指定元素
        
        注入JS，为目标元素添加红色闪烁边框。
        3秒后自动移除高亮。
        
        参数:
            locator: 定位器信息 dict
        """

    async def remove_highlight(self, locator: dict) -> None:
        """移除元素高亮"""

    async def get_element_z_index(self, locator: dict) -> int:
        """获取元素 Z-index 值"""

    async def check_element_visible(self, locator: dict) -> dict:
        """检查元素是否可见且不被遮挡
        
        返回: {
            'visible': bool,
            'obscured': bool,
            'obscured_by': list[str],  # 遮挡元素的selector
            'z_index': int
        }
        """
```

**Playwright 官方 API 参考**：
- `page.evaluate_handle()` — 在页面上下文中执行 JS，用于注入扫描脚本
- `page.frames` — 获取页面所有 frame，用于遍历 iframe
- `page.query_selector_all()` — CSS 选择器查询元素
- `locator.highlight()` — Playwright 内置高亮 API（调试用）

#### selector_builder.py - 定位策略推荐

```python
class SelectorBuilder:
    LOCATOR_PRIORITY = [
        'id',           # 最优先
        'data-testid',
        'name',
        'aria-label',
        'css',
        'text',
        'xpath',        # 兜底
    ]

    def recommend_selector(self, element_info: dict) -> list[dict]:
        """根据元素属性推荐定位策略，按优先级排序
        
        参数:
            element_info: 扫描得到的元素信息
        
        返回: [{
            'strategy': 'css',
            'value': '#submit_btn',
            'confidence': 'high',
            'reason': '元素有唯一 id'
        }, ...]
        """

    def build_playwright_locator(self, selector: dict) -> str:
        """将选择器信息转为 Playwright locator 字符串
        
        参数:
            selector: {'strategy': 'css', 'value': '#btn'}
        
        返回: Playwright locator 字符串，如:
            CSS: '#btn'
            XPath: '//button[@id="btn"]'
            Text: 'Submit'
            Role: 'button[name="Submit"]'
        """
```

**Playwright 官方定位器 API**：
- `page.locator(selector)` — 通用定位器
- `page.get_by_role(role, name=)` — 角色定位
- `page.get_by_text(text)` — 文本定位
- `page.get_by_test_id(id)` — test-id 定位
- `page.get_by_label(label)` — 标签定位
- `page.get_by_placeholder(text)` — 占位符定位

#### element_store.py - 元素库管理

```python
class ElementStore:
    def __init__(self, store_path: str = "./elements/"):
        """初始化元素库
    
        参数:
            store_path: 元素库存储目录
        """

    def save_element(self, site: str, page: str, 
                     element_name: str, element_data: dict) -> None:
        """保存元素到元素库
    
        参数:
            site: 站点名称
            page: 页面名称
            element_name: 元素名称
            element_data: {strategy, value, frame, description, ...}
        """

    def load_element(self, site: str, page: str, 
                     element_name: str) -> dict:
        """从元素库加载元素"""

    def list_elements(self, site: str, page: str = None) -> list[dict]:
        """列出指定站点/页面的所有元素"""

    def delete_element(self, site: str, page: str, 
                       element_name: str) -> None:
        """删除元素"""

    def export_to_yaml_step(self, site: str, page: str,
                           element_name: str, action: str,
                           value: str = "") -> str:
        """导出为 YAML 步骤片段字符串"""
```

---

## 2. 编写脚本（流程编辑器）实现细节

### 2.1 实现流程

```
用户打开编辑器 → 加载/新建YAML文件 
    → 用户编辑YAML文本（语法高亮）
    → 实时语法校验 → 参数完整性检查
    → 从元素库选择元素 → 自动生成步骤 → 插入YAML
    → 保存文件到 /flows/ 目录
```

### 2.2 接口函数

#### flow_parser.py - YAML 流程解析

```python
class FlowParser:
    def parse_file(self, file_path: str) -> FlowDefinition:
        """解析 YAML 流程文件为内存数据结构
    
        参数:
            file_path: YAML 文件路径
        
        返回: FlowDefinition 对象（含 name, description, variables, steps）
        
        异常: FlowParseError — YAML 格式错误或字段缺失
        """

    def parse_string(self, yaml_string: str) -> FlowDefinition:
        """解析 YAML 字符串"""

    def validate(self, flow: FlowDefinition) -> list[str]:
        """校验流程定义的完整性
    
        检查:
        - 步骤 id 唯一性
        - 必需参数完整性
        - 变量引用有效性
        - action 类型合法性
        - 循环/分支嵌套正确性
        
        返回: 错误信息列表，空列表表示通过
        """

    def to_yaml(self, flow: FlowDefinition) -> str:
        """将 FlowDefinition 序列化为 YAML 字符串"""
```

#### models/flow.py - 流程数据模型

```python
@dataclass
class FlowDefinition:
    name: str
    description: str = ""
    variables: dict[str, Variable] = field(default_factory=dict)
    steps: list[Step] = field(default_factory=list)

@dataclass
class Variable:
    name: str
    type: str                    # string|number|boolean|list
    default: Any = None

@dataclass
class Step:
    id: str
    action: str                  # browser.*/excel.*/flow.*/system.*
    params: dict = field(default_factory=dict)
    output: dict = field(default_factory=dict)
    on_error: dict = None
    retry: int = 0
    retry_interval: int = 1000
    steps: list[Step] = field(default_factory=list)  # 嵌套步骤（循环/分支）

@dataclass
class Locator:
    strategy: str                # css|xpath|text|role|id|name|data-testid|aria-label
    value: str
    frame: str = None
    window: str = None
    index: int = 0
    z_index: int = None
```

---

## 3. 运行脚本（执行引擎）实现细节

### 3.1 实现流程

```
加载YAML → 解析为FlowDefinition → 初始化变量 
    → 按步骤顺序执行:
        ├── browser.* → 调用 browser_actions
        ├── excel.*   → 调用 excel_actions
        ├── flow.if   → 条件判断，分支执行
        ├── flow.loop → 循环执行子步骤
        ├── flow.call → 调用子流程
        └── system.*  → 系统操作
    → 每步记录日志 → 错误时按策略处理
    → 执行完毕，输出结果
```

### 3.2 接口函数

#### flow_engine.py - 流程执行引擎

```python
class FlowEngine:
    def __init__(self, config: dict = None):
        """初始化引擎
    
        参数:
            config: 全局配置（超时时间、截图开关等）
        """

    async def run_flow(self, flow_path: str, 
                       variables: dict = None) -> FlowResult:
        """执行流程文件
    
        参数:
            flow_path: YAML 流程文件路径
            variables: 外部传入变量（覆盖流程默认变量）
        
        返回: FlowResult — 执行结果（状态、日志、截图、输出变量）
        """

    async def run_flow_from_def(self, flow: FlowDefinition,
                                 variables: dict = None) -> FlowResult:
        """从 FlowDefinition 对象执行"""

    def pause(self) -> None:
        """暂停执行"""

    def resume(self) -> None:
        """继续执行"""

    def stop(self) -> None:
        """终止执行"""

    def get_current_step(self) -> Step:
        """获取当前执行步骤"""

    def get_variables(self) -> dict:
        """获取当前所有变量值"""

    def get_logs(self) -> list[StepLog]:
        """获取执行日志"""
```

#### step_runner.py - 步骤运行器

```python
class StepRunner:
    def __init__(self, browser_actions: BrowserActions,
                 excel_actions: ExcelActions,
                 variable_manager: VariableManager,
                 error_handler: ErrorHandler):
        """初始化步骤运行器"""

    async def run_step(self, step: Step, 
                       context: dict) -> StepResult:
        """执行单个步骤
    
        根据 step.action 前缀路由到对应的 actions 模块:
        - browser.* → browser_actions
        - excel.* → excel_actions
        - flow.* → 流程控制（if/loop/call）
        - system.* → system_actions
        
        参数:
            step: 步骤定义
            context: 执行上下文（当前变量、页面等）
        
        返回: StepResult — 步骤结果
        """

    async def run_steps(self, steps: list[Step],
                        context: dict) -> list[StepResult]:
        """顺序执行步骤列表"""
```

#### variable_manager.py - 变量管理器

```python
class VariableManager:
    def __init__(self):
        """初始化变量管理器"""

    def set_variable(self, name: str, value: Any) -> None:
        """设置变量值"""

    def get_variable(self, name: str) -> Any:
        """获取变量值"""

    def resolve_template(self, template: str) -> str:
        """解析 ${变量} 模板字符串
    
        例如: "${excel_path}" → "./data/采购单.xlsx"
        支持嵌套: "${row.供应商}" → "XX公司"
        """

    def push_scope(self) -> None:
        """进入新作用域（循环/子流程）"""

    def pop_scope(self) -> None:
        """退出作用域"""

    def set_from_output(self, output_map: dict, result: dict) -> None:
        """将步骤输出映射到变量
    
        例如: output: {data: suppliers} 
        → variables['suppliers'] = result['data']
        """
```

#### error_handler.py - 错误处理

```python
class ErrorHandler:
    async def handle_error(self, step: Step, error: Exception,
                          context: dict) -> ErrorAction:
        """处理步骤执行错误
    
        根据步骤定义的 on_error 和 retry 策略决定:
        - retry: 重试 N 次后放弃
        - skip: 跳过当前步骤
        - abort: 终止整个流程
        - call: 调用错误处理子流程
        
        返回: ErrorAction 枚举 (RETRY/SKIP/ABORT/CALL)
        """
```

---

## 4. 浏览器操作实现细节

### 4.1 browser_actions.py

```python
class BrowserActions:
    def __init__(self, config: dict = None):
        """初始化浏览器操作
    
        参数:
            config: 浏览器配置（headless、timeout等）
        - 启动 Playwright
        - 创建 Browser 和 Context
        - 创建初始 Page
        """

    async def navigate(self, url: str, 
                       wait_until: str = "networkidle") -> None:
        """导航到指定 URL
        
        Playwright API: page.goto(url, wait_until=)
        官方文档: https://playwright.dev/python/docs/api/class-page#page-goto
        """

    async def click(self, locator: dict, 
                    wait_after: int = 0,
                    force_z_index: bool = False,
                    clear_overlay: bool = False,
                    overlay_strategy: dict = None,
                    **kwargs) -> None:
        """点击元素
        
        Playwright API: locator.click()
        官方文档: https://playwright.dev/python/docs/api/class-locator#locator-click
        """

    async def fill(self, locator: dict, value: str,
                   clear_first: bool = True, **kwargs) -> None:
        """输入文本
        
        Playwright API: locator.fill(value)
        官方文档: https://playwright.dev/python/docs/api/class-locator#locator-fill
        """

    async def select_option(self, locator: dict, 
                           value: str = None,
                           label: str = None, **kwargs) -> None:
        """下拉选择
        
        Playwright API: locator.select_option(value/label=)
        官方文档: https://playwright.dev/python/docs/api/class-locator#locator-select-option
        """

    async def wait(self, locator: dict = None, 
                   timeout: int = 30000,
                   state: str = "visible", **kwargs) -> None:
        """等待元素状态
        
        Playwright API: locator.wait_for(state=, timeout=)
        官方文档: https://playwright.dev/python/docs/api/class-locator#locator-wait-for
        """

    async def extract(self, locator: dict,
                      extract_type: str = "text",
                      columns: list[str] = None, **kwargs) -> dict:
        """提取页面数据
        
        extract_type:
        - "text": 提取元素文本 → locator.text_content()
        - "attribute": 提取属性 → locator.get_attribute()
        - "table": 提取表格数据 → JS 注入
        - "all_text": 提取所有匹配元素文本 → locator.all_text_contents()
        """

    async def check_state(self, locator: dict,
                          exists: bool = None,
                          visible: bool = None, **kwargs) -> dict:
        """检查元素状态
        
        返回: {'exists': bool, 'visible': bool, 'enabled': bool, 'z_index': int}
        """

    async def dialog_handle(self, dialog_type: str,
                           action: str = "accept",
                           input_value: str = "") -> None:
        """处理原生弹窗 (alert/confirm/prompt)
        
        Playwright API: page.on("dialog", handler)
        官方文档: https://playwright.dev/python/docs/api/class-page#page-event-dialog
        """

    async def popup_handle(self, action: str = "wait_for_new",
                           timeout: int = 5000) -> dict:
        """处理弹出窗口
        
        Playwright API: page.wait_for_event("popup")
        官方文档: https://playwright.dev/python/docs/api/class-page#page-wait-for-event
        """

    async def window_switch(self, handle: str = None,
                           match_url: str = None,
                           match_title: str = None,
                           action: str = "switch_to") -> None:
        """切换窗口
        
        Playwright API: browser_context.pages, page.bring_to_front()
        官方文档: https://playwright.dev/python/docs/api/class-browsercontext#browser-context-pages
        """

    async def frame_select(self, name: str = None,
                          locator: dict = None,
                          index: int = None,
                          action: str = "enter") -> None:
        """选择 iframe
        
        action=enter: 进入 iframe, action=exit: 回到主页面
        
        Playwright API: page.frame(name=)/page.frame_locator()
        官方文档: https://playwright.dev/python/docs/api/class-page#page-frame
        """

    async def take_screenshot(self, path: str = None) -> str:
        """截图
        
        Playwright API: page.screenshot(path=)
        官方文档: https://playwright.dev/python/docs/api/class-page#page-screenshot
        """

    async def close(self) -> None:
        """关闭浏览器，释放资源
        
        Playwright API: browser.close()
        """
```

---

## 5. Excel 操作实现细节

### 5.1 excel_actions.py

```python
class ExcelActions:
    def __init__(self):
        """初始化 Excel 操作"""

    async def read(self, path: str, sheet: str,
                   range: str = None,
                   headers: bool = True,
                   columns: list[str] = None,
                   **kwargs) -> list[dict]:
        """读取 Excel 数据
        
        openpyxl API:
        - openpyxl.load_workbook(path) → Workbook
        - workbook[sheet_name] → Worksheet
        - worksheet.iter_rows(min_row=, max_row=, values_only=True)
        
        返回: 以列标题为 key 的字典列表
        [{'供应商': 'XX公司', '金额': 1000}, ...]
        
        官方文档: https://openpyxl.readthedocs.io/en/stable/usage.html#reading-from-a-file
        """

    async def cell_read(self, path: str, sheet: str,
                       cell: str = None,
                       row: int = None, column: int = None,
                       **kwargs) -> Any:
        """读取单个单元格
        
        openpyxl API:
        - worksheet[cell] → Cell
        - worksheet.cell(row=, column=) → Cell
        - cell.value → 值
        """

    async def write(self, path: str, sheet: str,
                    data: list[dict],
                    headers: list[str] = None,
                    mode: str = "overwrite",
                    **kwargs) -> None:
        """写入 Excel 数据
        
        mode:
        - "create": 创建新文件
        - "append": 追加到已有文件
        - "overwrite": 覆盖已有 sheet
        
        openpyxl API:
        - openpyxl.Workbook() → 新建
        - openpyxl.load_workbook(path) → 打开已有
        - worksheet.append(row_values)
        - workbook.save(path)
        """

    async def cell_write(self, path: str, sheet: str,
                        cell: str = None,
                        row: int = None,
                        column: int = None,
                        value: Any = None, **kwargs) -> None:
        """写入单个单元格
        
        openpyxl API:
        - worksheet[cell] = value
        - worksheet.cell(row=, column=, value=)
        """

    async def get_sheet_names(self, path: str) -> list[str]:
        """获取所有 sheet 名称
        
        openpyxl API: workbook.sheetnames
        """

    async def create_sheet(self, path: str, 
                          sheet_name: str) -> None:
        """创建新 sheet
        
        openpyxl API: workbook.create_sheet(title=)
        """
```

---

## 6. 系统操作实现细节

### 6.1 system_actions.py

```python
class SystemActions:
    @staticmethod
    async def wait(milliseconds: int) -> None:
        """等待指定毫秒"""

    @staticmethod
    async def log(message: str, level: str = "info") -> None:
        """记录日志"""

    @staticmethod
    async def set_variable(name: str, value: Any) -> None:
        """设置变量（在流程中使用）"""
```

---

## 7. 流程控制实现细节

### 7.1 flow 控制步骤

```python
class FlowControlActions:
    async def if_action(self, condition: str,
                        then_steps: list[Step],
                        else_steps: list[Step] = None,
                        context: dict = None) -> None:
        """条件分支
        
        condition 支持:
        - 变量比较: "${var1} == 'value'"
        - 数值比较: "${count} > 10"
        - 布尔判断: "${is_logged_in} == true"
        - 包含判断: "'text' in ${list_var}"
        
        使用 ast.literal_eval + 自定义安全运算符解析，
        禁止 eval()，支持 ==, !=, >, <, >=, <=, in, and, or, not
        """

    async def loop_action(self, items: list = None,
                          count: int = None,
                          var_name: str = "item",
                          max_iterations: int = 1000,
                          steps: list[Step] = None,
                          context: dict = None) -> None:
        """循环
        
        items 模式: 遍历列表中的每一项
        count 模式: 循环指定次数
        max_iterations: 安全上限，防止无限循环
        """

    async def call_action(self, flow: str,
                          params: dict = None,
                          context: dict = None) -> FlowResult:
        """调用子流程
        
        参数:
            flow: 子流程名称或文件路径
            params: 传入子流程的参数
        
        创建新作用域，执行子流程，返回后合并输出变量
        """
```

---

## 8. GUI 层实现细节

### 8.1 main_window.py - 主窗口

```python
class MainWindow(QMainWindow):
    def __init__(self):
        """主窗口，功能导航入口
    
        界面布局:
        - 左侧: 功能导航栏（元素拾取、流程编辑、执行监控、日志）
        - 右侧: 各功能面板（根据导航切换）
        - 底部: 状态栏（执行状态、当前步骤）
        """

    def show_element_picker(self) -> None:
        """切换到元素拾取面板"""

    def show_flow_editor(self) -> None:
        """切换到流程编辑面板"""

    def show_run_monitor(self) -> None:
        """切换到执行监控面板"""

    def show_log_viewer(self) -> None:
        """切换到日志查看面板"""
```

### 8.2 element_picker.py - 元素拾取器面板

```python
class ElementPicker(QWidget):
    def __init__(self, scanner: PageScanner):
        """元素拾取器界面
    
        布局:
        - 顶部: URL 输入栏 + 扫描按钮
        - 左侧: 树状元素列表（按 iframe > 区域 > 元素 分组）
        - 右侧: 元素详情（属性列表、推荐定位策略）
        - 底部: 操作栏（确认选择、保存到元素库、导出YAML）
        """

    async def on_url_entered(self, url: str) -> None:
        """URL 输入后，打开页面并扫描"""

    async def on_scan_clicked(self) -> None:
        """点击扫描按钮，全量扫描页面元素"""

    def on_element_hovered(self, element_info: dict) -> None:
        """列表元素悬停，高亮浏览器中对应元素"""

    def on_element_clicked(self, element_info: dict) -> None:
        """左侧列表点击，右侧显示详细属性和推荐定位器"""

    def on_confirm_selection(self) -> None:
        """确认选择，保存到元素库"""

    def on_export_yaml(self) -> None:
        """一键导出为 YAML 步骤片段"""
```

### 8.3 flow_editor.py - 流程编辑器

```python
class FlowEditor(QWidget):
    def __init__(self):
        """YAML 流程编辑器
    
        布局:
        - 顶部: 文件操作（新建、打开、保存、另存）
        - 左侧: YAML 文本编辑器（带语法高亮）
        - 右侧: 辅助面板（元素库快速插入、变量列表、步骤模板）
        - 底部: 校验结果栏
        """

    def on_text_changed(self) -> None:
        """文本变更时实时校验 YAML 语法"""

    def on_insert_from_element_store(self) -> None:
        """从元素库选择元素，自动生成步骤插入"""

    def on_validate(self) -> None:
        """手动触发完整校验"""

    def on_save(self, path: str) -> None:
        """保存流程文件"""
```

### 8.4 run_monitor.py - 执行监控面板

```python
class RunMonitor(QWidget):
    def __init__(self, engine: FlowEngine):
        """执行监控界面
    
        布局:
        - 顶部: 流程选择、启动/暂停/停止按钮
        - 左侧: 步骤列表（显示每步状态：待执行/执行中/成功/失败/跳过）
        - 右侧: 当前步骤详情（参数、输出、错误信息）
        - 底部: 变量查看区 + 日志输出区
        """

    def on_start_clicked(self, flow_path: str,
                         variables: dict = None) -> None:
        """启动流程执行"""

    def on_pause_clicked(self) -> None:
        """暂停执行"""

    def on_resume_clicked(self) -> None:
        """继续执行"""

    def on_stop_clicked(self) -> None:
        """终止执行"""

    def on_step_completed(self, step_log: StepLog) -> None:
        """步骤完成回调，更新界面"""

    def on_step_failed(self, step_log: StepLog) -> None:
        """步骤失败回调，显示错误信息"""

    def on_flow_completed(self, result: FlowResult) -> None:
        """流程完成回调"""
```

---

## 9. 关键数据流

### 9.1 元素拾取数据流

```
用户输入URL 
    → scanner.scan_all_elements() 
    → [{tag, id, css, xpath, z_index, ...}, ...]
    → 展示在 PyQt5 树状列表
    → 用户悬停 → scanner.highlight_element()
    → 用户确认 → selector_builder.recommend_selector()
    → 保存: element_store.save_element()
    → 或导出: element_store.export_to_yaml_step()
```

### 9.2 流程执行数据流

```
FlowEngine.run_flow(path)
    → FlowParser.parse_file(path)
    → FlowDefinition {steps: [...], variables: {...}}
    → 变量初始化: VariableManager.set_variable()
    → 遍历 steps:
        → StepRunner.run_step(step, context)
        → 根据 action 前缀路由:
            browser.* → BrowserActions.*
            excel.* → ExcelActions.*
            flow.* → FlowControlActions.*
            system.* → SystemActions.*
        → VariableManager.resolve_template() 解析 ${} 变量
        → 变量替换后执行
        → StepLog 记录
        → 错误处理: ErrorHandler.handle_error()
    → FlowResult 返回
```

### 9.3 变量作用域数据流

```
flow.if / flow.loop / flow.call
    → VariableManager.push_scope()  # 新作用域
    → 执行子步骤
    → VariableManager.pop_scope()   # 退出作用域（局部变量销毁）
    → 输出变量合并到父作用域
```