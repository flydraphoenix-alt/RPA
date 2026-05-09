# RPA 流程自动化系统 - L0 总体设计文档

## 1. 项目全局规则

### 规则 1：禁止污染项目根目录
- 根目录仅存放 `README.md`、`requirements.txt`、`setup.py`、`.gitignore`
- 所有代码放 `/src/`，所有文档放 `/docs/`，所有测试放 `/tests/`
- 临时文件、日志、输出数据放 `/output/`（.gitignore）

### 规则 2：测试文件管理
- 所有测试源码和测试数据必须放在 `/tests/` 目录下
- `/tests/` 下可建立子目录：`tests/data/`、`tests/fixtures/` 等
- 禁止在项目其他位置放置测试文件

### 规则 3：功能性测试文件列表
- 建立 `/docs/test_file_registry.md`，记录所有功能性测试文件及其版本
- 仅列表内的测试文件为正式测试文件，随项目维护
- 临时测试文件做到随用随删，不纳入版本管理

---

## 2. 功能描述

本项目是一个基于 Python + Playwright 的 RPA（机器人流程自动化）系统，用于自动化操作浏览器界面和 Excel 文件。核心能力包括：

- **元素拾取**：半自动扫描 Web 页面元素，鼠标悬停高亮，人工确认选择
- **脚本编写**：用 YAML 格式定义自动化流程（点击、输入、判断、循环、子流程等）
- **脚本运行**：执行 YAML 流程，支持有头浏览模式，实时监控执行状态
- **Excel 交互**：从 Excel 读取数据填入 Web 系统，从 Web 系统抓取数据写入 Excel

目标平台：Windows x86_64 + 银河麒麟 V10 SP1 ARM64。

---

## 3. GUI 功能纲领（用户视角）

以 GUI 界面功能为主线描述系统，便于与用户沟通：

### 3.1 读取界面（元素拾取器）

| 功能 | 描述 |
|------|------|
| 打开页面 | 输入 URL，Playwright 打开页面（有头模式） |
| 全量扫描 | 一键加载页面所有可交互元素（button、input、select、a、textarea 等） |
| 悬停高亮 | 在元素列表中鼠标悬停，浏览器中对应的元素红色边框闪烁高亮 |
| iframe 遍历 | 自动遍历页面内所有 iframe，一并扫描 |
| Z 轴检测 | 显示每个元素的 z-index，标记被遮挡状态 |
| 确认选择 | 点击选择元素，系统推荐最优定位策略 |
| 导出步骤 | 一键将选中元素导出为 YAML 操作步骤 |
| 元素库管理 | 保存常用元素到元素库，跨流程复用 |

**输入**：URL、页面操作
**输出**：元素列表、定位器（selector）、YAML 步骤片段

**依赖**：Playwright（浏览器驱动层）

### 3.2 编写脚本（流程编辑器）

| 功能 | 描述 |
|------|------|
| 新建流程 | 创建空 YAML 流程文件 |
| 编辑流程 | 文本编辑器编辑 YAML 流程定义 |
| 步骤插入 | 从元素库选择元素，自动生成步骤插入 YAML |
| 语法校验 | YAML 格式校验、步骤参数完整性检查 |
| 变量管理 | 定义流程级变量，支持 `${变量}` 模板语法 |
| 子流程调用 | 引用其他 YAML 流程文件作为子流程 |
| 保存/加载 | 保存到 `/flows/` 目录，加载已有流程 |

**输入**：用户编辑操作、元素库数据
**输出**：YAML 流程文件

**依赖**：元素库（`/elements/`）、YAML 解析器

### 3.3 运行脚本（执行监控）

| 功能 | 描述 |
|------|------|
| 启动执行 | 选择流程文件，启动执行 |
| 实时状态 | 显示当前执行到哪一步、步骤状态（成功/失败/执行中） |
| 暂停/继续 | 执行过程中暂停和继续 |
| 变量查看 | 实时查看变量值 |
| 日志输出 | 步骤级日志输出，显示每步操作和结果 |
| 错误处理 | 出错时显示错误信息，支持重试/跳过/终止 |
| 截图取证 | 关键步骤或出错时自动截图 |

**输入**：YAML 流程文件、输入变量、Excel 数据文件
**输出**：执行日志、截图、结果数据、输出 Excel

**依赖**：流程引擎（`core`）、浏览器操作（`browser_actions`）、Excel 操作（`excel_actions`）

### 3.4 Excel 操作

| 功能 | 描述 |
|------|------|
| 读取 Excel | 按路径/sheet/范围/列标题读取数据 |
| 写入 Excel | 新建/追加/覆盖模式写入数据 |
| 单元格操作 | 读取/写入单个单元格 |
| 模板填充 | 按模板填充数据 |

**输入**：Excel 文件路径、参数
**输出**：数据（读）或文件（写）

**依赖**：openpyxl

---

## 4. 模块定义

### 4.1 模块一览

以 GUI 功能为纲领，列出各功能涉及的模块：

| GUI 功能 | 涉及模块 | 说明 |
|----------|----------|------|
| 读取界面 | `locator/scanner.py` | 页面元素全量扫描 |
| 读取界面 | `locator/selector_builder.py` | 定位策略推荐与构建 |
| 读取界面 | `locator/element_store.py` | 元素库持久化 |
| 读取界面 | `gui/element_picker.py` | 元素拾取器界面 |
| 编写脚本 | `core/flow_parser.py` | YAML 流程解析 |
| 编写脚本 | `models/flow.py` | 流程数据模型 |
| 编写脚本 | `models/step.py` | 步骤数据模型 |
| 编写脚本 | `models/locator.py` | 定位器数据模型 |
| 编写脚本 | `models/variable.py` | 变量数据模型 |
| 编写脚本 | `gui/flow_editor.py` | 流程编辑器界面 |
| 运行脚本 | `core/flow_engine.py` | 流程执行引擎 |
| 运行脚本 | `core/step_runner.py` | 步骤调度运行 |
| 运行脚本 | `core/variable_manager.py` | 运行时变量管理 |
| 运行脚本 | `core/error_handler.py` | 错误处理与重试 |
| 运行脚本 | `actions/browser_actions.py` | 浏览器操作封装 |
| 运行脚本 | `actions/excel_actions.py` | Excel 读写封装 |
| 运行脚本 | `actions/system_actions.py` | 系统操作（延时等） |
| 运行脚本 | `gui/run_monitor.py` | 执行监控界面 |
| 运行脚本 | `gui/log_viewer.py` | 日志查看界面 |
| 公共 | `gui/main_window.py` | 主窗口（导航入口） |

### 4.2 模块职责简述

- **core/**：纯 Python，无 GUI 依赖，可独立运行
  - `flow_engine.py`：流程执行引擎，解析 YAML 并按步骤调度
  - `flow_parser.py`：YAML 解析为内存数据结构
  - `variable_manager.py`：变量定义、模板替换、作用域管理
  - `step_runner.py`：单步执行，调用 actions 层
  - `error_handler.py`：步骤错误处理、重试策略

- **actions/**：操作层，封装第三方库调用
  - `browser_actions.py`：Playwright 封装（导航、点击、输入、提取、弹窗、Z轴等）
  - `excel_actions.py`：openpyxl 封装（读写、追加、单元格、模板）
  - `system_actions.py`：系统级操作（延时、文件操作等）

- **locator/**：元素定位模块
  - `scanner.py`：注入脚本扫描页面全量元素
  - `selector_builder.py`：根据元素属性推荐最优定位策略
  - `element_store.py`：元素库 JSON 存取、跨流程复用

- **models/**：数据模型层（dataclass）
  - 定义流程、步骤、定位器、变量的数据结构

- **gui/**：PyQt5 界面层，薄封装
  - `main_window.py`：主窗口，导航到各功能模块
  - `element_picker.py`：元素拾取器面板
  - `flow_editor.py`：YAML 流程编辑器
  - `run_monitor.py`：执行监控面板
  - `log_viewer.py`：日志查看器

---

## 5. 数据定义

### 5.1 流程文件（YAML）

```yaml
name: string                    # 流程名称
description: string              # 流程描述
variables:                      # 流程级变量
  var_name:
    type: string|number|boolean|list
    default: any
steps:                          # 步骤列表
  - id: string                  # 步骤唯一标识
    action: string              # 动作类型（browser.*/excel.*/flow.*）
    params: dict                # 动作参数
    output: dict                # 输出变量映射
    on_error: dict              # 错误处理
    retry: int                  # 重试次数
    retry_interval: int         # 重试间隔(ms)
```

### 5.2 定位器（Locator）

```python
@dataclass
class Locator:
    strategy: str       # css|xpath|text|role|id|name|data-testid|aria-label
    value: str          # 定位值
    frame: str = None   # iframe 名称/索引
    window: str = None  # 窗口标识
    index: int = 0      # 匹配多个时的索引
    z_index: int = None # Z 轴层级
```

### 5.3 元素库（JSON）

```json
{
  "site_name": {
    "url": "http://example.com",
    "pages": {
      "page_name": {
        "elements": {
          "element_name": {
            "strategy": "css",
            "value": "#submit_btn",
            "frame": null,
            "description": "提交按钮",
            "last_verified": "2026-05-08"
          }
        }
      }
    }
  }
}
```

### 5.4 执行日志

```python
@dataclass
class StepLog:
    step_id: str        # 步骤 ID
    action: str         # 动作类型
    status: str         # success|failed|skipped|retrying
    start_time: float   # 开始时间戳
    duration: float     # 执行时长(ms)
    error: str = None   # 错误信息
    screenshot: str = None  # 截图路径
    variables_snapshot: dict = None  # 变量快照
```

---

## 6. 依赖与被依赖关系

### 6.1 模块依赖图

```
gui/main_window ──┬── gui/element_picker ─── locator/scanner
                   │                          locator/selector_builder
                   │                          locator/element_store
                   │
                   ├── gui/flow_editor ────── core/flow_parser
                   │                          models/*
                   │
                   ├── gui/run_monitor ────── core/flow_engine
                   │                          core/step_runner
                   │                          core/variable_manager
                   │                          core/error_handler
                   │
                   └── gui/log_viewer ─────── (读取日志文件)
```

```
core/flow_engine ─── core/step_runner ──┬── actions/browser_actions ── Playwright
                                        ├── actions/excel_actions ──── openpyxl
                                        └── actions/system_actions
```

### 6.2 被依赖关系

| 被依赖项 | 被谁依赖 |
|----------|----------|
| Playwright | actions/browser_actions |
| openpyxl | actions/excel_actions |
| PyQt5 | gui/* |
| pyyaml | core/flow_parser |
| Pillow | actions/browser_actions (截图) |

### 6.3 第三方依赖清单

| 包 | 版本约束 | Windows | Linux ARM64 | 说明 |
|---|---|---|---|---|
| Python | >=3.9,<3.10 | 官方安装 | 系统包 python3.9 | 版本保持一致 |
| PyQt5 | >=5.15 | pip wheel | apt python3-pyqt5 | ARM64 用系统包 |
| playwright | >=1.40 | pip | pip | 自动下载 Chromium |
| openpyxl | >=3.1 | pip | pip | 纯 Python |
| pyyaml | >=6.0 | pip | pip | 纯 Python |
| Pillow | >=10.0 | pip wheel | pip | 截图处理 |

---

## 7. 目录结构

```
rpa_project/
├── src/
│   ├── core/                    # 核心引擎层（纯Python，无GUI依赖）
│   ├── actions/                  # 操作层
│   ├── locator/                  # 元素定位模块
│   ├── models/                   # 数据模型
│   └── gui/                      # GUI层（PyQt5，可替换）
│
├── tests/                        # 所有测试（源码+数据，子目录分类）
│   ├── test_flow_parser.py
│   ├── test_browser_actions.py
│   ├── test_excel_actions.py
│   ├── test_flow_engine.py
│   ├── data/                     # 测试数据
│   └── fixtures/                 # 测试固件
│
├── flows/                        # YAML 流程文件
├── elements/                     # 元素库存储
├── config/                       # 配置文件
├── docs/                         # 所有文档
│   ├── architecture.md
│   ├── flow_definition.md
│   ├── deployment.md
│   ├── element_picker_guide.md
│   └── test_file_registry.md    # 功能性测试文件列表及版本
│
├── deps/                         # 离线依赖库
│   ├── windows/                  # Windows .whl 包
│   └── linux/                   # Linux ARM64 .whl 包
│
├── output/                       # 运行输出（日志、截图、结果文件）.gitignore
├── .venv/                        # 虚拟环境 .gitignore
├── requirements.txt
├── setup.py
└── README.md                     # 仅 README 在根目录
```

---

## 8. 部署策略

### Windows 部署
```bash
# 1. 虚拟环境
python -m venv .venv
.venv\Scripts\activate

# 2. 安装 Python 依赖
pip install -r requirements.txt

# 3. 安装 Playwright 库（不需要 install chromium）
pip install playwright

# 4. 设置 Chromium（选一种）
# 方式A: 从 Playwright 缓存复制（需要先在其他机器上下载过）
python setup_browser.py offline

# 方式B: 在线下载 Chromium 到 deps/
python setup_browser.py install

# 方式C: 手动放置（从其他机器复制 chrome-win64 到 deps/chromium/windows/）

# 5. 运行
python main.py
```

### 银河麒麟 V10 SP1 ARM64 部署
```bash
# 1. 系统依赖
sudo apt install python3 python3-pyqt5 python3-venv

# 2. 虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 3. 安装 Python 依赖（离线）
pip install --no-index --find-links=deps/linux/ -r requirements.txt

# 4. 安装 Playwright
pip install playwright

# 5. 设置 Chromium（选一种）
# 方式A: 在线下载 Linux ARM64 版本
python setup_browser.py install

# 方式B: 离线复制（从有网的 ARM64 机器，运行 playwright install chromium 后）
python setup_browser.py offline

# 方式C: 手动放置 ARM64 Chromium 到 deps/chromium/linux-arm64/

# 6. 运行
python main.py
```

### Chromium 路径解析优先级

`browser_config.py` 按以下顺序查找 Chromium：
1. `config/config.yaml` 中显式指定的 `chromium_path`
2. `deps/chromium/<platform>/` 目录
3. Playwright 默认缓存目录
4. 系统 PATH

### 离线部署
- `/deps/windows/` 和 `/deps/linux/` 预下载 Python wheel 包
- `deps/chromium/windows/` 和 `deps/chromium/linux-arm64/` 预下载 Chromium
- PyQt5 在 ARM64 上使用系统包 `python3-pyqt5`
- 使用 `python setup_browser.py info` 查看当前平台和 Chromium 状态