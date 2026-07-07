# SST Simulation Sweep Report

## 1. 测试概览
- Parsed result files: 216
- KPI rows: 216
- Rule check rows: 1512
- Review rows: 132

## 2. 参数扫描与 case 数统计
- Total cases: 216
- Validated cases: 216
- Invalid cases: 0

## 3. Case-Level 汇总
- total_cases: 216
- pass_cases: 102
- warning_cases: 54
- fail_cases: 60
- review_cases: 60
- needs_review_cases: 60
- review_items: 132

Case-level status distribution:
| case_status | case_count |
| --- | --- |
| PASS | 102 |
| WARNING | 54 |
| FAIL | 60 |
| REVIEW | 0 |

## 4. 解析状态统计
- PASS: 216

## 5. KPI 汇总统计
- Efficiency mean: 96.98%
- Ripple mean: 0.00%
- Peak current max: 363.48
- Max temperature max: 102.97

## 6. PASS / WARNING / FAIL / REVIEW 统计
- FAIL: 132
- PASS: 1224
- WARNING: 156
- Review items: 132

## 7. 主要风险摘要
| risk_category | case_count | representative_case | representative_detail |
| --- | --- | --- | --- |
| Overcurrent risk | 84 | CASE_0034 | peak_current_a / FAIL / 309.910 |
| Temperature risk | 108 | CASE_0025 | max_temp_c / FAIL / 102.966 |
| Protection trigger risk | 60 | CASE_0050 | protection_triggered / FAIL / True |
| Efficiency risk | 36 | CASE_0049 | efficiency / WARNING / 0.963 |

## 8. Top 异常工况
| case_id | case_status | needs_review | failed_metrics | warning_metrics | max_exceed_ratio | protection_triggered | evidence_file | vin_v | load_kw | switching_freq_hz | phase_shift_deg | dead_time_ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CASE_0058 | FAIL | True | max_temp_c, peak_current_a, protection_triggered | efficiency | 21.16% | True | outputs\results\CASE_0058\result.csv | 600.00 | 150.00 | 20000.00 | 30.00 | 100.00 |
| CASE_0060 | FAIL | True | max_temp_c, peak_current_a, protection_triggered | efficiency | 21.16% | True | outputs\results\CASE_0060\result.csv | 600.00 | 150.00 | 20000.00 | 30.00 | 200.00 |
| CASE_0070 | FAIL | True | peak_current_a, protection_triggered | max_temp_c | 21.16% | True | outputs\results\CASE_0070\result.csv | 600.00 | 150.00 | 50000.00 | 30.00 | 100.00 |
| CASE_0072 | FAIL | True | peak_current_a, protection_triggered | max_temp_c | 21.16% | True | outputs\results\CASE_0072\result.csv | 600.00 | 150.00 | 50000.00 | 30.00 | 200.00 |
| CASE_0130 | FAIL | True | max_temp_c, peak_current_a, protection_triggered | efficiency | 21.16% | True | outputs\results\CASE_0130\result.csv | 700.00 | 150.00 | 20000.00 | 30.00 | 100.00 |
| CASE_0132 | FAIL | True | max_temp_c, peak_current_a, protection_triggered | efficiency | 21.16% | True | outputs\results\CASE_0132\result.csv | 700.00 | 150.00 | 20000.00 | 30.00 | 200.00 |
| CASE_0142 | FAIL | True | peak_current_a, protection_triggered | max_temp_c | 21.16% | True | outputs\results\CASE_0142\result.csv | 700.00 | 150.00 | 50000.00 | 30.00 | 100.00 |
| CASE_0144 | FAIL | True | peak_current_a, protection_triggered | max_temp_c | 21.16% | True | outputs\results\CASE_0144\result.csv | 700.00 | 150.00 | 50000.00 | 30.00 | 200.00 |
| CASE_0202 | FAIL | True | max_temp_c, peak_current_a, protection_triggered | efficiency | 21.16% | True | outputs\results\CASE_0202\result.csv | 800.00 | 150.00 | 20000.00 | 30.00 | 100.00 |
| CASE_0204 | FAIL | True | max_temp_c, peak_current_a, protection_triggered | efficiency | 21.16% | True | outputs\results\CASE_0204\result.csv | 800.00 | 150.00 | 20000.00 | 30.00 | 200.00 |

## 9. 工程师复核清单
| case_id | review_level | related_metric | actual_value | threshold | evidence_file | review_reason |
| --- | --- | --- | --- | --- | --- | --- |
| CASE_0050 | FAIL | peak_current_a, protection_triggered | 309.910 | 300 | outputs\results\CASE_0050\result.csv | Protection was triggered and requires engineer review.; peak_current_a exceeded fail threshold. |
| CASE_0052 | FAIL | peak_current_a, protection_triggered | 309.910 | 300 | outputs\results\CASE_0052\result.csv | Protection was triggered and requires engineer review.; peak_current_a exceeded fail threshold. |
| CASE_0053 | FAIL | peak_current_a, protection_triggered | 324.696 | 300 | outputs\results\CASE_0053\result.csv | Protection was triggered and requires engineer review.; peak_current_a exceeded fail threshold. |
| CASE_0054 | FAIL | peak_current_a, protection_triggered | 336.696 | 300 | outputs\results\CASE_0054\result.csv | Protection was triggered and requires engineer review.; peak_current_a exceeded fail threshold. |
| CASE_0055 | FAIL | peak_current_a, protection_triggered | 324.696 | 300 | outputs\results\CASE_0055\result.csv | Protection was triggered and requires engineer review.; peak_current_a exceeded fail threshold. |
| CASE_0056 | FAIL | peak_current_a, protection_triggered | 336.696 | 300 | outputs\results\CASE_0056\result.csv | Protection was triggered and requires engineer review.; peak_current_a exceeded fail threshold. |
| CASE_0057 | FAIL | max_temp_c, peak_current_a, protection_triggered | 102.966 | 100 | outputs\results\CASE_0057\result.csv | Protection was triggered and requires engineer review.; max_temp_c exceeded fail threshold.; peak_current_a exceeded fail threshold. |
| CASE_0058 | FAIL | max_temp_c, peak_current_a, protection_triggered | 102.966 | 100 | outputs\results\CASE_0058\result.csv | Protection was triggered and requires engineer review.; max_temp_c exceeded fail threshold.; peak_current_a exceeded fail threshold. |
| CASE_0059 | FAIL | max_temp_c, peak_current_a, protection_triggered | 102.966 | 100 | outputs\results\CASE_0059\result.csv | Protection was triggered and requires engineer review.; max_temp_c exceeded fail threshold.; peak_current_a exceeded fail threshold. |
| CASE_0060 | FAIL | max_temp_c, peak_current_a, protection_triggered | 102.966 | 100 | outputs\results\CASE_0060\result.csv | Protection was triggered and requires engineer review.; max_temp_c exceeded fail threshold.; peak_current_a exceeded fail threshold. |

## 10. 输出文件路径
- outputs\result_manifest.csv
- outputs\kpi_summary.csv
- outputs\rule_check.csv
- outputs\review_items.csv
- outputs\report.md

## 11. Mock 仿真免责声明
Mock simulation is only for workflow validation. It is not a real SST physical simulation and must not be used as an engineering conclusion.
