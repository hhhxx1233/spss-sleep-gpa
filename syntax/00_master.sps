* Encoding: UTF-8.
* ============================================================================
* 00_master.sps —— 一键复现全部八章分析
* 用法：SPSS → 文件 → 打开 → 语法 → 选中本文件 → 运行 → 全部
* 说明：本文件只负责按顺序调用各章语法，方便演示"分析过程可复现"。
*       若某章报错，单独打开该章 .sps 修好后重跑即可。
* ============================================================================

* 【重要】把下面这行改成你电脑上项目文件夹的真实路径。
* 路径里不要有中文和空格，否则 SPSS 可能读不到文件。
CD 'E:\ds\统计'.

* 依次执行八章
INSERT FILE='syntax\01_spss_overview.sps'.
INSERT FILE='syntax\02_data_management.sps'.
INSERT FILE='syntax\03_descriptives.sps'.
INSERT FILE='syntax\04_ttest.sps'.
INSERT FILE='syntax\05_anova.sps'.
INSERT FILE='syntax\06_nonparametric.sps'.
INSERT FILE='syntax\07_correlation.sps'.
INSERT FILE='syntax\08_regression.sps'.

* 收尾：把结果窗口另存，方便存档与对比
OUTPUT EXPORT
  /CONTENTS EXPORT=VISIBLE
  /DOCUMENTFILE='output\SPSS_全流程输出.docx'.

TITLE '===== 全部语法执行完毕 ====='.
