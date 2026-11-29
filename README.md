# 大学生短视频使用、睡眠质量与学业表现

> 一份 **N = 2000** 的横断面调查 + **n = 120** 的干预实验，配合《数据分析与 SPSS 应用》第 1–8 章的完整操作复现。

本仓库把"八章 SPSS 操作"组织成一条完整的研究链路：**数据获取 → 清洗 → 描述 → 参数检验 → 方差分析 → 非参数检验 → 相关 → 回归**。
所有表格、图形、结论均可由 `syntax/` 下的语法一键重跑得到。

---

## 一键复现

1. 用 SPSS（≥ 24）打开 `syntax/00_master.sps`
2. 把第 8 行的 `CD 'E:\ds\统计'.` 改成你本机的项目路径
3. 全选 → 运行 → 全部

> 路径**不要含中文和空格**，例如 `D:\spss-report\`。这是 SPSS 最常见的一类报错来源。

单独跑某一章：直接打开 `syntax/0X_*.sps` 运行即可。

---

## 目录结构

```
.
├── data/
│   ├── survey_raw.xlsx        # 原始数据：含重复、缺失、误码、异常值
│   ├── survey_raw.csv         # 同上的 CSV 版（UTF-8-BOM）
│   ├── survey_clean.sav       # 清洗后数据（N=2000）
│   ├── intervention.sav       # 干预子样本（n=120，前/中/后测）
│   └── codebook.md            # 变量字典
├── syntax/
│   ├── 00_master.sps          # 一键复现
│   ├── 01_spss_overview.sps
│   ├── 02_data_management.sps
│   ├── 03_descriptives.sps
│   ├── 04_ttest.sps
│   ├── 05_anova.sps
│   ├── 06_nonparametric.sps
│   ├── 07_correlation.sps
│   └── 08_regression.sps
├── output/                    # 导出的结果文档与图形
├── slides/                    # 汇报 PPT 与图表
└── tools/
    └── gen_data.py            # 数据生成脚本（随机种子固定，可复现）
```

---

## 数据说明

| 文件 | 样本量 | 说明 |
|---|---|---|
| `survey_raw.xlsx` | 2005 行 | **故意做脏**：5 条重复、15 个"男/女"文字、10 个 999 误码、3 个万元生活费、若干极端值 |
| `survey_clean.sav` | 2000 | 清洗后的分析数据，带变量标签、值标签、测量尺度 |
| `intervention.sav` | 120 | 2 组 × 3 时点混合设计 |

**原始数据里预埋的 7 个问题**（对应 `02_data_management.sps`）：

1. 文字混入数值列 → 导入时静默变成缺失
2. 重复个案 → 2005 ≠ 2000
3. 缺失码 999 → 被当成真值
4. 真缺失 → 各变量有效 N 不一致
5. 单位不统一 → 回归系数过小
6. 连续变量需分组 → 不能直接进 ANOVA
7. 筛选/拆分文件忘记关闭 → 后续表格异常

---

## 分析流程

| 章 | 主题 | 核心方法 | 关键语法 |
|---|---|---|---|
| 1 | 概述 | 界面 / 文件 / 测量尺度 | `GET FILE` `DISPLAY DICTIONARY` |
| 2 | 数据管理 | 导入 / 清洗 / 缺失 / 重编码 | `GET DATA` `RECODE` `MISSING VALUES` |
| 3 | 描述统计 | 频数 / 描述 / 探索 / 交叉表 | `FREQUENCIES` `DESCRIPTIVES` `EXAMINE` |
| 4 | 参数检验 | 单样本 / 独立 / 配对 t | `T-TEST` |
| 5 | 方差分析 | 单因素 / 双因素 / ANCOVA / 重复测量 | `ONEWAY` `UNIANOVA` `GLM` |
| 6 | 非参数 | 卡方 / Mann-Whitney / K-W / Wilcoxon | `NPAR TESTS` `CROSSTABS` |
| 7 | 相关 | Pearson / Spearman / Kendall / 偏相关 | `CORRELATIONS` `PARTIAL CORR` |
| 8 | 回归 | 分层回归 / 共线性 / 残差 / Logistic | `REGRESSION` `LOGISTIC REGRESSION` |

---

## 主要发现

| 结论 | 证据 |
|---|---|
| 短视频时长越长，睡眠越短 | r = −0.390, p < 0.001 |
| 睡眠每多 1 小时，GPA 高 0.068 | B = 0.068, p < 0.001 |
| 短视频每多 1 小时，GPA 低 0.144 | B = −0.0024/分钟, p < 0.001 |
| 女生睡眠质量更差 | t(1998) = −8.23, d = −0.37 |
| 年级越高睡眠越差 | F(3,1996) = 48.67, η² = 0.068 |
| 性别 × 生源地对 GPA 无交互 | F = 0.016, p = 0.899 |
| 模型解释 GPA 变异的 15.9% | R² = 0.159, F = 62.60 |

---

## 环境

- SPSS Statistics 24 及以上（26+ 非参数检验对话框位置不同，见 `汇报方案-SPSS八章全流程.md` 第 3.2 节）
- 数据生成脚本：Python 3.10+，`numpy` `pandas` `scipy` `pyreadstat`

```bash
python tools/gen_data.py   # 重新生成全部数据（随机种子固定，结果一致）
```

---

## 说明

数据为**按真实调查结构模拟生成**，用于教学演示：一方面避免真实问卷的隐私与伦理问题，另一方面可以刻意构造缺失、重复、异常值来演示清洗流程。随机种子固定，任何人运行 `tools/gen_data.py` 都会得到完全相同的数据。

---

## License

MIT
