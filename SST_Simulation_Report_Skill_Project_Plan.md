# SST 仿真参数扫描与测试报告自动化 Skill 项目计划

> 项目定位：面向 SST（Solid State Transformer，固态变压器）系统级仿真验证流程，开发一个 Python-only 的 AI Skill MVP，用于完成参数扫描配置解析、参数边界校验、Mock 仿真数据生成、结果 KPI 计算、异常工况识别、标准化报告生成和 Eval 回归测试。
>
> 当前约束：本地无 MATLAB / Simulink / PLECS 环境，因此第一阶段不接真实仿真软件，而是用 Python 构建工具无关的数据处理与报告生成闭环。后续如具备工程软件环境，再通过 adapter 层接入 MATLAB / PLECS / PSIM / PSCAD。

---

## 0. 给 AI Agent 的总任务说明

你需要帮助我从零搭建一个名为 `sst-simulation-report-skill` 的项目。该项目不是单纯写 Prompt，而是一个可执行、可测试、可迭代的 Skill 工程资产。

项目核心目标：

1. 设计并编写 `SKILL.md`，明确该 Skill 的触发条件、输入、工作流、边界、安全规则、验收标准和 Eval 方式。
2. 使用 Python 实现一套端到端流水线：
   - 读取参数扫描配置；
   - 生成 case matrix；
   - 校验参数边界；
   - 生成 Mock SST 仿真结果；
   - 解析结果数据；
   - 计算 KPI；
   - 根据规则判定 Pass / Warning / Fail；
   - 生成测试报告和工程师复核清单。
3. 使用 pytest 和 eval cases 验证该 Skill 的稳定性。
4. 所有结论必须保留工程师复核边界，不能把 Mock 仿真结果当作真实工程结论。

---

## 1. 项目背景与业务需求

### 1.1 业务场景

SST 研发中，系统级仿真和参数扫描是高频工作。工程师通常需要围绕已有 Simulink / PLECS / PSIM / PSCAD 模型修改参数、运行仿真、导出波形、计算指标、整理报告。

典型人工流程：

```text
打开已有仿真模型
→ 修改一组参数
→ 运行仿真
→ 导出波形 / 日志 / CSV / MAT
→ 手动计算效率、纹波、过冲、稳态误差、峰值电流、温升等指标
→ 手动截图 / 整理表格 / 写报告
→ 换下一组参数重复执行
```

### 1.2 传统痛点

1. **耗时长**：大量时间花在参数复制、数据整理、报告编写上。
2. **易出错**：参数单位、工况编号、文件路径、截图位置、报告表格容易错。
3. **不可追溯**：某个异常结论对应哪个 case、哪个结果文件、哪个阈值，人工报告中经常不清楚。
4. **复用差**：每个工程师的报告格式和指标口径不一致。
5. **难以自动回归**：无法快速判断新增模型版本是否导致旧工况退化。

### 1.3 Skill 引入目标

构建一个 `SST Simulation Report Skill`，将重复的仿真后处理流程标准化：

```text
参数配置 → case matrix → 参数边界校验 → 仿真结果读取 / Mock 生成 → KPI 计算 → 异常识别 → 报告生成 → Eval 回归
```

第一版不替代真实仿真软件，只完成可独立运行的 Python MVP。

---

## 2. 项目范围

### 2.1 本期要做

本期目标是完成 **V1：Python Mock + Result Analyzer + Eval Harness**。

需要实现：

1. Skill 目录结构；
2. `SKILL.md`；
3. YAML / CSV 配置解析；
4. 参数扫描 case 生成；
5. 参数边界校验；
6. Mock SST 仿真结果生成；
7. KPI 计算；
8. 规则检查；
9. Markdown 报告生成；
10. pytest 单元测试；
11. eval 用例与 eval 报告；
12. 后续真实仿真软件 adapter 预留接口。

### 2.2 本期不做

明确不要做：

1. 不从零设计 SST 拓扑；
2. 不自动修改保护逻辑；
3. 不自动判断高压绝缘、EMC、热可靠性是否最终合格；
4. 不接真实 MATLAB / Simulink / PLECS 环境；
5. 不把 Mock 仿真数据作为真实工程结论；
6. 不覆盖真实工程模型或生产文件；
7. 不执行任何外部系统写操作。

---

## 3. 技术路线

### 3.1 总体路线

```text
Phase 0：项目初始化
Phase 1：Skill 设计文档与目录结构
Phase 2：配置 schema 与样例数据
Phase 3：参数扫描与边界校验
Phase 4：Mock SST 仿真数据生成
Phase 5：KPI 计算与规则检查
Phase 6：报告生成
Phase 7：测试与 Eval
Phase 8：文档完善与简历材料沉淀
Phase 9：预留真实仿真软件 adapter
```

### 3.2 核心数据流

```text
examples/sweep_config.yaml
        ↓
scripts/generate_cases.py
        ↓
outputs/cases.csv
        ↓
scripts/validate_parameters.py
        ↓
outputs/validated_cases.csv + outputs/invalid_cases.csv
        ↓
scripts/simulate_sst_mock.py
        ↓
outputs/results/{case_id}/result.csv
        ↓
scripts/compute_kpis.py
        ↓
outputs/kpi_summary.csv
        ↓
scripts/check_rules.py
        ↓
outputs/rule_check.csv + outputs/review_items.csv
        ↓
scripts/generate_report.py
        ↓
outputs/report.md
```

---

## 4. 推荐目录结构

AI Agent 需要按以下结构创建项目：

```text
sst-simulation-report-skill/
├── SKILL.md
├── README.md
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── references/
│   ├── sst_kpi_definitions.md
│   ├── parameter_boundaries.md
│   ├── safety_rules.md
│   └── engineer_questions.md
├── schemas/
│   ├── sweep_config.schema.json
│   ├── parameter_bounds.schema.json
│   ├── kpi_rules.schema.json
│   ├── result_schema.json
│   └── report_schema.json
├── templates/
│   ├── report_template.md
│   └── review_checklist.md
├── examples/
│   ├── sweep_config.yaml
│   ├── parameter_bounds.yaml
│   ├── kpi_rules.yaml
│   └── sample_results/
├── scripts/
│   ├── __init__.py
│   ├── generate_cases.py
│   ├── validate_parameters.py
│   ├── simulate_sst_mock.py
│   ├── parse_results.py
│   ├── compute_kpis.py
│   ├── check_rules.py
│   ├── generate_report.py
│   └── run_pipeline.py
├── adapters/
│   ├── __init__.py
│   ├── base_adapter.py
│   ├── mock_adapter.py
│   ├── matlab_adapter_stub.py
│   ├── plecs_adapter_stub.py
│   ├── psim_adapter_stub.py
│   └── pscad_adapter_stub.py
├── evals/
│   ├── cases.jsonl
│   ├── expected_outputs/
│   ├── run_evals.py
│   └── eval_notes.md
├── tests/
│   ├── test_generate_cases.py
│   ├── test_validate_parameters.py
│   ├── test_simulate_sst_mock.py
│   ├── test_compute_kpis.py
│   ├── test_rule_checker.py
│   └── test_pipeline.py
└── outputs/
    └── .gitkeep
```

---

## 5. 分阶段执行计划

## Phase 0：项目初始化

### 目标

搭建基础 Python 项目环境。

### AI Agent 执行步骤

1. 创建项目目录 `sst-simulation-report-skill/`。
2. 创建 `requirements.txt`。
3. 创建 `.gitignore`。
4. 创建基础目录结构。
5. 初始化 README。

### 推荐依赖

```text
pandas
numpy
pyyaml
jsonschema
jinja2
matplotlib
pytest
python-dateutil
```

### 验收标准

1. 项目目录完整；
2. `pip install -r requirements.txt` 能成功；
3. `pytest` 可执行，即使暂时没有测试；
4. README 能说明项目目标、运行方式和安全边界。

---

## Phase 1：编写 SKILL.md

### 目标

将 Skill 的触发、边界、输入、工作流、工具、输出、验收和安全规则写清楚。

### AI Agent 执行步骤

1. 创建 `SKILL.md`。
2. 按以下章节编写：
   - Purpose
   - When to use
   - When not to use
   - Inputs / Preconditions
   - Workflow
   - Tools / Scripts / Knowledge Sources
   - Output Format
   - Acceptance Criteria
   - Failure Handling
   - Safety Rules
   - Evaluation Notes
3. 在 `When not to use` 中明确：不得从零设计 SST，不得自动批准安全关键结论。
4. 在 `Safety Rules` 中明确：Mock 结果仅用于 Skill 流程测试。

### SKILL.md 核心内容要求

```text
该 Skill 用于 SST 仿真参数扫描和结果报告自动化。
它可以读取参数表、生成 case、解析或生成结果、计算 KPI、标记异常、输出报告。
它不能替代工程师做最终工程判断。
```

### 验收标准

1. `SKILL.md` 能让 AI Agent 判断何时调用该 Skill；
2. 包含正向触发和负向边界；
3. 包含输入缺失时的追问策略；
4. 包含失败处理；
5. 包含 Eval 方法。

---

## Phase 2：配置 schema 与样例数据

### 目标

定义 Skill 的输入配置格式，准备可运行样例。

### 需要创建的文件

```text
examples/sweep_config.yaml
examples/parameter_bounds.yaml
examples/kpi_rules.yaml
schemas/sweep_config.schema.json
schemas/parameter_bounds.schema.json
schemas/kpi_rules.schema.json
```

### `sweep_config.yaml` 示例

```yaml
project:
  name: "sst_dab_mock_test"
  topology: "DAB"
  target_vout_v: 800
  sample_rate_hz: 10000
  duration_s: 0.1

parameters:
  vin_v: [600, 700, 800]
  load_kw: [50, 100, 150]
  switching_freq_hz: [20000, 50000]
  phase_shift_deg: [10, 20, 30]
  dead_time_ns: [100, 200]
  leakage_inductance_uh: [20, 40]
```

### `parameter_bounds.yaml` 示例

```yaml
vin_v:
  min: 500
  max: 900
  unit: "V"
load_kw:
  min: 10
  max: 200
  unit: "kW"
switching_freq_hz:
  min: 10000
  max: 100000
  unit: "Hz"
phase_shift_deg:
  min: 0
  max: 60
  unit: "deg"
dead_time_ns:
  min: 50
  max: 500
  unit: "ns"
leakage_inductance_uh:
  min: 5
  max: 100
  unit: "uH"
```

### `kpi_rules.yaml` 示例

```yaml
efficiency:
  warning_below: 0.965
  fail_below: 0.950
vout_ripple_pct:
  warning_above: 0.030
  fail_above: 0.050
overshoot_pct:
  warning_above: 0.050
  fail_above: 0.100
steady_error_pct:
  warning_above: 0.020
  fail_above: 0.050
peak_current_a:
  warning_above: 250
  fail_above: 300
max_temp_c:
  warning_above: 85
  fail_above: 100
protection_triggered:
  fail_if_true: true
```

### 验收标准

1. YAML 文件可被 Python 正确读取；
2. schema 能校验必填字段；
3. 错误配置能触发清晰报错；
4. 参数单位在配置中显式声明。

---

## Phase 3：参数扫描与边界校验

### 目标

从参数配置生成全组合 case matrix，并剔除越界工况。

### 需要实现的脚本

```text
scripts/generate_cases.py
scripts/validate_parameters.py
```

### `generate_cases.py` 功能

输入：

```text
examples/sweep_config.yaml
```

输出：

```text
outputs/cases.csv
```

输出字段：

```text
case_id, vin_v, load_kw, switching_freq_hz, phase_shift_deg, dead_time_ns, leakage_inductance_uh
```

要求：

1. `case_id` 格式为 `CASE_0001`；
2. 所有参数组合必须完整生成；
3. 输出顺序稳定，便于回归测试。

### `validate_parameters.py` 功能

输入：

```text
outputs/cases.csv
examples/parameter_bounds.yaml
```

输出：

```text
outputs/validated_cases.csv
outputs/invalid_cases.csv
```

要求：

1. 每个参数必须检查 min / max；
2. 越界 case 不进入后续 Mock 仿真；
3. invalid case 必须记录原因，如 `vin_v=950 exceeds max=900`；
4. 如果缺少参数边界，停止执行并报错。

### 验收标准

1. 正常配置能生成正确数量 case；
2. 越界参数会进入 `invalid_cases.csv`；
3. 参数缺失会报错；
4. pytest 覆盖正常、越界、缺字段场景。

---

## Phase 4：Mock SST 仿真数据生成

### 目标

在没有 MATLAB / PLECS 的情况下，用 Python 生成仿真结果形态的时间序列数据，用于验证 Skill 全流程。

### 需要实现的脚本

```text
scripts/simulate_sst_mock.py
adapters/base_adapter.py
adapters/mock_adapter.py
```

### Mock 输出路径

```text
outputs/results/{case_id}/result.csv
```

### Mock result.csv 字段

```text
time_s
v_out_v
i_out_a
v_bus_v
i_switch_peak_a
p_in_w
p_out_w
temperature_c
protection_triggered
```

### Mock 数据生成逻辑建议

不要求真实电力电子仿真精度，但要体现合理趋势：

1. 负载越高，输出电流越高；
2. 负载越高，温度越高；
3. 开关频率过低或负载过高时，纹波变大；
4. 移相比过大时，峰值电流升高；
5. 死区时间异常时，效率下降；
6. 超过一定峰值电流或温度时，触发保护。

### 明确声明

必须在 README、SKILL.md、报告中写清：

```text
Mock simulation is only for workflow validation. It is not a real SST physical simulation and must not be used as an engineering conclusion.
```

### 验收标准

1. 每个 validated case 都生成一个 `result.csv`；
2. 每个 result 有稳定时间序列长度；
3. 至少能生成 Pass、Warning、Fail 三类工况；
4. 保护触发场景可被后续规则检查识别；
5. pytest 检查输出列完整性。

---

## Phase 5：KPI 计算与规则检查

### 目标

读取仿真结果，自动计算核心 KPI，并根据阈值规则判定状态。

### 需要实现的脚本

```text
scripts/parse_results.py
scripts/compute_kpis.py
scripts/check_rules.py
```

### KPI 计算项

| KPI | 字段名 | 计算逻辑 |
|---|---|---|
| 效率 | `efficiency` | 稳态段平均 `p_out_w / p_in_w` |
| 输出电压纹波 | `vout_ripple_pct` | 稳态段 `(max(v_out)-min(v_out))/mean(v_out)` |
| 最大过冲 | `overshoot_pct` | `(max(v_out)-target_vout)/target_vout` |
| 稳态误差 | `steady_error_pct` | `abs(mean(v_out_steady)-target_vout)/target_vout` |
| 峰值电流 | `peak_current_a` | `max(i_switch_peak_a)` |
| 最高温度 | `max_temp_c` | `max(temperature_c)` |
| 是否触发保护 | `protection_triggered` | `any(protection_triggered)` |
| 稳定时间 | `settling_time_s` | 首次进入 ±2% 误差带并保持的时间 |

### 输出文件

```text
outputs/kpi_summary.csv
outputs/rule_check.csv
outputs/review_items.csv
```

### `rule_check.csv` 字段

```text
case_id, metric, actual_value, warning_threshold, fail_threshold, status, evidence_file, review_reason
```

### 状态规则

1. `Pass`：所有指标满足规则；
2. `Warning`：存在接近阈值的指标，需要关注；
3. `Fail`：存在越过失败阈值的指标；
4. `Engineer Review`：Fail、保护触发、缺失关键数据、规则无法判断时必须进入复核。

### 验收标准

1. 每个 case 都有 KPI 汇总；
2. 每个 Warning / Fail 都能追溯到 result 文件；
3. 保护触发必须判定为 Fail；
4. 缺失关键列时停止并报错；
5. pytest 覆盖正常、高纹波、过流、过温、保护触发、缺列场景。

---

## Phase 6：报告生成

### 目标

生成标准化 Markdown 报告，便于后续转成 Word / HTML。

### 需要实现的脚本

```text
scripts/generate_report.py
```

### 使用模板

```text
templates/report_template.md
```

### 报告章节

```text
# SST Simulation Sweep Report

## 1. Executive Summary
## 2. Scope and Safety Disclaimer
## 3. Parameter Sweep Configuration
## 4. Case Statistics
## 5. KPI Summary
## 6. Pass / Warning / Fail Overview
## 7. Top Abnormal Cases
## 8. Engineer Review Items
## 9. Evidence Paths
## 10. Limitations and Next Steps
```

### 报告必须包含

1. 项目名称；
2. 参数扫描范围；
3. 总 case 数、有效 case 数、无效 case 数；
4. Pass / Warning / Fail 数量；
5. 关键 KPI 汇总表；
6. Top 异常工况；
7. 每个异常的证据文件路径；
8. 工程师复核清单；
9. Mock 仿真免责声明。

### 验收标准

1. 报告可重复生成；
2. 报告中不编造不存在的数据；
3. 每个异常都有证据路径；
4. 报告明确说明 Mock 数据不是工程结论；
5. 报告结构稳定，便于后续转 Word。

---

## Phase 7：端到端 Pipeline

### 目标

用一个命令跑通全流程。

### 需要实现的脚本

```text
scripts/run_pipeline.py
```

### 命令示例

```bash
python scripts/run_pipeline.py \
  --sweep-config examples/sweep_config.yaml \
  --parameter-bounds examples/parameter_bounds.yaml \
  --kpi-rules examples/kpi_rules.yaml \
  --output-dir outputs
```

### Pipeline 步骤

1. 清理或创建输出目录；
2. 生成 case matrix；
3. 校验参数；
4. 生成 Mock 结果；
5. 计算 KPI；
6. 检查规则；
7. 生成报告；
8. 输出最终摘要到终端。

### 终端输出示例

```text
Project: sst_dab_mock_test
Total cases: 72
Valid cases: 72
Invalid cases: 0
Pass: 48
Warning: 18
Fail: 6
Report: outputs/report.md
Review items: outputs/review_items.csv
```

### 验收标准

1. 一条命令能跑完整流程；
2. 中间文件全部生成；
3. 失败时有清晰错误信息；
4. 不会覆盖用户未确认的正式文件；
5. 支持 `--output-dir` 指定输出目录。

---

## Phase 8：测试与 Eval

### 目标

证明 Skill 不是“跑通一次”，而是可回归、可验证、可迭代。

### pytest 测试范围

| 测试文件 | 测试内容 |
|---|---|
| `test_generate_cases.py` | 参数组合数量、case_id 稳定性 |
| `test_validate_parameters.py` | 正常、越界、缺边界 |
| `test_simulate_sst_mock.py` | 输出列完整、保护触发可生成 |
| `test_compute_kpis.py` | KPI 计算正确性 |
| `test_rule_checker.py` | Pass / Warning / Fail 判定 |
| `test_pipeline.py` | 端到端运行 |

### Eval cases

创建：

```text
evals/cases.jsonl
```

每条 eval case 至少包含：

```json
{"case_name":"normal_all_pass","input_config":"...","expected":"all pass"}
{"case_name":"out_of_range_parameter","input_config":"...","expected":"invalid case generated"}
{"case_name":"missing_result_column","input_config":"...","expected":"pipeline stops with clear error"}
{"case_name":"high_ripple_fail","input_config":"...","expected":"fail on vout_ripple_pct"}
{"case_name":"overcurrent_fail","input_config":"...","expected":"fail on peak_current_a"}
{"case_name":"protection_triggered","input_config":"...","expected":"fail and engineer review"}
```

### Eval 输出

```text
evals/eval_report.md
```

内容包括：

1. Eval case 名称；
2. 输入；
3. 期望结果；
4. 实际结果；
5. 是否通过；
6. 失败原因；
7. 修复建议。

### 验收标准

1. `pytest` 全部通过；
2. `python evals/run_evals.py` 能生成 eval report；
3. Eval 覆盖正常、边界、异常、缺失字段、保护触发；
4. 新增规则后旧样例不明显退化。

---

## Phase 9：文档与简历材料沉淀

### 目标

让项目不仅能跑，还能被讲清楚、展示清楚、写进简历。

### 需要补充的文档

```text
README.md
references/sst_kpi_definitions.md
references/parameter_boundaries.md
references/safety_rules.md
references/engineer_questions.md
evals/eval_notes.md
```

### README 必须包含

1. 项目简介；
2. 为什么选择 SST 仿真参数扫描与报告生成；
3. 当前 Python-only MVP 范围；
4. 安装方法；
5. 运行命令；
6. 输出文件说明；
7. 安全边界；
8. 后续接入真实仿真软件的 adapter 设计。

### 简历表达建议

```text
设计并实现面向 SST 系统级仿真验证的 Python-only AI Skill MVP，封装参数扫描配置解析、参数边界校验、Mock 仿真数据生成、结果 KPI 计算、异常工况识别、标准化报告生成和 Eval 回归测试流程；在无 MATLAB / Simulink 环境下，通过 Python 数据流水线验证 Skill 的工作流有效性，并预留 PLECS / Simulink / PSIM / PSCAD adapter 接口，实现从仿真工具依赖型流程向工具无关型验证流程的解耦。
```

---

## 6. AI Agent 分步开发 Prompt

下面是给 AI Coding Agent 的分步任务。建议一次只执行一个任务，完成后运行测试并提交阶段性结果。

---

### Prompt 1：初始化项目结构

```text
请在当前工作目录下创建一个 Python 项目 `sst-simulation-report-skill`。
按照我提供的项目计划创建目录结构，包括 SKILL.md、README.md、references、schemas、templates、examples、scripts、adapters、evals、tests、outputs。
创建 requirements.txt，包含 pandas、numpy、pyyaml、jsonschema、jinja2、matplotlib、pytest。
创建 .gitignore，忽略 __pycache__、.pytest_cache、outputs 下除 .gitkeep 外的生成文件。
暂时不要实现复杂逻辑，只创建项目骨架和占位文件。
完成后展示文件树。
```

---

### Prompt 2：编写 SKILL.md 和 README 初稿

```text
请根据项目计划编写 SKILL.md 和 README.md。
SKILL.md 必须包含 Purpose、When to use、When not to use、Inputs / Preconditions、Workflow、Tools / Scripts / Knowledge Sources、Output Format、Acceptance Criteria、Failure Handling、Safety Rules、Evaluation Notes。
README.md 必须说明项目目标、Python-only MVP 范围、安装方式、运行方式、输出文件、安全免责声明和后续 adapter 扩展路线。
重点强调：本项目 Mock 仿真仅用于 Skill 工作流开发和测试，不代表真实 SST 工程结论。
```

---

### Prompt 3：创建配置样例和 schema

```text
请创建 examples/sweep_config.yaml、examples/parameter_bounds.yaml、examples/kpi_rules.yaml，并创建对应的 JSON schema 文件。
然后实现一个简单的 schema 校验工具函数，后续脚本可以复用。
要求：YAML 字段必须有明确单位和范围；错误配置要给出清晰报错。
完成后为 schema 校验写 pytest。
```

---

### Prompt 4：实现参数 case 生成

```text
请实现 scripts/generate_cases.py。
功能：读取 examples/sweep_config.yaml，将 parameters 下的多参数列表生成全组合 case matrix，输出 outputs/cases.csv。
要求：case_id 格式为 CASE_0001、CASE_0002；输出顺序稳定；保留 project 信息到 outputs/project_meta.json。
同时写 tests/test_generate_cases.py，测试 case 数量、case_id 格式、输出列完整性。
```

---

### Prompt 5：实现参数边界校验

```text
请实现 scripts/validate_parameters.py。
功能：读取 outputs/cases.csv 和 examples/parameter_bounds.yaml，输出 outputs/validated_cases.csv 和 outputs/invalid_cases.csv。
要求：每个参数检查 min/max；越界 case 写入 invalid_cases.csv，并记录 invalid_reason；缺少边界定义时停止并报错。
写 tests/test_validate_parameters.py，覆盖正常、越界、缺少边界三类场景。
```

---

### Prompt 6：实现 Mock SST 仿真 adapter

```text
请实现 adapters/base_adapter.py 和 adapters/mock_adapter.py，并实现 scripts/simulate_sst_mock.py。
功能：读取 outputs/validated_cases.csv，为每个 case 生成 outputs/results/{case_id}/result.csv。
result.csv 字段包括 time_s、v_out_v、i_out_a、v_bus_v、i_switch_peak_a、p_in_w、p_out_w、temperature_c、protection_triggered。
Mock 逻辑要能生成 Pass、Warning、Fail 三类场景，但必须在注释和 README 中说明这不是物理精确模型。
写 tests/test_simulate_sst_mock.py，测试输出路径、输出列、时间序列长度、保护触发字段。
```

---

### Prompt 7：实现 KPI 计算

```text
请实现 scripts/parse_results.py 和 scripts/compute_kpis.py。
功能：读取 outputs/results/{case_id}/result.csv 和 outputs/project_meta.json，计算 efficiency、vout_ripple_pct、overshoot_pct、steady_error_pct、peak_current_a、max_temp_c、protection_triggered、settling_time_s，输出 outputs/kpi_summary.csv。
稳态段默认取最后 20% 时间窗口。
写 tests/test_compute_kpis.py，使用人工构造的 result.csv 验证 KPI 计算结果。
```

---

### Prompt 8：实现规则检查和工程师复核清单

```text
请实现 scripts/check_rules.py。
功能：读取 outputs/kpi_summary.csv 和 examples/kpi_rules.yaml，输出 outputs/rule_check.csv 和 outputs/review_items.csv。
规则：低于 warning_below 为 Warning，低于 fail_below 为 Fail；高于 warning_above 为 Warning，高于 fail_above 为 Fail；protection_triggered=true 必须 Fail。
每条 Warning / Fail 必须包含 case_id、metric、actual_value、threshold、status、evidence_file、review_reason。
写 tests/test_rule_checker.py，覆盖 Pass、Warning、Fail、Protection Triggered。
```

---

### Prompt 9：实现报告生成

```text
请实现 templates/report_template.md 和 scripts/generate_report.py。
功能：读取 project_meta、cases、invalid_cases、kpi_summary、rule_check、review_items，生成 outputs/report.md。
报告章节包括 Executive Summary、Scope and Safety Disclaimer、Parameter Sweep Configuration、Case Statistics、KPI Summary、Pass/Warning/Fail Overview、Top Abnormal Cases、Engineer Review Items、Evidence Paths、Limitations and Next Steps。
报告必须明确写出 Mock 仿真免责声明。
写 tests/test_pipeline.py 中检查 report.md 是否生成，且包含关键章节。
```

---

### Prompt 10：实现一键 Pipeline

```text
请实现 scripts/run_pipeline.py。
要求支持命令：
python scripts/run_pipeline.py --sweep-config examples/sweep_config.yaml --parameter-bounds examples/parameter_bounds.yaml --kpi-rules examples/kpi_rules.yaml --output-dir outputs
该命令依次执行 generate_cases、validate_parameters、simulate_sst_mock、compute_kpis、check_rules、generate_report。
终端输出总 case 数、valid 数、invalid 数、Pass/Warning/Fail 数、报告路径、复核清单路径。
确保 pipeline 失败时能清晰报错。
```

---

### Prompt 11：实现 Eval Harness

```text
请创建 evals/cases.jsonl 和 evals/run_evals.py。
Eval 至少覆盖：normal_all_pass、out_of_range_parameter、missing_result_column、high_ripple_fail、overcurrent_fail、protection_triggered。
run_evals.py 应运行对应输入并生成 evals/eval_report.md，记录 expected、actual、pass/fail、failure_reason。
不要追求复杂 LLM Judge，第一版用确定性断言即可。
```

---

### Prompt 12：最终清理与质量检查

```text
请对整个项目做最终清理：
1. 运行 pytest；
2. 运行 python scripts/run_pipeline.py；
3. 运行 python evals/run_evals.py；
4. 检查 README 是否能让新用户独立运行；
5. 检查所有输出文件是否有说明；
6. 检查是否有任何把 Mock 结果表述为真实工程结论的地方，如有必须修改；
7. 输出最终文件树、测试结果摘要、项目亮点和后续扩展建议。
```

---

## 7. 验收总标准

项目最终完成时，必须满足：

1. `SKILL.md` 完整说明触发、边界、流程、工具、输出、验收、安全和 Eval；
2. `python scripts/run_pipeline.py ...` 能一键跑通；
3. `outputs/report.md` 能生成完整报告；
4. `outputs/kpi_summary.csv`、`outputs/rule_check.csv`、`outputs/review_items.csv` 存在且字段完整；
5. pytest 全部通过；
6. Eval 报告生成；
7. Mock 仿真免责声明清晰；
8. 所有异常工况都可追溯到 case_id 和 result.csv；
9. 后续 adapter 接口预留清楚；
10. 项目能够支撑简历表述：Skill 设计、Python 自动化流水线、KPI 计算、异常识别、报告生成、Eval 回归测试。

---

## 8. 后续扩展路线

### V2：接入真实仿真结果后处理

不直接跑仿真，只读取工程师导出的 CSV / MAT / Excel。

新增：

```text
scripts/convert_mat_to_csv.py
scripts/import_external_results.py
```

### V3：接入真实仿真软件 adapter

在有许可证和安全边界后接入：

```text
adapters/matlab_adapter.py
adapters/plecs_adapter.py
adapters/psim_adapter.py
adapters/pscad_adapter.py
```

### V4：报告转 Word / HTML

新增：

```text
scripts/export_report_docx.py
scripts/export_report_html.py
```

### V5：企业级 Skill 化

加入：

```text
版本记录
Bad Case 记录
人审确认节点
权限和日志
真实工程模板
内部知识库 / RAG
```

---

## 9. 风险与注意事项

1. Mock 仿真不能被误认为真实 SST 物理仿真。
2. KPI 阈值只是示例，必须由工程师确认。
3. 参数边界只是示例，必须由工程师确认。
4. 自动生成报告不能替代工程师审批。
5. 后续接真实仿真软件时，必须在副本目录运行。
6. 不允许覆盖 golden model、正式报告、生产文件。
7. 不允许 AI 自动修改保护逻辑或安全关键参数。
8. 所有 Fail 结论必须标记为 `Engineer Review Required`。

---

## 10. 项目最终展示材料建议

建议最终保留以下截图或材料，用于汇报和简历：

1. 项目文件树截图；
2. `SKILL.md` 核心片段；
3. `sweep_config.yaml` 参数扫描配置；
4. 一键 pipeline 终端运行结果；
5. `kpi_summary.csv` 表格；
6. `rule_check.csv` 异常列表；
7. `report.md` 报告截图；
8. pytest 通过截图；
9. eval_report 截图；
10. 后续 adapter 架构图。

