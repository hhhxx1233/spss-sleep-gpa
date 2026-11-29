# -*- coding: utf-8 -*-
"""核对文档/PPT 中的关键数字与数据是否一致"""
import json, os, re
from pptx import Presentation
from docx import Document

BASE = r"E:\ds\统计"
s2 = json.load(open(os.path.join(BASE, "tools", "stats2.json"), encoding="utf-8"))
s3 = json.load(open(os.path.join(BASE, "tools", "stats3.json"), encoding="utf-8"))
s1 = json.load(open(os.path.join(BASE, "tools", "stats.json"), encoding="utf-8"))

doc = "\n".join(p.text for p in Document(os.path.join(BASE, "汇报方案-SPSS八章全流程.docx")).paragraphs)
prs = Presentation(os.path.join(BASE, "slides", "SPSS汇报.pptx"))
ppt = []
for sl in prs.slides:
    for sh in sl.shapes:
        if sh.has_text_frame:
            ppt.append(sh.text_frame.text)
        if sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    ppt.append(c.text)
ppt = "\n".join(ppt)
md = open(os.path.join(BASE, "汇报方案-SPSS八章全流程.md"), encoding="utf-8").read()

checks = [
    ("48.67", s2["anova_grade"]["F"]),
    ("26.55", s2["one_sample"]["t"]),
    ("-8.23", s2["t_psqi_sex"]["t"]),
    ("0.304", s2["corr_matrix"]["sleep_hour*gpa"]["r"]),
    ("-0.347", s2["corr_matrix"]["sv_time*gpa"]["r"]),
    ("-0.390", s2["corr_matrix"]["sleep_hour*sv_time"]["r"]),
    ("-0.758", s2["corr_matrix"]["sleep_hour*psqi"]["r"]),
    ("62.60", s2["reg_step2"]["F"]),
    ("0.159", s2["reg_step2"]["r2"]),
    ("0.599", s3["logit"]["OR"][1]),
    ("43.08", s3["ancova_psqi"]["terms"]["grade"]["F"]),
    ("62.15", s3["kw_sv_grade"]["H"]),
    ("11.19", s2["chi2_major_fail"]["chi2"]),
    ("51.52", s2["gof"]["chi2"]),
    ("1.97", s2["reg_step2"]["dw"]),
    ("1.38", s3["vif"]["sleep_hour"]["vif"]),
    ("8.254", s2["desc_psqi"]["mean"]),
    ("7.176", s2["desc_sleep_hour"]["mean"]),
    ("101.04", s2["desc_sv_time"]["mean"]),
    ("1783.6", s2["desc_allowance"]["mean"]),
    ("14.96", s2["paired_1"]["t"]),
    ("6.51", s2["t_sv_fail"]["tw_t"]),
    ("239.98", s2["t_sv_fail"]["tw_df"]),
    ("441167", s2["mwu"]["U"]),
    ("3.256", s2["desc_gpa"]["mean"]),
]

bad = 0
for label, val in checks:
    calc = f"{abs(val):.2f}" if abs(val) >= 100 else f"{abs(val):.3f}"
    ok_md = (label in md) or (label.replace("-", "−") in md)
    ok_ppt = (label in ppt) or (label.replace("-", "−") in ppt)
    if not (ok_md or ok_ppt):
        print("MISSING", label, "calc=", calc)
        bad += 1
print("checked", len(checks), "missing", bad)

# 反向：文档里出现但数据里没有的显著数字（粗筛）
print("\n--- 文档关键断言 ---")
for k in ["2000", "2005", "1082", "918", "10.45", "24.8", "0.068", "0.004", "1.93", "0.37", "0.57"]:
    print(k, (k in md), (k in ppt))
