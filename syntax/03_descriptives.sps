* Encoding: UTF-8.
* ============================================================================
* 03_descriptives.sps —— 第 3 章：描述统计及 SPSS 实现
* 目标：用 6 个数字说清"这批数据长什么样"，并当场判断哪些变量能用参数检验
* ============================================================================
CD 'E:\ds\统计'.
GET FILE='data\survey_clean.sav'.
DATASET NAME 主样本 WINDOW=FRONT.

* ---------------------------------------------------------------------------
* ① 频数分布：分类变量先看"人数够不够"
* ---------------------------------------------------------------------------
FREQUENCIES VARIABLES=sex grade major urban stay_up fail
  /FORMAT=AVALUE TABLE
  /STATISTICS=MODE
  /BARCHART PERCENT
  /ORDER=ANALYSIS.

* 看三个东西：
*   (1) 有没有编码错误（比如 grade 出现 5）
*   (2) 最小那一组够不够 30 人（卡方/ANOVA 的经验底线）
*   (3) 缺失比例是否超过 5%

* ---------------------------------------------------------------------------
* ② 集中趋势 + 离散趋势 + 分布形态：连续变量的"六件套"
* ---------------------------------------------------------------------------
DESCRIPTIVES VARIABLES=gpa sleep_hour psqi anxiety sv_time allowance
  /STATISTICS=MEAN SEMEAN STDDEV VARIANCE MINIMUM MAXIMUM RANGE SKEWNESS KURTOSIS
  /MISSING=LISTWISE.

* 参数怎么读（这是本章的核心考点）：
*   均值 Mean      —— 只有分布对称时才有代表性；右偏数据的均值会被大值拖走
*   标准误 SEMEAN  —— = SD/√n，衡量"样本均值有多准"，n 越大越小
*   标准差 SD      —— 衡量"个体之间差多少"，不随 n 变小（和标准误最容易被混）
*   偏度 Skewness  —— 0 为对称；>1 或 <-1 视为明显偏态；本例 sv_time=1.25
*   峰度 Kurtosis  —— 0 为正态；>3 为尖峰厚尾；本例 allowance=8.47（极端厚尾）
*   变异系数 CV    —— SD/均值，跨量纲比较离散程度（本例 gpa 13.3%）

* ---------------------------------------------------------------------------
* ③ 探索：一张图同时看分布、离群点、正态性
* ---------------------------------------------------------------------------
EXAMINE VARIABLES=gpa sleep_hour psqi sv_time allowance
  /PLOT BOXPLOT HISTOGRAM NPPLOT
  /STATISTICS DESCRIPTIVES EXTREME
  /CINTERVAL 95
  /COMPARE GROUPS
  /MISSING LISTWISE
  /NOTOTAL.

* 输出的四张图分别干什么：
*   箱线图 Boxplot  —— 看中位数位置、四分位距、离群点（超出 1.5×IQR 为离群，3×IQR 为极端）
*   直方图 + 正态曲线 —— 看形状是否对称、是否单峰
*   Q-Q 图 / 去趋势 Q-Q —— 点贴着对角线 = 近似正态；两头翘 = 厚尾
*   茎叶图 Stem-and-Leaf —— 大样本时能看清具体堆叠

* 正态性检验（K-S 与 Shapiro-Wilk）：
*   ★ 大样本陷阱：n=2000 时 S-W 几乎必然显著，不能只看 p 值，
*     要结合偏度、峰度、Q-Q 图三者一起判断。本例 sleep_hour 的 S-W p≈0.59（通过），
*     gpa 的 S-W p<0.001 但偏度只有 -0.26、Q-Q 图贴线 → 仍可视为近似正态。

* ---------------------------------------------------------------------------
* ④ 分组描述：为后面的 t 检验 / ANOVA 做铺垫
* ---------------------------------------------------------------------------
MEANS TABLES=gpa sleep_hour psqi BY sex
  /CELLS=MEAN COUNT STDDEV SEMEAN MIN MAX.

MEANS TABLES=psqi BY grade
  /CELLS=MEAN COUNT STDDEV.

* ---------------------------------------------------------------------------
* ⑤ 交叉表：两个分类变量的联合分布
* ---------------------------------------------------------------------------
CROSSTABS
  /TABLES=grade BY fail
  /FORMAT=AVALUE TABLES
  /STATISTICS=CHISQ
  /CELLS=COUNT EXPECTED ROW COLUMN
  /COUNT ROUND CELL.

* 读表顺序：先看"行百分比"（各年级挂科率），再看卡方检验，
* 最后看"期望计数"有没有小于 5 的格子（超过 20% 就要改用 Fisher 精确检验）。

* ---------------------------------------------------------------------------
* ⑥ 图形美化：加参考线、改坐标轴 —— 汇报时的一张好图顶十行文字
* ---------------------------------------------------------------------------
GRAPH
  /HISTOGRAM=gpa
  /TITLE='图1 学业成绩 GPA 分布（N=2000）'
  /XAXIS LABEL='GPA'
  /YAXIS LABEL='频数'.
