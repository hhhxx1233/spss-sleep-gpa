# -*- coding: utf-8 -*-
"""生成 PPT 用图表"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "slides", "figs")
os.makedirs(OUT, exist_ok=True)

FONT = r"C:\Windows\Fonts\msyh.ttc"
fm.fontManager.addfont(FONT)
NAME = fm.FontProperties(fname=FONT).get_name()
plt.rcParams["font.family"] = NAME
plt.rcParams["axes.unicode_minus"] = False

NAVY = "#0F2A44"; BLUE = "#2E7DD1"; GOLD = "#C9A227"; GRAY = "#6B7C8F"
LGRAY = "#D9E2EC"; RED = "#C0392B"; GREEN = "#2E8B57"

df = pd.read_csv(os.path.join(BASE, "data", "survey_clean.csv"))

def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#B8C4D0")
    ax.tick_params(colors=GRAY, labelsize=11)
    ax.grid(axis="y", color=LGRAY, lw=0.8, alpha=0.7)
    ax.set_axisbelow(True)

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=220, bbox_inches="tight",
                facecolor="white", pad_inches=0.15)
    plt.close(fig)

# 1 直方图
fig, ax = plt.subplots(figsize=(7.2, 4.0))
x = df.gpa.values
_, _, patches = ax.hist(x, bins=45, density=True, color=BLUE, alpha=0.75,
                        edgecolor="white", lw=0.6)
patches[-1].set_facecolor(GOLD)
patches[-1].set_alpha(0.9)
mu, sd = x.mean(), x.std(ddof=1)
xs = np.linspace(x.min(), x.max(), 300)
ax.plot(xs, np.exp(-(xs - mu) ** 2 / (2 * sd ** 2)) / (sd * np.sqrt(2 * np.pi)),
        color="#8B5E00", lw=2.4, label="正态曲线")
ax.axvline(mu, color=NAVY, ls="--", lw=1.6)
ax.text(0.02, 0.04, f"均值 {mu:.3f}   偏度 −0.26   峰度 −0.36", transform=ax.transAxes,
        fontsize=10.5, color=NAVY, ha="left", va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none", alpha=0.92))
ax.annotate("5.3% 的学生 GPA = 4.00\n（量表上限 → 天花板效应）", xy=(3.99, 1.22),
            xytext=(2.55, 1.10), fontsize=10.5, color="#8B5E00", ha="left",
            arrowprops=dict(arrowstyle="->", color="#8B5E00", lw=1.1))
ax.set_xlabel("GPA", fontsize=12); ax.set_ylabel("概率密度", fontsize=12)
ax.set_title("学业成绩 GPA 分布（N=2000）", fontsize=14, color=NAVY, pad=12, fontweight="bold")
ax.legend(frameon=False, fontsize=11, loc="upper left")
style(ax); save(fig, "hist_gpa.png")

# 2 箱线图
fig, ax = plt.subplots(figsize=(7.2, 4.0))
data = [df.loc[df.urban == 1, "sv_time"].values, df.loc[df.urban == 2, "sv_time"].values]
bp = ax.boxplot(data, patch_artist=True, widths=0.5, showfliers=True,
                flierprops=dict(marker="o", markersize=3, alpha=0.35,
                                markerfacecolor=RED, markeredgecolor="none"),
                medianprops=dict(color=GOLD, lw=2.5))
for patch, c in zip(bp["boxes"], [BLUE, "#7FA9D8"]):
    patch.set_facecolor(c); patch.set_alpha(0.75); patch.set_edgecolor("white")
ax.set_xticklabels(["城市（n=1129）", "农村（n=871）"], fontsize=12)
ax.set_ylabel("短视频日均时长（分钟）", fontsize=12)
ax.set_title("城乡短视频时长：右偏 + 大量离群点 → 该用 Mann-Whitney", fontsize=13,
             color=NAVY, pad=12, fontweight="bold")
ax.text(0.5, -0.17, "Mann-Whitney U = 441167,  p < 0.001",
        transform=ax.transAxes, ha="center", fontsize=11, color=RED)
style(ax); save(fig, "box_sv.png")

# 3 交互作用
fig, ax = plt.subplots(figsize=(7.2, 4.0))
cell = df.groupby(["sex", "urban"]).gpa.mean()
xs = [0, 1]
male = [cell[(1, 1)], cell[(1, 2)]]
female = [cell[(2, 1)], cell[(2, 2)]]
ax.plot(xs, male, "o-", color=BLUE, lw=2.8, ms=11, label="男")
ax.plot(xs, female, "s-", color=GOLD, lw=2.8, ms=10, label="女")
for xv, ys, c in [(0, male, BLUE), (1, male, BLUE), (0, female, GOLD), (1, female, GOLD)]:
    pass
for xi, yv in zip(xs, male):
    ax.annotate(f"{yv:.3f}", (xi, yv), textcoords="offset points", xytext=(0, 13),
                ha="center", fontsize=10, color=BLUE)
for xi, yv in zip(xs, female):
    ax.annotate(f"{yv:.3f}", (xi, yv), textcoords="offset points", xytext=(0, -20),
                ha="center", fontsize=10, color="#9A7B12")
ax.set_xticks(xs); ax.set_xticklabels(["城市", "农村"], fontsize=12)
ax.set_ylim(3.12, 3.36)
ax.set_ylabel("GPA 均值", fontsize=12)
ax.set_title("性别 × 生源地：四条线几乎平行 → 无交互", fontsize=13, color=NAVY,
             pad=12, fontweight="bold")
ax.legend(frameon=False, fontsize=11, loc="lower right")
ax.text(0.5, 0.05, "交互项 F = 0.016,  p = 0.899", transform=ax.transAxes,
        ha="center", fontsize=11, color=GRAY)
style(ax); save(fig, "interaction.png")

# 4 相关热力图
cols = ["sleep_hour", "sv_time", "gpa", "psqi", "anxiety"]
labels = ["睡眠时长", "短视频", "GPA", "PSQI", "焦虑"]
C = df[cols].corr().values
fig, ax = plt.subplots(figsize=(6.4, 5.2))
im = ax.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(5)); ax.set_yticks(range(5))
ax.set_xticklabels(labels, fontsize=11); ax.set_yticklabels(labels, fontsize=11)
for i in range(5):
    for j in range(5):
        v = C[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=12,
                color="white" if abs(v) > 0.55 else NAVY,
                fontweight="bold" if i != j else "normal")
ax.set_title("相关系数矩阵（Pearson）", fontsize=14, color=NAVY, pad=12, fontweight="bold")
cb = fig.colorbar(im, ax=ax, shrink=0.82)
cb.ax.tick_params(labelsize=10, colors=GRAY)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks(np.arange(-.5, 5, 1), minor=True)
ax.set_yticks(np.arange(-.5, 5, 1), minor=True)
ax.grid(which="minor", color="white", lw=3)
ax.tick_params(which="minor", length=0)
save(fig, "corr.png")

# 5 Beta 图
fig, ax = plt.subplots(figsize=(7.0, 3.6))
names = ["短视频时长", "睡眠时长", "焦虑"]
vals = [-0.262, 0.173, -0.067]
colors = [RED if v < 0 else GREEN for v in vals]
bars = ax.barh(names, vals, color=colors, alpha=0.85, height=0.55)
ax.axvline(0, color=NAVY, lw=1.2)
for b_, v in zip(bars, vals):
    ax.text(v + (0.012 if v > 0 else -0.012), b_.get_y() + b_.get_height() / 2,
            f"{v:+.3f}", va="center", ha="left" if v > 0 else "right",
            fontsize=12, color=NAVY, fontweight="bold")
ax.set_xlim(-0.35, 0.25)
ax.invert_yaxis()
ax.set_xlabel("标准化系数 Beta", fontsize=12)
ax.set_title("谁的影响更大？看 Beta，不看 p", fontsize=13, color=NAVY, pad=12,
             fontweight="bold")
style(ax); ax.grid(axis="x", color=LGRAY, lw=0.8); ax.grid(axis="y", visible=False)
save(fig, "beta.png")

# 6 OR 森林图
fig, ax = plt.subplots(figsize=(7.2, 3.4))
names = ["焦虑", "短视频(每10分钟)", "睡眠时长(每1小时)"]
est = [1.013, 1.0545, 0.599]
lo = [0.991, 1.0025 * 1, 0.507]
hi = [1.035, 1.0545 * 1.0545, 0.706]
lo[1] = 1.0025 * 1.0
hi[1] = 1.0025 * 1.0545
ys = np.arange(3)
ax.errorbar(est, ys, xerr=[np.array(est) - np.array(lo), np.array(hi) - np.array(est)],
            fmt="o", color=NAVY, ecolor=BLUE, elinewidth=2.4, capsize=6, ms=9)
ax.axvline(1, color=RED, ls="--", lw=1.5)
ax.set_yticks(ys); ax.set_yticklabels(names, fontsize=11)
ax.set_xscale("log")
ax.set_xlabel("优势比 OR（对数刻度）", fontsize=12)
ax.set_title("挂科的预测因素（Logistic 回归）", fontsize=13, color=NAVY, pad=12,
             fontweight="bold")
ax.text(0.02, 0.95, "OR 95% CI", transform=ax.transAxes, fontsize=10, color=GRAY)
for y, e in zip(ys, est):
    ax.annotate(f"{e:.3f}", (e, y), textcoords="offset points", xytext=(0, 14),
                ha="center", fontsize=10, color=NAVY)
style(ax); ax.grid(axis="x", color=LGRAY, lw=0.8); ax.grid(axis="y", visible=False)
save(fig, "or.png")

# 7 年级趋势
fig, ax = plt.subplots(figsize=(7.2, 3.8))
g = df.groupby("grade").psqi.agg(["mean", "std", "count"])
se = g["std"] / np.sqrt(g["count"])
xs = [1, 2, 3, 4]
ax.errorbar(xs, g["mean"], yerr=1.96 * se, fmt="o-", color=BLUE, lw=2.6, ms=10,
            capsize=5, ecolor=GRAY, elinewidth=1.6)
for xv, yv in zip(xs, g["mean"]):
    ax.annotate(f"{yv:.2f}", (xv, yv), textcoords="offset points", xytext=(0, 14),
                ha="center", fontsize=11, color=NAVY)
ax.set_xticks(xs); ax.set_xticklabels(["大一", "大二", "大三", "大四"], fontsize=12)
ax.set_ylabel("PSQI 均值（越高越差）", fontsize=12)
ax.set_title("年级越高，睡眠越差：F(3,1996)=48.67, η²=0.068", fontsize=12.5,
             color=NAVY, pad=12, fontweight="bold")
style(ax); save(fig, "grade_trend.png")

print("figs:", sorted(os.listdir(OUT)))
