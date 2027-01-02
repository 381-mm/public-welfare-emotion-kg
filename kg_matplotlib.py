# -*- coding: utf-8 -*-
"""
PPT 中「分层知识图谱」的独立 Python 源码（matplotlib 版）
===========================================================
对应成片：output/charts/c02_graph.png（16 页 PPT 中的知识图谱页）
数据来源：output/annotations_merged.csv、freq_visual.csv、freq_emotion.csv、
          cooccurrence_visual_emotion.csv（均由 scripts/04_analyze.py 生成）

运行：python kg_matplotlib.py
依赖：matplotlib、numpy、pandas（非必需）
所有可调参数集中在下方「参数区」，改完直接重跑即可。
"""
import csv
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ========================== 参数区（改这里） ==========================
BASE = r"C:/Users/Lenovo1/WorkBuddy/2026-12-25-11-01-39"
OUT_DIR = os.path.join(BASE, "output", "charts")
OUT_NAME = "c02_graph.png"          # 输出文件名；改成 .svg 可导出矢量图
DPI = 190                            # 输出分辨率
FIG_SIZE = (13.2, 7.2)               # 画布尺寸（英寸）

TOP_VIS = 14                         # 中间列显示的高频画面元素数量
TOP_EMO = 12                         # 右侧列显示的细分情绪数量
LIFT_MIN = 2.0                       # 画面×情绪连线的最低 lift 阈值
MIN_CAT_VIS = 4                      # 项目→画面连线的最低篇数

# 节点大小映射：size = 基础值 + 篇数 × 系数
VIS_SIZE_BASE, VIS_SIZE_K = 90, 6.5
EMO_SIZE_BASE, EMO_SIZE_K = 90, 4.2

# 配色：三类项目语义色与 PPT 全篇保持一致
CATS = ["乡村助学", "荒漠生态修复", "野生动物救助"]
C_CAT = {"乡村助学": "#E59A3C", "荒漠生态修复": "#2E9E8F", "野生动物救助": "#3B7BC7"}
C_VIS = "#4C6EF5"                    # 画面元素节点
C_EMO = "#E07A5F"                    # 情绪标签节点
C_LINK_LIFT = "#C2255C"              # 强搭配连线（红色）
INK, MUTED = "#1F2A37", "#637381"

FONT_PATH = "C:/Windows/Fonts/msyh.ttc"   # 中文字体
# ====================================================================

font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["savefig.facecolor"] = "white"
os.makedirs(OUT_DIR, exist_ok=True)


def read_csv(name, folder=None):
    path = os.path.join(folder or os.path.join(BASE, "output"), name)
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


# ---------- 1. 读入标注与统计表 ----------
ann = read_csv("annotations_merged.csv")
for r in ann:
    r["vis"] = [x.strip() for x in r["visual_elements_canon"].split("|") if x.strip()]
    r["emo"] = [x.strip() for x in r["emotions"].split("|") if x.strip()]

fvis = read_csv("freq_visual.csv")
femo = read_csv("freq_emotion.csv")
pairs = read_csv("cooccurrence_visual_emotion.csv")

top_vis = [r["视觉元素"] for r in fvis[:TOP_VIS]]
top_emo = [r["情绪标签"] for r in femo[:TOP_EMO]]
vis_cnt = {r["视觉元素"]: int(r["总篇数"]) for r in fvis}
emo_cnt = {r["情绪标签"]: int(r["总篇数"]) for r in femo}
pair_map = {(p["画面元素"], p["情绪标签"]): float(p["提升度lift"]) for p in pairs}

# 按项目统计「项目→画面」篇数
cat_vis = Counter()
for r in ann:
    for v in r["vis"]:
        cat_vis[(r["category"], v)] += 1

# ---------- 2. 绘制三列分层图谱 ----------
# 布局：第 1 列项目类型（3 节点）→ 第 2 列画面元素（Top 14）→ 第 3 列情绪标签（Top 12）
# 左侧连线粗细 = 项目→画面出现篇数；右侧连线粗细/透明度 = 画面×情绪的 lift 提升度
fig, ax = plt.subplots(figsize=FIG_SIZE)
ax.set_xlim(-0.5, 10.5)
ax.set_ylim(-0.5, 10.5)
ax.axis("off")

ycat = [8.3, 5.0, 1.7]              # 三个项目节点的纵坐标（可调整）
for c, y in zip(CATS, ycat):
    ax.scatter([1.05], [y], s=4900, color=C_CAT[c], edgecolor="white", linewidth=2.2, zorder=5)
    ax.text(1.05, y, c, ha="center", va="center", fontsize=9.5, color="white", fontweight="bold", zorder=6)
    for v in top_vis:
        n = cat_vis[(c, v)]
        if n < MIN_CAT_VIS:
            continue
        yi = 9.8 - top_vis.index(v) * (9.4 / (len(top_vis) - 1))
        ax.plot([1.85, 4.3], [y, yi], color=C_CAT[c],
                alpha=min(0.55, 0.08 + n / 55), lw=0.5 + n / 22, zorder=1)

for i, v in enumerate(top_vis):
    yi = 9.8 - i * (9.4 / (len(top_vis) - 1))
    sz = VIS_SIZE_BASE + vis_cnt[v] * VIS_SIZE_K
    ax.scatter([4.8], [yi], s=sz, color=C_VIS, edgecolor="white", linewidth=1.4, alpha=0.88, zorder=4)
    ax.text(5.25, yi, v, ha="left", va="center", fontsize=9.2, color=INK, zorder=5)
    for e in top_emo:
        lift = pair_map.get((v, e), 0)
        if lift < LIFT_MIN:
            continue
        ye = 9.6 - top_emo.index(e) * (9.1 / (len(top_emo) - 1))
        ax.plot([5.05, 8.15], [yi, ye], color=C_LINK_LIFT,
                alpha=min(0.75, 0.15 + (lift - 2) / 8), lw=0.6 + (lift - 2) / 3, zorder=2)

for i, e in enumerate(top_emo):
    ye = 9.6 - i * (9.1 / (len(top_emo) - 1))
    sz = EMO_SIZE_BASE + emo_cnt[e] * EMO_SIZE_K
    ax.scatter([8.55], [ye], s=sz, color=C_EMO, edgecolor="white", linewidth=1.4, alpha=0.9, zorder=4)
    ax.text(8.95, ye, e, ha="left", va="center", fontsize=9.2, color=INK, zorder=5)

# 列标题与读图说明
ax.text(1.05, 10.15, "项目类型", ha="center", fontsize=10, color=MUTED, fontweight="bold")
ax.text(4.8, 10.15, "画面元素", ha="center", fontsize=10, color=MUTED, fontweight="bold")
ax.text(8.55, 10.15, "情绪标签", ha="center", fontsize=10, color=MUTED, fontweight="bold")
ax.text(5.0, -0.25,
        "连线：左=项目→画面频次（越粗越高频）  右=画面→情绪强搭配（lift ≥ %.1f，红色越粗提升度越高）" % LIFT_MIN,
        ha="center", fontsize=9, color=MUTED)

path = os.path.join(OUT_DIR, OUT_NAME)
fig.savefig(path, dpi=DPI, bbox_inches="tight", pad_inches=0.18)
plt.close(fig)
print("已生成:", path)


# ---------- 3. 附：从逐图标注重建实体与三元组（可选执行） ----------
def build_triples(save=True):
    """按六类实体、五类关系规范生成 nodes.csv / triples.csv。"""
    with open(os.path.join(BASE, "data", "raw", "manifest.csv"), encoding="utf-8-sig") as fh:
        manifest = list(csv.DictReader(fh))
    usable = [r for r in manifest if r["download_status"] == "ok"]
    ann_map = {r["doc_id"]: r for r in ann}
    triples = []
    # 类别先验层：原清单中的叙事关键词与情绪（注意其为类别常量，非逐图频次）
    for cat in CATS:
        row = next(r for r in manifest if r["category"] == cat)
        for kw in row["keywords_csv"].split("、"):
            triples.append((cat, "关联先验叙事关键词", kw.strip(), "类别先验层"))
        for em in row["emotions_csv"].split("、"):
            triples.append((cat, "关联先验情绪", em.strip(), "类别先验层"))
    # 实例层：单张图文 → 项目 / 来源 / 画面元素 / 情绪 / 极性
    for r in usable:
        a = ann_map[r["doc_id"]]
        did = r["doc_id"]
        triples.append((did, "属于项目", r["category"], "实例层"))
        triples.append((did, "取自来源", r["source_title"], "实例层"))
        for v in a["vis"]:
            triples.append((did, "呈现画面元素", v, "实例层"))
        for e in a["emo"]:
            triples.append((did, "触发情绪", e, "实例层"))
        triples.append((did, "画面极性", a["polarity"], "实例层"))
    if save:
        with open(os.path.join(BASE, "output", "triples.csv"), "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh); w.writerow(["head", "relation", "tail", "layer"]); w.writerows(triples)
    return triples


if __name__ == "__main__":
    # 如需重建三元组，取消下一行注释：
    # print("三元组数:", len(build_triples()))
    pass
