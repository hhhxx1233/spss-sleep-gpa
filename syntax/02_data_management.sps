* Encoding: UTF-8.
* ============================================================================
* 02_data_management.sps —— 第 2 章：数据的获取与管理
* 这是全场"信息密度最高"的一章：7 个坑，一个一个踩给老师看。
* ============================================================================
CD 'E:\ds\统计'.

* ---------------------------------------------------------------------------
* 【坑 1】第一次导入：SPSS 会"静默吃掉"你的 15 个个案
*   默认 DATATYPEMIN PERCENTAGE=95：只要 95% 以上的单元格是数字，
*   就把整列当数值型；剩下 5% 的"男/女"会被直接变成系统缺失，不报错、不提示。
* ---------------------------------------------------------------------------
GET DATA /TYPE=XLSX
  /FILE='data\survey_raw.xlsx'
  /SHEET=name 'Sheet1'
  /CELLRANGE=FULL
  /READNAMES=ON
  /DATATYPEMIN PERCENTAGE=95.0.
DATASET NAME 原始数据 WINDOW=FRONT.
EXECUTE.

FREQUENCIES VARIABLES=sex /FORMAT=AVALUE TABLE.
* → 有效值 1990（男 1079 / 女 911），缺失 15。但原始表里明明每个人都填了性别！
*   这就是"沉默的数据丢失"——汇报时点出来，老师会眼前一亮。

* ---------------------------------------------------------------------------
* 【坑 1 解法】把阈值调到 100%，强制按字符串读入，再手工重新编码
* ---------------------------------------------------------------------------
GET DATA /TYPE=XLSX
  /FILE='data\survey_raw.xlsx'
  /SHEET=name 'Sheet1'
  /CELLRANGE=FULL
  /READNAMES=ON
  /DATATYPEMIN PERCENTAGE=100.0.
DATASET NAME 原始数据 WINDOW=FRONT.
EXECUTE.

DISPLAY DICTIONARY /VARIABLES=sex.
* → sex 现在是字符串 A8，值有 "1" "2" "男" "女" 四种

RECODE sex ('1'=1) ('2'=2) ('男'=1) ('女'=2) (ELSE=SYSMIS) INTO sex_n.
EXECUTE.
RENAME VARIABLES (sex=sex_txt) (sex_n=sex).
VARIABLE LABELS sex '性别'.
VALUE LABELS sex 1 '男' 2 '女'.
VARIABLE LEVEL sex (NOMINAL).
FORMATS sex (F1.0).
EXECUTE.
FREQUENCIES VARIABLES=sex /FORMAT=AVALUE TABLE.
* → 男 1086 / 女 919，缺失 0（此时 2005 行里还含着 5 条重复个案）

* ---------------------------------------------------------------------------
* 【坑 2】重复个案：2005 行里有 5 条完全一样的记录
*   SPSS 没有"一键去重"，标准做法是 SORT + MATCH FILES + SELECT IF 三步
*   （新版也可用 数据→标识重复个案，但语法版更能讲清原理）
* ---------------------------------------------------------------------------
SORT CASES BY id.
MATCH FILES /FILE=*
  /BY id
  /FIRST=keep_first.
EXECUTE.
FREQUENCIES VARIABLES=keep_first.
* → keep_first=1 的 2000 条是"每个 id 的第一次出现"，=0 的 5 条是重复

SELECT IF (keep_first=1).
EXECUTE.
* ★ SELECT IF 是"永久删除"（在当前工作文件里），删错了只能重新打开数据。
*   所以正规做法是：先做一遍 FREQUENCIES 看清删多少，再执行。

* ---------------------------------------------------------------------------
* 【坑 3】缺失值误码 999：10 条生活费被填成 999
*   999 不是"很大的值"，它是"没填"的代号。如果不声明，它会当成真值：
*     · 这些人会被错误地分进"低消费组"（999 元）
*     · 均值、标准差、相关系数全部被污染
*   另外还有 3 条 18000 / 25000 / 32000 的极端值，把均值从 1783 拉到 1819。
* ---------------------------------------------------------------------------
FREQUENCIES VARIABLES=allowance
  /STATISTICS=MEAN MEDIAN MINIMUM MAXIMUM
  /FORMAT=NOTABLE
  /ORDER=ANALYSIS.

* 正确做法：声明为缺失值（保留原始值 999，但分析时自动排除）
MISSING VALUES allowance (999).
* 极端但不一定是错的（18000/25000 元）不能直接删，要在论文里说明处理理由，
* 或用 5%/95% 缩尾（Winsorize）处理 —— 这一步决定论文的严谨程度

* ---------------------------------------------------------------------------
* 【坑 4】真缺失：anxiety 60 条 / phone_bed 80 条 / allowance 50 条
* ---------------------------------------------------------------------------
DESCRIPTIVES VARIABLES=allowance anxiety phone_bed
  /STATISTICS=MEAN STDDEV MIN MAX
  /MISSING=LISTWISE.
* → 对比"个案数"：≈1940 / 1940 / 1920，缺失量一目了然

* 进阶（可选展示）：缺失机制与多重插补
*   MCAR（完全随机缺失）→ 直接删或均值填补都还行
*   MAR （随机缺失）    → 推荐多重插补 MICE
*   MNAR（非随机缺失）  → 只能做敏感性分析
*   菜单：分析 → 多重插补 → 插补缺失数据值
* MVA VARIABLES=allowance anxiety phone_bed
  /MPATTERN /DESCRIPTIVES.

* ---------------------------------------------------------------------------
* 【坑 5】单位不统一：sv_time 是"分钟"，回归系数会小到没法解释
*   解决：计算变量，换算成小时
* ---------------------------------------------------------------------------
COMPUTE sv_hour = sv_time / 60.
VARIABLE LABELS sv_hour '短视频日均时长(小时)'.
FORMATS sv_hour (F5.2).
EXECUTE.
DESCRIPTIVES VARIABLES=sv_time sv_hour /STATISTICS=MEAN STDDEV MIN MAX.

* ---------------------------------------------------------------------------
* 【坑 6】连续变量不能直接进方差分析：把生活费切成低/中/高三档
*   用三分位（tertile）而不是随便定 1000/2000，这样三组人数才均衡
* ---------------------------------------------------------------------------
RANK VARIABLES=allowance (A)
  /NTILES(3) INTO allowance_cat
  /PRINT=YES
  /TIES=MEAN.
EXECUTE.
VALUE LABELS allowance_cat 1 '低' 2 '中' 3 '高'.
VARIABLE LABELS allowance_cat '生活费三档'.
VARIABLE LEVEL allowance_cat (ORDINAL).
FORMATS allowance_cat (F1.0).
FREQUENCIES VARIABLES=allowance_cat.

* ---------------------------------------------------------------------------
* 【坑 7】个案筛选与文件拆分：只看大一学生 / 按性别分组出表
* ---------------------------------------------------------------------------
* 7a. 筛选：只保留大一（演示完记得关掉，否则后面所有分析都只剩大一）
USE ALL.
COMPUTE filter_$ = (grade = 1).
VARIABLE LABELS filter_$ 'grade = 1 (FILTER)'.
VALUE LABELS filter_$ 0 '未选中' 1 '选中'.
FORMATS filter_$ (F1.0).
FILTER BY filter_$.
EXECUTE.
DESCRIPTIVES VARIABLES=gpa /STATISTICS=MEAN STDDEV N.
FILTER OFF.
USE ALL.
EXECUTE.

* 7b. 拆分文件：按性别分别出描述统计（不是筛选，是"分组出表"）
SORT CASES BY sex.
SPLIT FILE LAYERED BY sex.
DESCRIPTIVES VARIABLES=gpa sleep_hour /STATISTICS=MEAN STDDEV.
SPLIT FILE OFF.
* ★ SPLIT FILE 忘了关，后面所有表都会莫名其妙变成两组 —— 汇报时最容易翻车的地方

* ---------------------------------------------------------------------------
* 8. 文件合并的两种情形（了解即可，本数据不强制演示）
* ---------------------------------------------------------------------------
* 添加个案（同样的变量，不同的人）：
*   ADD FILES /FILE=* /FILE='data\另一批问卷.sav'.
* 添加变量（同一批人，多测了一次）：
*   MATCH FILES /FILE=* /TABLE='data\intervention.sav' /BY id.
* 前提：BY 的键变量必须同名同类型，且先排序。

* ---------------------------------------------------------------------------
* 9. 保存为分析用数据集
* ---------------------------------------------------------------------------
VARIABLE WIDTH ALL (12).
SAVE OUTFILE='data\survey_clean_from_raw.sav'
  /COMPRESSED.
* 比较：和仓库里预置的 survey_clean.sav 应该完全一致（N=2000，男1082/女918）
