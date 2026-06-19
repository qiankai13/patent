#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
中国发明专利附图绘制工具库（黑白线条图）。

设计目标：产出符合 CNIPA 要求的附图——纯黑白线条、白底无填充色、无灰度/阴影、
线条均匀清晰，附图标记用阿拉伯数字并与说明书一致。

提供三类常用附图：
  1. schematic  结构示意图（SchematicCanvas：矩形/圆/线/折线 + 引线标记）
  2. flowchart  流程图（竖向方框 + 箭头，支持判断菱形）
  3. block_diagram  方框图（任意位置方框 + 带箭头连线）
  4. curve_plot 曲线坐标图（黑白线型区分多条曲线）

每个函数都把图导出为 同名 .svg 和 .png（300dpi），矢量优先。

依赖：matplotlib（CJK 字体自动探测 Noto Sans CJK / 思源黑体等）。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, Polygon
from matplotlib import font_manager
import os

# ---- 全局黑白线条样式 ----
LW = 1.4          # 统一线宽（线条均匀）
FONT_SIZE = 11
plt.rcParams.update({
    "svg.fonttype": "none",   # SVG 中文字保留为文本，便于编辑
    "axes.linewidth": LW,
    "lines.linewidth": LW,
    "font.size": FONT_SIZE,
})

def _setup_cjk_font():
    """探测并设置中文字体，找不到则回退默认（仅影响中文显示）。"""
    candidates = [
        "Noto Sans CJK SC", "Noto Sans CJK JP", "Source Han Sans SC",
        "Noto Serif CJK SC", "WenQuanYi Zen Hei", "SimHei", "Microsoft YaHei",
    ]
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name]
            plt.rcParams["font.family"] = "sans-serif"
            plt.rcParams["axes.unicode_minus"] = False
            return name
    # 兜底：直接按文件路径注册
    for path in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
        if os.path.exists(path):
            font_manager.fontManager.addfont(path)
            nm = font_manager.FontProperties(fname=path).get_name()
            plt.rcParams["font.sans-serif"] = [nm]
            plt.rcParams["axes.unicode_minus"] = False
            return nm
    return None

_setup_cjk_font()


def _save(fig, filename):
    base, _ = os.path.splitext(filename)
    fig.savefig(base + ".svg", bbox_inches="tight", facecolor="white")
    fig.savefig(base + ".png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return base + ".svg", base + ".png"


# ============================================================
# 1. 结构示意图
# ============================================================
class SchematicCanvas:
    """
    结构示意图画布。用基本图元拼装机械/电气结构示意图，并用引线标注附图标记。
    坐标系自定义（默认 0..100 见方），左下为原点。

    用法见文件末 __main__ 的示例（充电枪散热系统 图1）。
    """
    def __init__(self, width=100, height=100, figsize=(7, 7)):
        self.fig, self.ax = plt.subplots(figsize=figsize)
        self.ax.set_xlim(0, width)
        self.ax.set_ylim(0, height)
        self.ax.set_aspect("equal")
        self.ax.axis("off")

    def rect(self, x, y, w, h, label=None, fontsize=10):
        self.ax.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor="black", linewidth=LW))
        if label:
            self.ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fontsize)
        return (x + w / 2, y + h / 2)

    def circle(self, cx, cy, r, label=None):
        self.ax.add_patch(Circle((cx, cy), r, fill=False, edgecolor="black", linewidth=LW))
        if label:
            self.ax.text(cx, cy, label, ha="center", va="center")
        return (cx, cy)

    def line(self, x1, y1, x2, y2, arrow=False):
        if arrow:
            self.ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                              mutation_scale=14, color="black", linewidth=LW))
        else:
            self.ax.plot([x1, x2], [y1, y2], color="black", linewidth=LW)

    def polyline(self, points, arrow=False):
        xs = [p[0] for p in points]; ys = [p[1] for p in points]
        self.ax.plot(xs, ys, color="black", linewidth=LW)
        if arrow:
            self.ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>",
                              mutation_scale=14, color="black", linewidth=LW))

    def ref(self, number, x, y, lead_to=None, dx=0, dy=3):
        """标注附图标记 number（数字）。lead_to=(x,y) 时画引线指向部件。"""
        tx, ty = x + dx, y + dy
        self.ax.text(tx, ty, str(number), ha="center", va="center", fontsize=11)
        if lead_to is not None:
            self.ax.plot([tx, lead_to[0]], [ty, lead_to[1]], color="black", linewidth=0.8)

    def title(self, text):
        self.ax.set_title(text, fontsize=12)

    def save(self, filename):
        return _save(self.fig, filename)


# ============================================================
# 2. 流程图
# ============================================================
def flowchart(steps, filename, title=None, box_w=58, box_h=9, vgap=7, decision_idx=None):
    """
    竖向流程图。
      steps: list[str]，每步文字（可含步骤号如 'S1：采集端子温度T'）
      decision_idx: set[int] 指定哪些步骤画成判断菱形
    """
    decision_idx = decision_idx or set()
    n = len(steps)
    fig_h = max(4, n * (box_h + vgap) / 11)
    fig, ax = plt.subplots(figsize=(7, fig_h))
    total_h = n * box_h + (n - 1) * vgap
    ax.set_xlim(0, 80); ax.set_ylim(0, total_h + 4)
    ax.set_aspect("equal"); ax.axis("off")
    cx = 40
    y = total_h
    centers = []
    for i, text in enumerate(steps):
        top = y; bottom = y - box_h; cy = (top + bottom) / 2
        if i in decision_idx:
            pts = [(cx, top), (cx + box_w / 2, cy), (cx, bottom), (cx - box_w / 2, cy)]
            ax.add_patch(Polygon(pts, closed=True, fill=False, edgecolor="black", linewidth=LW))
        else:
            ax.add_patch(Rectangle((cx - box_w / 2, bottom), box_w, box_h,
                         fill=False, edgecolor="black", linewidth=LW))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=10, wrap=True)
        centers.append((cx, top, bottom))
        y = bottom - vgap
    for i in range(n - 1):
        _, _, b = centers[i]; _, t2, _ = centers[i + 1]
        ax.add_patch(FancyArrowPatch((cx, b), (cx, t2), arrowstyle="-|>",
                     mutation_scale=14, color="black", linewidth=LW))
    if title:
        ax.set_title(title, fontsize=12)
    return _save(fig, filename)


# ============================================================
# 3. 方框图（任意布局）
# ============================================================
def block_diagram(nodes, edges, filename, title=None, figsize=(8, 5)):
    """
    nodes: dict name -> (x, y, w, h, label)
    edges: list of (from_name, to_name) 或 (from, to, 'label')
    坐标自定（0..100）。
    """
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_aspect("equal"); ax.axis("off")
    centers = {}
    for name, spec in nodes.items():
        x, y, w, h, label = spec
        ax.add_patch(Rectangle((x, y), w, h, fill=False, edgecolor="black", linewidth=LW))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=10)
        centers[name] = (x + w / 2, y + h / 2, w, h)
    for e in edges:
        a, b = e[0], e[1]
        ax1, ay1, _, _ = centers[a]; ax2, ay2, _, _ = centers[b]
        ax.add_patch(FancyArrowPatch((ax1, ay1), (ax2, ay2), arrowstyle="-|>",
                     mutation_scale=14, color="black", linewidth=LW,
                     shrinkA=18, shrinkB=18))
        if len(e) > 2:
            ax.text((ax1 + ax2) / 2, (ay1 + ay2) / 2 + 2, e[2], ha="center", fontsize=9)
    if title:
        ax.set_title(title, fontsize=12)
    return _save(fig, filename)


# ============================================================
# 4. 曲线坐标图
# ============================================================
def curve_plot(series, filename, xlabel="", ylabel="", title=None, figsize=(7, 5)):
    """
    series: list of dict{'x':[...], 'y':[...], 'label':str, 'style':'-'/'--'/'-.'/':' }
    黑白线型区分曲线（不用颜色）。
    """
    fig, ax = plt.subplots(figsize=figsize)
    styles = ["-", "--", "-.", ":"]
    for i, s in enumerate(series):
        ax.plot(s["x"], s["y"], s.get("style", styles[i % len(styles)]),
                color="black", linewidth=LW, label=s.get("label"))
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    if any(s.get("label") for s in series):
        ax.legend(frameon=False)
    if title:
        ax.set_title(title, fontsize=12)
    return _save(fig, filename)


# ============================================================
# 示例：充电枪温度自适应散热（图1/图2/图3）
# ============================================================
if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    j = lambda f: os.path.join(out, f)

    # 图1 结构示意图
    c = SchematicCanvas(width=100, height=70, figsize=(8, 5.6))
    端子 = c.rect(8, 30, 16, 14, "端子")
    散热块 = c.rect(8, 14, 16, 10, "散热块")
    传感器 = c.circle(16, 50, 3.5)
    控制器 = c.rect(40, 44, 18, 12, "控制器")
    泵 = c.rect(70, 30, 16, 12, "变频\n液冷泵")
    散热器 = c.rect(70, 8, 16, 12, "散热器")
    # 冷却液回路
    c.polyline([(78, 30), (78, 24), (24, 24), (24, 19)], arrow=True)   # 泵->散热块(进液)
    c.polyline([(16, 14), (16, 6), (70, 6), (78, 8)], arrow=False)     # 散热块->散热器(回液)
    c.polyline([(86, 14), (92, 14), (92, 36), (86, 36)], arrow=True)   # 散热器->泵
    # 信号线
    c.line(16, 47, 16, 37, arrow=True)            # 传感器->端子(检测)
    c.line(19, 50, 40, 50, arrow=True)            # 传感器->控制器
    c.line(58, 48, 70, 40, arrow=True)            # 控制器->泵
    # 标记（数字置于部件外，引线只指到部件边缘，不穿过文字）
    c.ref(1, 30, 33, dy=0, lead_to=(24, 35))     # 端子，右侧外
    c.ref(2, 16, 56, dy=0, lead_to=(16, 53.5))   # 传感器，上方外
    c.ref(3, 49, 60, dy=0, lead_to=(49, 56))     # 控制器，上方外
    c.ref(4, 78, 47, dy=0, lead_to=(78, 42))     # 变频液冷泵，上方外
    c.ref(5, 50, 27, dy=0)                       # 进液管，管线旁
    c.ref(6, 30, 17, dy=0, lead_to=(24, 18))     # 散热块，右侧外
    c.ref(7, 45, 3, dy=0)                        # 回液管，管线旁
    c.ref(8, 64, 14, dy=0, lead_to=(70, 14))     # 散热器，左侧外
    c.title("图1")
    print("图1:", c.save(j("fig1_structure")))

    # 图2 控制曲线（温度-占空比）
    xs = list(range(20, 91))
    def duty(T):
        if T < 45: return 10
        if T <= 70: return 30 + (T - 45) / 25 * 60
        return 100
    curve_plot(
        [{"x": xs, "y": [duty(t) for t in xs], "label": "占空比", "style": "-"}],
        j("fig2_curve"), xlabel="端子温度 T (℃)", ylabel="液冷泵占空比 D (%)", title="图2")
    print("图2 done")

    # 图3 流程图
    steps = [
        "S1：采集端子温度T，计算温升速率dT/dt",
        "S2：与阈值T1、T2比较",
        "T<T1？",
        "S3：泵10%待机（dT/dt过大则提至30%）",
        "T1≤T≤T2？",
        "S4：占空比随T由30%线性增至90%",
        "S5：泵100%满速，充电电流降至额定70%",
    ]
    flowchart(steps, j("fig3_flow"), title="图3", decision_idx={2, 4})
    print("图3 done")
