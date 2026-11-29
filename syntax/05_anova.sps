* Encoding: UTF-8.
* ============================================================================
* 05_anova.sps —— 第 5 章：方差分析及 SPSS 实现
* 四个层次：单因素 + 事后比较 / 双因素交互 / 协方差 / 重复测量
* ============================================================================
CD 'E:\ds\统计'.
GET FILE='data\survey_clean.sav'.
DATASET NAME 主样本 WINDOW=FRONT.

* ---------------------------------------------------------------------------
* ① 单因素方差分析：四个年级的睡眠质量有差异吗？
*    为什么不能做 6 次 t 检验？—— 6 次比较，α 膨胀到 1-0.95^6 = 26.5%
* ---------------------------------------------------------------------------
ONEWAY psqi BY grade
  /STATISTICS=DESCRIPTIVES HOMOGENEITY WELCH
  /PLOT=MEANS
  /MISSING=ANALYSIS
  /POSTHOC=TUKEY LSD SCHEFFE BONFERRONI ALPHA(0.05).

* 三张表：
*   Descriptives    : 各组 n / 均值 / SD / 95%CI
*   Test of Homogeneity of Variances : Levene F=?, p>0.05 才能用标准 F 检验
*   ANOVA           : F=48.67, df=(3,1996), p<0.001
*   Post Hoc        : 6 组两两比较
*
* 参数逐个讲：
*   F 值 = 组间均方 / 组内均方，衡量"组间差异是组内波动的几倍"
*   df1 = k-1 = 3（组数减 1）；df2 = N-k = 1996
*   p   < 0.001 → 至少有两组不同，但"哪两组"必须看事后检验
*   η²  = SS组间/SS总 = 1544.89/22665.47 = 0.068
*         解释：年级能解释睡眠质量总变异的 6.8%（中等效应）
*
* 事后比较怎么选（答辩高频问题）：
*   LSD      —— 最宽松，不校正，只适合探索性分析，容易假阳性
*   Tukey    —— 最常用，控制所有两两比较的族错误率，组样本量相近时首选
*   Scheffé  —— 最保守，适合组样本量不等或要做复杂对比
*   Bonferroni —— 直接把 α 除以比较次数，最严格
*   本例用 Tukey：大一 vs 大二 p=0.040（边缘显著），大一 vs 大三/大四 p<0.001，
*   大二 vs 大三 p<0.001；均值从大一 7.28 递增到大四 9.49，呈明显线性上升

* 趋势检验：年级是有序变量，可以直接检验线性趋势
ONEWAY psqi BY grade
  /POLYNOMIAL=1
  /STATISTICS=DESCRIPTIVES
  /MISSING=ANALYSIS.
* → 线性项 F 值远大于偏离线性项，说明"年级越高睡眠越差"是一条直线趋势

* ---------------------------------------------------------------------------
* ② 双因素方差分析：性别与生源地对 GPA 的交互作用
* ---------------------------------------------------------------------------
UNIANOVA gpa BY sex urban
  /METHOD=SSTYPE(3)
  /INTERCEPT=INCLUDE
  /POSTHOC=sex urban (TUKEY)
  /PLOT=PROFILE(sex*urban urban*sex)
  /PRINT=ETASQ HOMOGENEITY DESCRIPTIVE
  /CRITERIA=ALPHA(.05)
  /DESIGN=sex urban sex*urban.

* 读表顺序（非常重要）：
*   第 1 步 看"sex*urban"交互项：F=0.016, p=0.899 → 无交互作用
*           → 交互不显著，才能分别解释两个主效应
*   第 2 步 sex 主效应：F=7.35, p=0.007, 偏η²=0.004
*   第 3 步 urban 主效应：F=6.86, p=0.009, 偏η²=0.003
*   ★ 单元格均值：男-城市 3.304 / 男-农村 3.250 / 女-城市 3.249 / 女-农村 3.200
*     四条线几乎平行 → 这就是"无交互"的图形证据
*   ★ 偏η²=0.004 意味着性别只解释 GPA 变异的 0.4%：
*     "统计显著"和"实际重要"是两件事，n=2000 时极小的差异也会显著 —— 这句话很加分

* 如果交互显著怎么办？
*   → 不能解释主效应，要做"简单效应分析"（在 SPSS 里用 /EMMEANS 或拆成两组分别做 t 检验）

* ---------------------------------------------------------------------------
* ③ 协方差分析 ANCOVA：控制焦虑后，年级差异还在吗？
*    目的：把"焦虑"这个混淆变量从误差里剥离出去，让年级效应更干净
* ---------------------------------------------------------------------------
UNIANOVA psqi BY grade WITH anxiety
  /METHOD=SSTYPE(3)
  /INTERCEPT=INCLUDE
  /POSTHOC=grade (TUKEY)
  /PRINT=ETASQ HOMOGENEITY DESCRIPTIVE PARAMETER
  /CRITERIA=ALPHA(.05)
  /DESIGN=anxiety grade.

* 关键对比：
*   不放协变量：年级 F=48.67, η²=0.068
*   放了焦虑：  年级 F=43.08, η²=0.061；焦虑本身 F=399.43, η²=0.167
*   → 年级效应只下降了 0.007，说明"年级差异"不能被焦虑水平解释，
*     这是一个稳健结论（如果 η² 掉了一半，就要怀疑是焦虑在起作用）
* ★ ANCOVA 的三个前提：协变量与因变量线性相关、组内回归斜率同质、协变量测量无误
*   SPSS 里用 /DESIGN=grade anxiety grade*anxiety 可以检验"斜率同质"假设

* ---------------------------------------------------------------------------
* ④ 重复测量方差分析：干预组 2×3 混合设计
* ---------------------------------------------------------------------------
GET FILE='data\intervention.sav'.
DATASET NAME 干预 WINDOW=FRONT.

GLM pre_score mid_score post_score BY grp
  /WSFACTOR=time 3 Polynomial
  /METHOD=SSTYPE(3)
  /PRINT=ETASQ DESCRIPTIVE
  /CRITERIA=ALPHA(.05)
  /WSDESIGN=time
  /DESIGN=grp.

* 输出四块，按顺序读：
*   Within-Subjects Factors : 组内因素 time 有 3 个水平
*   Mauchly's Test of Sphericity : p>0.05 才满足球形假设；
*       不满足时看 Greenhouse-Geisser 校正后的 p（本例 n 小，通常需要校正）
*   Tests of Within-Subjects Effects : time F=5.26, p=0.006；time*grp F=6.15, p=0.002
*   Tests of Between-Subjects Effects: grp F=14.27, p<0.001
*
* 交互作用显著 → 必须做"简单效应"：分别看两组的 time 效应
*   干预组：11.09 → 9.53 → 8.32（持续下降）
*   对照组：10.86 → 10.93 → 10.97（基本不动）
*   → 两条线不平行，这就是"干预有效"的图形证据
