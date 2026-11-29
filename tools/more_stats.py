# -*- coding: utf-8 -*-
"""补算各章参数表要引用的统计量（尽量与 SPSS 输出口径一致）"""
import json, os
import numpy as np
import pandas as pd
from scipy import stats

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(BASE, "data", "survey_clean.csv"))
it = pd.read_csv(os.path.join(BASE, "data", "intervention.csv"))
R = {}

def ci_t(mean, sd, n, conf=0.95):
    tc = stats.t.ppf(0.5 + conf / 2, n - 1)
    se = sd / np.sqrt(n)
    return mean - tc * se, mean + tc * se, se

# ---------- 第3章 描述 ----------
for v in ["gpa", "sleep_hour", "psqi", "sv_time", "allowance", "anxiety"]:
    x = df[v].dropna()
    lo, hi, se = ci_t(x.mean(), x.std(ddof=1), len(x))
    R[f"desc_{v}"] = dict(n=len(x), mean=x.mean(), sd=x.std(ddof=1), se=se,
                          median=x.median(), q1=x.quantile(.25), q3=x.quantile(.75),
                          skew=x.skew(), kurt=x.kurt(), lo=lo, hi=hi,
                          cv=x.std(ddof=1) / x.mean() * 100)
R["counts"] = dict(sex=df.sex.value_counts().to_dict(),
                   grade=df.grade.value_counts().sort_index().to_dict(),
                   urban=df.urban.value_counts().to_dict(),
                   major=df.major.value_counts().sort_index().to_dict(),
                   fail=int(df.fail.sum()), stay_up=int(df.stay_up.sum()))

# ---------- 第4章 参数检验 ----------
x = df.gpa.dropna()
t, p = stats.ttest_1samp(x, 3.0)
R["one_sample"] = dict(t=t, p=p, df=len(x) - 1, mean=x.mean(), diff=x.mean() - 3.0,
                       sd=x.std(ddof=1), ci=ci_t(x.mean(), x.std(ddof=1), len(x))[:2],
                       d=(x.mean() - 3.0) / x.std(ddof=1))

def ind(a, b):
    lev = stats.levene(a, b, center="mean")
    t = stats.ttest_ind(a, b, equal_var=True)
    tw = stats.ttest_ind(a, b, equal_var=False)
    n1, n2 = len(a), len(b)
    sp = np.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
    d = (a.mean() - b.mean()) / sp
    se = sp * np.sqrt(1 / n1 + 1 / n2)
    return dict(n1=n1, n2=n2, m1=a.mean(), m2=b.mean(), s1=a.std(ddof=1), s2=b.std(ddof=1),
                lev_F=lev.statistic, lev_p=lev.pvalue,
                t=t.statistic, p=t.pvalue, df=n1 + n2 - 2,
                tw_t=tw.statistic, tw_p=tw.pvalue, tw_df=tw.df,
                diff=a.mean() - b.mean(), se=se, d=d,
                ci=ci_t(a.mean() - b.mean(), sp * np.sqrt(1 / n1 + 1 / n2), n1 + n2 - 2)[:2])

R["t_psqi_sex"] = ind(df.loc[df.sex == 1, "psqi"], df.loc[df.sex == 2, "psqi"])
R["t_sv_fail"] = ind(df.loc[df.fail == 1, "sv_time"], df.loc[df.fail == 0, "sv_time"])
R["t_sleep_stayup"] = ind(df.loc[df.stay_up == 0, "sleep_hour"], df.loc[df.stay_up == 1, "sleep_hour"])

for g in (1, 0):
    s = it.loc[it.grp == g]
    t, p = stats.ttest_rel(s.pre_score, s.post_score)
    d = s.pre_score - s.post_score
    R[f"paired_{g}"] = dict(n=len(s), m1=s.pre_score.mean(), s1=s.pre_score.std(ddof=1),
                            m2=s.post_score.mean(), s2=s.post_score.std(ddof=1),
                            t=t, p=p, df=len(s) - 1, mdiff=d.mean(), sdiff=d.std(ddof=1),
                            ci=ci_t(d.mean(), d.std(ddof=1), len(d))[:2],
                            dz=d.mean() / d.std(ddof=1))

# ---------- 第5章 方差分析 ----------
groups = [df.loc[df.grade == g, "psqi"].values for g in (1, 2, 3, 4)]
f, p = stats.f_oneway(*groups)
ssb = sum(len(g) * (g.mean() - df.psqi.mean()) ** 2 for g in groups)
sst = ((df.psqi - df.psqi.mean()) ** 2).sum()
R["anova_grade"] = dict(F=f, p=p, df1=3, df2=len(df) - 4, ssb=ssb, ssw=sst - ssb,
                        eta2=ssb / sst, omega2=(ssb - 3 * (sst - ssb) / (len(df) - 4)) / (sst + (sst - ssb) / (len(df) - 4)))
tk = stats.tukey_hsd(*groups)
R["tukey"] = {"pairs": [], }
lbl = {0: "1-2", 1: "1-3", 2: "1-4", 3: "2-3", 4: "2-4", 5: "3-4"}
for i in range(4):
    for j in range(i + 1, 4):
        R["tukey"]["pairs"].append(dict(pair=f"{i+1}-{j+1}", diff=groups[i].mean() - groups[j].mean(),
                                        p=tk.pvalue[i, j], lo=tk.confidence_interval().low[i, j],
                                        hi=tk.confidence_interval().high[i, j]))

# ---- 通用 OLS（效应编码，Type III SS）----
def design(A, B=None):
    cols = [np.ones(len(A))]
    lv = np.unique(A)
    for a in lv[1:]:
        cols.append((A == a).astype(float) - (A == lv[0]).astype(float))
    if B is not None:
        lvb = np.unique(B)
        for b in lvb[1:]:
            cols.append((B == b).astype(float) - (B == lvb[0]).astype(float))
        for a in lv[1:]:
            for b in lvb[1:]:
                cols.append(((A == a) & (B == b)).astype(float)
                            - ((A == a) & (B == lvb[0])).astype(float)
                            - ((A == lv[0]) & (B == b)).astype(float)
                            + ((A == lv[0]) & (B == lvb[0])).astype(float))
    return np.column_stack(cols)

def sse(X, y):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    return float(r @ r), b

def type3(y, X_full, blocks):
    """blocks: list of column slices to test"""
    s_full, b = sse(X_full, y)
    dfe = len(y) - X_full.shape[1]
    mse = s_full / dfe
    out = {}
    for name, sl in blocks.items():
        keep = [i for i in range(X_full.shape[1]) if i not in sl]
        s_red, _ = sse(X_full[:, keep], y)
        ss = s_red - s_full
        dfn = len(sl)
        out[name] = dict(SS=ss, df=dfn, F=(ss / dfn) / mse, eta2=ss / (ss + s_full))
    return out, s_full, dfe, b

A = df.sex.values.astype(float); B = df.urban.values.astype(float)
Xf = design(A, B)
blocks = {"sex": [1], "urban": [2], "sex*urban": [3]}
r3, ssf, dfe, bb = type3(df.gpa.values, Xf, blocks)
R["twoway"] = {"terms": r3, "sse": ssf, "dfe": dfe,
               "cells": df.groupby(["sex", "urban"]).gpa.agg(["mean", "std", "count"]).to_dict("index")}

# ANCOVA：grade 对 gpa，控制 allowance
G = df.grade.values.astype(float)
cov = df.allowance.values.astype(float)
Xa = design(G)
Xa = np.column_stack([Xa, cov])
blocks = {"grade": [1, 2, 3], "allowance": [4]}
r3a, ssf2, dfe2, b2 = type3(df.gpa.values, Xa, blocks)
R["ancova"] = {"terms": r3a, "dfe": dfe2}

# 重复测量混合设计 2(组)×3(时点)
long = it.melt(id_vars=["vid", "grp"], value_vars=["pre_score", "mid_score", "post_score"],
               var_name="time", value_name="y")
Gg = long.grp.values.astype(float)
Tt = pd.Categorical(long.time, ["pre_score", "mid_score", "post_score"]).codes.astype(float)
Xr = design(Gg, Tt)
blocks = {"grp": [1], "time": [2, 3], "grp*time": [4, 5]}
r3r, ssf3, dfe3, _ = type3(long.y.values.astype(float), Xr, blocks)
R["rm"] = {"terms": r3r, "dfe": dfe3,
           "means": long.groupby(["grp", "time"]).y.mean().to_dict()}

# ---------- 第6章 非参数 ----------
for v in ["sv_time", "allowance", "gpa", "sleep_hour", "psqi"]:
    x = df[v].dropna()
    ks = stats.kstest((x - x.mean()) / x.std(ddof=1), "norm")
    sw = stats.shapiro(x.sample(500, random_state=1))
    R[f"norm_{v}"] = dict(ks_D=ks.statistic, ks_p=ks.pvalue, sw_W=sw.statistic, sw_p=sw.pvalue)

us = df.loc[df.urban == 1, "sv_time"]; ru = df.loc[df.urban == 2, "sv_time"]
mwu = stats.mannwhitneyu(us, ru, alternative="two-sided")
R["mwu"] = dict(U=mwu.statistic, p=mwu.pvalue, z=stats.norm.isf(mwu.pvalue / 2),
                n1=len(us), n2=len(ru), m1=us.mean(), m2=ru.mean(),
                med1=us.median(), med2=ru.median(), r=mwu.statistic / (len(us) * len(ru)) * 2 - 1)

kwg = [df.loc[df.major == m, "allowance"].dropna().values for m in (1, 2, 3, 4, 5)]
kw = stats.kruskal(*kwg)
R["kw"] = dict(H=kw.statistic, p=kw.pvalue, df=4,
               means={m: float(np.mean(g)) for m, g in zip((1, 2, 3, 4, 5), kwg)},
               medians={m: float(np.median(g)) for m, g in zip((1, 2, 3, 4, 5), kwg)},
               n={m: len(g) for m, g in zip((1, 2, 3, 4, 5), kwg)})

t = it.loc[it.grp == 1]
w = stats.wilcoxon(t.pre_score, t.post_score)
R["wilcoxon"] = dict(W=w.statistic, p=w.pvalue,
                     med1=t.pre_score.median(), med2=t.post_score.median(),
                     d=t.pre_score - t.post_score, npos=int((t.post_score < t.pre_score).sum()),
                     nneg=int((t.post_score > t.pre_score).sum()))

ct = pd.crosstab(df.major, df.fail)
c2 = stats.chi2_contingency(ct, correction=False)
R["chi2_major_fail"] = dict(table=ct.to_dict(), chi2=c2[0], p=c2[1], dof=c2[2],
                            expected=c2[3].tolist(), n=int(ct.values.sum()),
                            cramer=np.sqrt(c2[0] / (ct.values.sum() * (min(ct.shape) - 1))))
ct2 = pd.crosstab(df.sex, df.stay_up)
c2b = stats.chi2_contingency(ct2, correction=False)
R["chi2_sex_stayup"] = dict(table=ct2.to_dict(), chi2=c2b[0], p=c2b[1], dof=c2b[2],
                            expected=c2b[3].tolist(), phi=np.sqrt(c2b[0] / ct2.values.sum()))
gc = df.grade.value_counts().sort_index().values
gf = stats.chisquare(gc)
R["gof"] = dict(obs=gc.tolist(), expected=[len(df) / 4] * 4, chi2=gf.statistic, p=gf.pvalue)

# ---------- 第7章 相关 ----------
def pear(a, b):
    r, p = stats.pearsonr(a, b)
    return dict(r=r, p=p, r2=r * r)

R["corr_matrix"] = {}
vs = ["sleep_hour", "sv_time", "gpa", "psqi", "anxiety"]
for i, a in enumerate(vs):
    for b in vs[i + 1:]:
        d = df[[a, b]].dropna()
        R["corr_matrix"][f"{a}*{b}"] = pear(d[a], d[b])
d = df[["sv_time", "gpa"]].dropna()
sp = stats.spearmanr(d.sv_time, d.gpa)
R["spearman"] = dict(rho=sp.statistic, p=sp.pvalue)
d = df[["sleep_hour", "gpa"]].dropna()
kt = stats.kendalltau(d.sleep_hour, d.gpa)
R["kendall"] = dict(tau=kt.statistic, p=kt.pvalue)
# 偏相关 gpa~sleep | anxiety
d = df[["gpa", "sleep_hour", "anxiety"]].dropna()
r_xy = pear(d.gpa, d.sleep_hour)["r"]; r_xz = pear(d.gpa, d.anxiety)["r"]; r_yz = pear(d.sleep_hour, d.anxiety)["r"]
pr = (r_xy - r_xz * r_yz) / np.sqrt((1 - r_xz ** 2) * (1 - r_yz ** 2))
n = len(d)
tt = pr * np.sqrt((n - 3) / (1 - pr ** 2))
R["partial"] = dict(r=pr, t=tt, p=2 * (1 - stats.t.cdf(abs(tt), n - 3)), df=n - 3,
                    zero_order=r_xy, r_xz=r_xz, r_yz=r_yz)

# ---------- 第8章 回归 ----------
def ols(y, X, names):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ b
    dfe = len(y) - X.shape[1]
    sse_ = float(res @ res)
    sst = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - sse_ / sst
    mse = sse_ / dfe
    cov = mse * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    t = b / se
    p = 2 * (1 - stats.t.cdf(np.abs(t), dfe))
    beta = b.copy()
    sy = y.std(ddof=0)
    for i in range(1, X.shape[1]):
        beta[i] = b[i] * X[:, i].std(ddof=0) / sy
    return dict(names=names, b=b.tolist(), se=se.tolist(), t=t.tolist(), p=p.tolist(),
                beta=beta.tolist(), r2=r2, adj=1 - (1 - r2) * (len(y) - 1) / dfe,
                F=(r2 / (X.shape[1] - 1)) / ((1 - r2) / dfe), dfe=dfe,
                sse=sse_, sst=sst, mse=mse, dw=float(np.sum(np.diff(res) ** 2) / sse_),
                res=res)

y = df.gpa.values
X1 = np.column_stack([np.ones(len(df)), df.sleep_hour, df.sv_time])
X2 = np.column_stack([np.ones(len(df)), df.sleep_hour, df.sv_time, df.anxiety,
                      (df.sex == 1).astype(float), df.grade, df.allowance])
m1 = ols(y, X1, ["const", "sleep_hour", "sv_time"])
m2 = ols(y, X2, ["const", "sleep_hour", "sv_time", "anxiety", "male", "grade", "allowance"])
dF = (m2["r2"] - m1["r2"]) / 4 / ((1 - m2["r2"]) / m2["dfe"])
R["reg_step1"] = m1
R["reg_step2"] = m2
R["dr2"] = dict(dr2=m2["r2"] - m1["r2"], dF=dF, p=1 - stats.f.cdf(dF, 4, m2["dfe"]))
R["reg_step2"].pop("res")
R["reg_step1"].pop("res")

# VIF
def vif(X, names):
    out = {}
    for i in range(1, X.shape[1]):
        yv = X[:, i]
        others = np.delete(X, i, axis=1)
        b, *_ = np.linalg.lstsq(others, yv, rcond=None)
        r = yv - others @ b
        r2 = 1 - (r @ r) / ((yv - yv.mean()) ** 2).sum()
        out[names[i]] = dict(vif=1 / (1 - r2), tol=1 - r2)
    return out

R["vif"] = vif(X2, ["const", "sleep_hour", "sv_time", "anxiety", "male", "grade", "allowance"])

# logistic 回归 fail ~ sleep + sv + anxiety
Xl = np.column_stack([np.ones(len(df)), df.sleep_hour, df.sv_time, df.anxiety])
yl = df.fail.values.astype(float)
b = np.zeros(Xl.shape[1])
for _ in range(60):
    eta = Xl @ b
    mu = 1 / (1 + np.exp(-eta))
    W = mu * (1 - mu)
    H = Xl.T @ (Xl * W[:, None])
    g = Xl.T @ (yl - mu)
    step = np.linalg.solve(H, g)
    b += step
    if np.max(np.abs(step)) < 1e-10:
        break
eta = Xl @ b; mu = 1 / (1 + np.exp(-eta))
se = np.sqrt(np.diag(np.linalg.inv(Xl.T @ (Xl * (mu * (1 - mu))[:, None]))))
R["logit"] = dict(names=["const", "sleep_hour", "sv_time", "anxiety"], b=b.tolist(),
                  se=se.tolist(), wald=((b / se) ** 2).tolist(), p=(2 * (1 - stats.norm.cdf(np.abs(b / se)))).tolist(),
                  OR=np.exp(b).tolist(), or_lo=np.exp(b - 1.96 * se).tolist(),
                  or_hi=np.exp(b + 1.96 * se).tolist())

def conv(o):
    if isinstance(o, pd.Series):
        return conv(o.tolist())
    if isinstance(o, np.ndarray):
        return conv(o.tolist())
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, dict):
        return {str(k): conv(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [conv(x) for x in o]
    return o

with open(os.path.join(BASE, "tools", "stats2.json"), "w", encoding="utf-8") as f:
    json.dump(conv(R), f, ensure_ascii=False, indent=1)

print(json.dumps(conv({k: R[k] for k in ["one_sample", "t_psqi_sex", "t_sv_fail", "paired_1",
                                         "twoway", "ancova", "rm", "mwu", "wilcoxon",
                                         "chi2_sex_stayup", "gof", "partial", "dr2", "logit"]}),
                 ensure_ascii=False, indent=1)[:6000])
