# -*- coding: utf-8 -*-
"""
生成《大学生短视频使用、睡眠质量与学业表现》课程汇报数据集
- 主样本 N=2000 横断面问卷（脏数据版 + 干净版）
- 子样本 n=120 睡眠干预实验（前测/中测/后测）
"""
import json, os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(BASE, "data"), exist_ok=True)
rng = np.random.default_rng(20241129)
N = 2000

def z(x):
    x = np.asarray(x, float)
    return (x - x.mean()) / x.std(ddof=0)

def sigmoid(x):
    return 1 / (1 + np.exp(-x))

# ---------- 人口学 ----------
sex   = rng.binomial(1, 0.47, N) + 1                      # 1男 2女
grade = rng.choice([1, 2, 3, 4], N, p=[0.28, 0.27, 0.25, 0.20])
major = rng.choice([1, 2, 3, 4, 5], N, p=[0.30, 0.22, 0.28, 0.12, 0.08])
urban = rng.binomial(1, 0.42, N) + 1                      # 1城市 2农村

# ---------- 生活费（右偏） ----------
allowance = np.exp(rng.normal(7.30, 0.40, N)) * np.where(urban == 1, 1.18, 1.0)
allowance = allowance * rng.lognormal(0, 0.12, N)

# ---------- 短视频时长（右偏 + 年级/性别效应） ----------
sv_time = (np.exp(rng.normal(4.30, 0.52, N))
           + 7.0 * (grade - 1)
           + 11.0 * (sex == 2)
           + 6.0 * (urban == 2)
           + rng.normal(0, 12, N))
sv_time = np.clip(sv_time, 5, 600)

phone_bed = 0.42 * sv_time + rng.normal(12, 18, N)
phone_bed = np.clip(phone_bed, 0, 480)

# ---------- 睡眠时长（近似正态） ----------
sleep_hour = (7.35 - 0.40 * z(sv_time) - 0.10 * (grade - 1)
              - 0.12 * (sex == 2) + rng.normal(0, 1.00, N))
sleep_hour = np.clip(sleep_hour, 2.0, 11.0)

# ---------- 焦虑 ----------
anxiety = (42 - 2.55 * (sleep_hour - 7.35) + 0.55 * z(sv_time)
           + 3.0 * (sex == 2) + rng.normal(0, 7.0, N))
anxiety = np.clip(anxiety, 20, 85)

# ---------- 睡眠质量 PSQI（越高越差） ----------
psqi = (7.0 - 2.15 * (sleep_hour - 7.35) + 0.050 * (anxiety - 42)
        + 0.78 * (sex == 2) + 0.30 * (grade - 1) + rng.normal(0, 2.1, N))
psqi = np.clip(psqi, 0, 21)

# ---------- 学业成绩 GPA ----------
gpa = (3.25 + 0.082 * (sleep_hour - 7.35) - 0.105 * z(sv_time)
       - 0.0030 * (anxiety - 42) + 0.04 * (sex == 1)
       + 0.03 * (urban == 1) + rng.normal(0, 0.40, N))
gpa = np.clip(gpa, 1.60, 4.00)

# ---------- 挂科（二分类） ----------
lin = -2.55 - 0.50 * (sleep_hour - 7.35) + 0.28 * z(sv_time) + 0.020 * (anxiety - 42)
fail = rng.binomial(1, sigmoid(lin))

# ---------- 作息 ----------
stay_up = rng.binomial(1, sigmoid(-1.35 + 0.35 * z(sv_time) - 0.45 * (sleep_hour - 7.35)))

# ---------- 李克特题项 ----------
def likert(latent):
    return np.clip(np.rint(latent + rng.normal(0, 0.7, N)), 1, 5).astype(int)

engage = likert(3.15 + 0.38 * z(gpa) - 0.15 * z(sv_time) + 0.10 * z(anxiety))
satis  = likert(3.40 - 0.85 * z(psqi) + 0.25 * z(gpa))

df = pd.DataFrame({
    "id": [f"2024{i:04d}" for i in range(1, N + 1)],
    "sex": sex, "grade": grade, "major": major, "urban": urban,
    "allowance": allowance.round(0),
    "sv_time": sv_time.round(0),
    "phone_bed": phone_bed.round(0),
    "sleep_hour": sleep_hour.round(1),
    "psqi": psqi.round(1),
    "anxiety": anxiety.round(1),
    "gpa": gpa.round(2),
    "engage": engage, "satis": satis,
    "stay_up": stay_up, "fail": fail,
})

# ================= 脏数据注入（仅 raw 版） =================
raw = df.copy()
# 1) 缺失
for col, p in [("anxiety", 0.030), ("allowance", 0.025), ("phone_bed", 0.040)]:
    idx = rng.choice(N, int(N * p), replace=False)
    raw.loc[idx, col] = np.nan
# 2) 缺失值误码 999
idx999 = rng.choice(N, 8, replace=False)
raw.loc[idx999, "allowance"] = 999
# 3) 性别列混入文字（演示字符串变量问题）
idxT = rng.choice(N, 15, replace=False)
raw["sex"] = raw["sex"].astype(object)
raw.loc[idxT, "sex"] = np.where(raw.loc[idxT, "sex"] == 1, "男", "女")
# 4) 异常值
raw.loc[rng.choice(N, 6, replace=False), "sv_time"] = rng.choice([900, 1050, 1200, 1380], 6)
raw.loc[rng.choice(N, 4, replace=False), "sleep_hour"] = [2.0, 2.2, 2.5, 10.8]
raw.loc[rng.choice(N, 3, replace=False), "allowance"] = [18000, 25000, 32000]
# 5) 重复个案
dup = raw.sample(5, random_state=7)
raw = pd.concat([raw, dup], ignore_index=True).sample(frac=1, random_state=11).reset_index(drop=True)

# ================= 干预子样本 =================
M = 120
grp = np.array([1] * 60 + [0] * 60)
rng.shuffle(grp)
base = rng.normal(11.0, 3.0, M)
pre = np.clip(base, 0, 21)
mid = np.clip(pre + np.where(grp == 1, -1.6, 0.1) + rng.normal(0, 1.2, M), 0, 21)
post = np.clip(pre + np.where(grp == 1, -3.1, 0.2) + rng.normal(0, 1.4, M), 0, 21)
inter = pd.DataFrame({
    "vid": [f"V{i:03d}" for i in range(1, M + 1)],
    "grp": grp, "pre_score": pre.round(1),
    "mid_score": mid.round(1), "post_score": post.round(1),
})

# ================= 落盘 =================
raw.to_csv(os.path.join(BASE, "data", "survey_raw.csv"), index=False, encoding="utf-8-sig")
df.to_csv(os.path.join(BASE, "data", "survey_clean.csv"), index=False, encoding="utf-8-sig")
inter.to_csv(os.path.join(BASE, "data", "intervention.csv"), index=False, encoding="utf-8-sig")

# 脏数据版 Excel（第2章导入演示用）
raw_x = raw.copy()
raw_x.to_excel(os.path.join(BASE, "data", "survey_raw.xlsx"), index=False)

# 干净版 .sav（带变量标签/值标签/测量尺度）
import pyreadstat
labels = ["编号", "性别", "年级", "专业类别", "生源地", "月生活费(元)",
          "短视频日均时长(分钟)", "睡前手机使用时长(分钟)", "日均睡眠时长(小时)",
          "睡眠质量PSQI总分", "焦虑自评得分", "学业成绩GPA", "学习投入(1-5)",
          "睡眠满意度(1-5)", "是否常熬夜", "是否挂科"]
vlabels = {
    "sex": {1: "男", 2: "女"},
    "grade": {1: "大一", 2: "大二", 3: "大三", 4: "大四"},
    "major": {1: "文科", 2: "理科", 3: "工科", 4: "医科", 5: "艺术"},
    "urban": {1: "城市", 2: "农村"},
    "stay_up": {0: "否", 1: "是"},
    "fail": {0: "未挂科", 1: "挂科"},
}
measure = {"id": "nominal", "sex": "nominal", "grade": "ordinal", "major": "nominal",
           "urban": "nominal", "allowance": "scale", "sv_time": "scale",
           "phone_bed": "scale", "sleep_hour": "scale", "psqi": "scale",
           "anxiety": "scale", "gpa": "scale", "engage": "ordinal", "satis": "ordinal",
           "stay_up": "nominal", "fail": "nominal"}
pyreadstat.write_sav(df, os.path.join(BASE, "data", "survey_clean.sav"),
                     file_label="大学生短视频使用与睡眠质量调查",
                     column_labels=labels,
                     variable_value_labels=vlabels,
                     variable_measure=measure)
pyreadstat.write_sav(inter, os.path.join(BASE, "data", "intervention.sav"),
                     file_label="睡眠干预实验（前后测）",
                     column_labels=["被试编号", "分组", "前测PSQI", "中测PSQI", "后测PSQI"],
                     variable_value_labels={"grp": {0: "对照组", 1: "干预组"}},
                     variable_measure={"vid": "nominal", "grp": "nominal",
                                       "pre_score": "scale", "mid_score": "scale",
                                       "post_score": "scale"})

# ================= 诊断输出 =================
from scipy import stats
out = {}
pear = lambda a, b: stats.pearsonr(a, b)
s, d = df, df
out["n_clean"] = len(s)
out["r_sv_sleep"] = pear(s.sv_time, s.sleep_hour)
out["r_sv_gpa"] = pear(s.sv_time, s.gpa)
out["r_sleep_gpa"] = pear(s.sleep_hour, s.gpa)
out["r_anx_gpa"] = pear(s.anxiety, s.gpa)
out["r_sleep_anx"] = pear(s.sleep_hour, s.anxiety)
m = s.loc[s.sex == 1, "psqi"]; f = s.loc[s.sex == 2, "psqi"]
out["t_sex_psqi"] = stats.ttest_ind(m, f, equal_var=False) + (m.mean(), f.mean(), m.std(), f.std())
out["mean_psqi_by_grade"] = s.groupby("grade").psqi.agg(["mean", "std", "count"]).to_dict("index")
groups = [g.psqi.values for _, g in s.groupby("grade")]
out["anova_grade"] = stats.f_oneway(*groups)
out["mean_sv_by_urban"] = s.groupby("urban").sv_time.mean().to_dict()
us = s.loc[s.urban == 1, "sv_time"]; ru = s.loc[s.urban == 2, "sv_time"]
out["mwu_urban"] = stats.mannwhitneyu(us, ru)
out["mw_means"] = (us.mean(), ru.mean(), us.median(), ru.median())
out["tab_sex_stayup"] = pd.crosstab(s.sex, s.stay_up).to_dict()
out["chi2_sex_stayup"] = stats.chi2_contingency(pd.crosstab(s.sex, s.stay_up))
out["desc"] = s[["gpa", "sleep_hour", "psqi", "anxiety", "sv_time", "allowance"]].describe().to_dict()
out["skew"] = s[["gpa", "sleep_hour", "psqi", "sv_time", "allowance"]].skew().to_dict()
out["kurt"] = s[["gpa", "sleep_hour", "psqi", "sv_time", "allowance"]].kurt().to_dict()
out["fail_rate"] = float(s.fail.mean())
out["stayup_rate"] = float(s.stay_up.mean())
for g in (0, 1):
    sub = inter.loc[inter.grp == g]
    out[f"paired_{g}"] = stats.ttest_rel(sub.pre_score, sub.post_score) + (
        sub.pre_score.mean(), sub.post_score.mean())
out["n_inter"] = len(inter)

# 多元回归（numpy 最小二乘）
X = np.column_stack([np.ones(len(s)), s.sleep_hour, s.sv_time, s.anxiety,
                     (s.sex == 1).astype(float), s.grade, s.allowance])
y = s.gpa.values
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
res = y - X @ beta
dfe = len(y) - X.shape[1]
sse = float(res @ res)
sst = float(((y - y.mean()) ** 2).sum())
r2 = 1 - sse / sst
sigma2 = sse / dfe
cov = sigma2 * np.linalg.inv(X.T @ X)
se = np.sqrt(np.diag(cov))
tvals = beta / se
out["reg"] = {
    "names": ["const", "sleep_hour", "sv_time", "anxiety", "male", "grade", "allowance"],
    "b": beta.tolist(), "se": se.tolist(), "t": tvals.tolist(),
    "r2": r2, "adj_r2": 1 - (1 - r2) * (len(y) - 1) / dfe, "f": (r2 / 6) / ((1 - r2) / dfe),
}
# VIF
Xs = X[:, 1:]
vifs = []
for i in range(Xs.shape[1]):
    others = np.delete(Xs, i, axis=1)
    A = np.column_stack([np.ones(len(y)), others])
    bb, *_ = np.linalg.lstsq(A, Xs[:, i], rcond=None)
    rr = Xs[:, i] - A @ bb
    r2i = 1 - (rr @ rr) / ((Xs[:, i] - Xs[:, i].mean()) ** 2).sum()
    vifs.append(1 / (1 - r2i))
out["vif"] = vifs

def conv(o):
    if isinstance(o, np.ndarray):
        return [conv(x) for x in o.tolist()]
    if isinstance(o, tuple):
        return [conv(x) for x in o]
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, dict):
        return {str(k): conv(v) for k, v in o.items()}
    if isinstance(o, list):
        return [conv(x) for x in o]
    return o

with open(os.path.join(BASE, "tools", "stats.json"), "w", encoding="utf-8") as f:
    json.dump(conv(out), f, ensure_ascii=False, indent=1)

print(json.dumps(conv({k: out[k] for k in ["n_clean", "r_sv_sleep", "r_sv_gpa", "r_sleep_gpa",
                                           "t_sex_psqi", "anova_grade", "mwu_urban", "reg"]}),
                 ensure_ascii=False, indent=1))
print("\nOK  raw rows:", len(raw), " clean:", len(df), " inter:", len(inter))
