# -*- coding: utf-8 -*-
"""生成演示模板：真实 .pptx + 幻灯片预览图(SVG) + meta.json"""
import os, json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL_ROOT = os.path.join(ROOT, "templates")
W, H = 1280, 720
FONT = "Microsoft YaHei, PingFang SC, Noto Sans SC, sans-serif"

TEMPLATES = [
    dict(slug="business-blue", title="商务蓝简约年终总结", category="年终总结",
         tags=["商务", "蓝色", "简约"], color="#1e40af", downloads=1284, date="2026-11-18",
         desc="留白充足的商务汇报模板，适合年度总结、部门述职与季度复盘。",
         kicker="2026 年度总结", sub="市场部 · 全年复盘与明年规划",
         sections=["年度目标回顾", "关键数据表现", "问题与反思"],
         stats=[("128", "项目交付"), ("98%", "客户满意度"), ("12", "团队成员")],
         quote="把复杂的事情讲简单，是汇报最重要的能力。",
         p=dict(bg="#ffffff", ink="#0f172a", accent="#1e40af", soft="#e8eefc", accent2="#3b82f6")),
    dict(slug="academic-white", title="学术答辩极简白", category="学术答辩",
         tags=["学术", "白色", "极简"], color="#111827", downloads=962, date="2026-11-06",
         desc="黑白灰极简排版，结构清晰，适合论文答辩、开题报告与学术汇报。",
         kicker="硕士学位论文答辩", sub="基于深度学习的图像分割方法研究",
         sections=["研究背景与意义", "方法与实验设计", "结论与展望"],
         stats=[("3", "创新点"), ("92.4%", "准确率"), ("21", "参考文献")],
         quote="结论要能被一句话复述，否则说明还没想清楚。",
         p=dict(bg="#ffffff", ink="#111827", accent="#111827", soft="#f1f5f9", accent2="#6b7280")),
    dict(slug="tech-gradient", title="科技感渐变产品发布", category="产品发布",
         tags=["科技", "深色", "渐变"], color="#7c3aed", downloads=1573, date="2026-10-29",
         desc="深色底 + 霓虹渐变，适合产品发布、融资路演与科技主题分享。",
         kicker="PRODUCT LAUNCH 2026", sub="让协作快到没有存在感",
         sections=["市场机会", "产品能力", "商业化路径"],
         stats=[("3.2x", "效率提升"), ("99.99%", "可用性"), ("48ms", "平均响应")],
         quote="好的产品，用户感觉不到它的存在。",
         p=dict(bg="#0b1026", ink="#f8fafc", accent="#7c3aed", soft="#1e1b4b", accent2="#22d3ee")),
    dict(slug="warm-orange", title="暖橙插画风团队介绍", category="团队介绍",
         tags=["插画", "橙色", "活泼"], color="#ea580c", downloads=731, date="2026-10-12",
         desc="暖色系手绘风，适合团队介绍、招聘宣讲与内部分享。",
         kicker="MEET THE TEAM", sub="八个人，一个目标",
         sections=["我们是谁", "我们怎么工作", "我们在找谁"],
         stats=[("8", "团队成员"), ("4", "城市分布"), ("36", "协作项目")],
         quote="一个人走得快，一群人走得远。",
         p=dict(bg="#fff7ed", ink="#431407", accent="#ea580c", soft="#ffedd5", accent2="#fb923c")),
    dict(slug="forest-green", title="墨绿沉稳学术报告", category="学术答辩",
         tags=["学术", "绿色", "沉稳"], color="#34d399", downloads=604, date="2026-09-25",
         desc="深墨绿配色，克制的图文比例，适合研究报告与数据发布。",
         kicker="RESEARCH REPORT", sub="城市绿地与居民心理健康的相关性研究",
         sections=["研究问题", "数据与方法", "发现与启示"],
         stats=[("12,480", "样本量"), ("0.42", "相关系数"), ("5", "研究城市")],
         quote="数据不会说话，解读才会。",
         p=dict(bg="#052e2b", ink="#ecfdf5", accent="#34d399", soft="#064e3b", accent2="#6ee7b7")),
    dict(slug="china-red", title="红金中国风节日汇报", category="节日活动",
         tags=["中国风", "红色", "节日"], color="#f59e0b", downloads=1189, date="2026-09-08",
         desc="红金配色与传统纹样，适合春节活动、年会与节庆主题汇报。",
         kicker="2027 新春活动方案", sub="传统年味 × 年轻表达",
         sections=["活动主题", "内容规划", "传播节奏"],
         stats=[("15", "天活动期"), ("6", "传播渠道"), ("200万", "目标曝光")],
         quote="把传统讲给年轻人听，要换个说法。",
         p=dict(bg="#7f1d1d", ink="#fff7ed", accent="#f59e0b", soft="#7c2d12", accent2="#fbbf24")),
]


POINTS = {
    "business-blue": [("年度目标回顾", "全年 128 个项目按期交付，超额完成 12%"),
                      ("关键数据表现", "客户满意度 98%，复购率同比提升 9 个点"),
                      ("问题与反思", "把复盘沉淀成方法，而不是一次汇报")],
    "academic-white": [("研究背景", "现有方法在弱边界区域的分割精度明显不足"),
                       ("实验设计", "在三个公开数据集上做消融实验与对比"),
                       ("结论", "所提模块参数量不变，精度提升 3.1%")],
    "tech-gradient": [("市场机会", "协作工具市场年复合增长率 24%"),
                      ("产品能力", "端到端延迟 48ms，支持 500 人同时在线"),
                      ("商业化路径", "先免费获客，再按席位订阅")],
    "warm-orange": [("我们是谁", "8 人小团队，分布在 4 个城市"),
                    ("我们怎么工作", "两周一个迭代，文档先行、代码随后"),
                    ("我们在找谁", "既懂业务又能写代码的人")],
    "forest-green": [("研究问题", "城市绿地面积与居民心理健康是否相关"),
                     ("数据与方法", "12,480 份问卷结合遥感绿地数据"),
                     ("发现与启示", "相关系数 0.42，步行可达性是关键变量")],
    "china-red": [("活动主题", "传统年味 × 年轻表达，覆盖全年龄段"),
                  ("内容规划", "线上互动 + 线下市集 + 短视频三线并行"),
                  ("传播节奏", "节前预热、节中爆发、节后沉淀")],
}
for _t in TEMPLATES:
    _t["points"] = POINTS[_t["slug"]]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rect(x, y, w, h, fill, opacity=1, rx=0):
    return ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" opacity="%s"/>'
            % (x, y, w, h, rx, fill, opacity))


def circle(cx, cy, r, fill, opacity=1):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" opacity="%s"/>' % (cx, cy, r, fill, opacity)


def text(x, y, s, size, fill, weight="400", anchor="start", opacity=1, ls=0):
    return ('<text x="%s" y="%s" font-family="%s" font-size="%s" font-weight="%s" fill="%s" '
            'opacity="%s" text-anchor="%s" letter-spacing="%s">%s</text>'
            % (x, y, FONT, size, weight, fill, opacity, anchor, ls, esc(s)))


def wrap_cn(s, n):
    return [s[i:i + n] for i in range(0, len(s), n)]


def footer(p, idx):
    return (rect(96, 612, 1088, 1, p["ink"], opacity=0.14)
            + text(96, 668, "模板库 · 演示数据", 16, p["ink"], opacity=0.45)
            + text(1184, 668, "%02d" % idx, 16, p["ink"], anchor="end", opacity=0.45))


def s_cover(p, t, idx):
    o = [rect(0, 0, W, H, p["bg"]),
         circle(1120, 110, 240, p["accent"], 0.08),
         rect(96, 168, 56, 6, p["accent"]),
         text(96, 248, t["kicker"], 20, p["ink"], "600", opacity=0.6, ls=2),
         text(96, 382, t["title"], 62, p["ink"], "700"),
         text(96, 452, t["sub"], 24, p["ink"], opacity=0.62),
         footer(p, idx)]
    return "".join(o)


def s_toc(p, t, idx):
    o = [rect(0, 0, W, H, p["bg"]),
         text(96, 140, "目录", 18, p["accent"], "600", ls=4),
         text(96, 214, "今天讲三件事", 44, p["ink"], "700")]
    for i, s in enumerate(t["sections"]):
        y = 330 + i * 96
        o.append(text(96, y, "%02d" % (i + 1), 22, p["accent"], "700"))
        o.append(text(168, y, s, 32, p["ink"], "500"))
        o.append(rect(96, y + 34, 1088, 1, p["ink"], opacity=0.12))
    o.append(footer(p, idx))
    return "".join(o)


def s_bullets(p, t, idx):
    o = [rect(0, 0, W, H, p["bg"]),
         text(96, 140, t["sections"][0], 18, p["accent"], "600", ls=4),
         text(96, 214, "核心要点", 44, p["ink"], "700")]
    for i, (a, b) in enumerate(t["points"]):
        y = 330 + i * 92
        o.append(rect(96, y - 22, 14, 14, p["accent"], rx=3))
        o.append(text(140, y, a, 28, p["ink"], "600"))
        o.append(text(140, y + 38, b, 20, p["ink"], opacity=0.55))
    o.append(footer(p, idx))
    return "".join(o)


def s_stats(p, t, idx):
    o = [rect(0, 0, W, H, p["bg"]),
         text(96, 140, "关键数据", 18, p["accent"], "600", ls=4),
         text(96, 214, t["sections"][1], 44, p["ink"], "700")]
    for i, (num, label) in enumerate(t["stats"]):
        x = 96 + i * 380
        o.append(rect(x, 330, 300, 200, p["soft"], rx=16))
        o.append(text(x + 32, 430, num, 64, p["accent"], "700"))
        o.append(text(x + 32, 480, label, 20, p["ink"], opacity=0.6))
    o.append(footer(p, idx))
    return "".join(o)


def s_quote(p, t, idx):
    o = [rect(0, 0, W, H, p["bg"]),
         rect(760, 150, 424, 380, p["accent"], rx=24),
         text(792, 300, "“", 140, p["bg"], "700", opacity=0.9),
         rect(96, 168, 56, 6, p["accent"])]
    lines = wrap_cn(t["quote"], 12)
    for i, ln in enumerate(lines):
        o.append(text(96, 300 + i * 62, ln, 40, p["ink"], "600"))
    o.append(text(96, 520, "—— " + t["sub"], 22, p["ink"], opacity=0.55))
    o.append(footer(p, idx))
    return "".join(o)


def s_end(p, t, idx):
    o = [rect(0, 0, W, H, p["bg"]),
         rect(96, 168, 56, 6, p["accent"]),
         text(640, 386, "谢谢观看", 68, p["ink"], "700", anchor="middle"),
         rect(608, 428, 64, 5, p["accent"]),
         text(640, 492, t["sub"], 22, p["ink"], anchor="middle", opacity=0.55),
         footer(p, idx)]
    return "".join(o)


def build_svg(p, t, idx):
    fn = [s_cover, s_toc, s_bullets, s_stats, s_quote, s_end][idx - 1]
    inner = fn(p, t, idx)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            % (W, H, W, H)) + inner + "</svg>"


# ---------- pptx ----------
def rgb(h):
    return RGBColor.from_string(h.lstrip("#").upper())


def new_deck(p):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_slide(prs, p):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(p["bg"])
    return s


def tb(slide, x, y, w, h, txt, size, color, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p0 = tf.paragraphs[0]
    p0.alignment = align
    run = p0.add_run()
    run.text = txt
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.name = "微软雅黑"
    f.color.rgb = rgb(color)
    return box


def band(slide, x, y, w, h, color):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(color)
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def build_pptx(t, path):
    p = t["p"]
    prs = new_deck(p)

    s = add_slide(prs, p)
    band(s, 1.0, 1.75, 0.58, 0.06, p["accent"])
    tb(s, 1.0, 2.3, 11, 0.4, t["kicker"], 14, p["ink"])
    tb(s, 1.0, 3.6, 11.2, 1.2, t["title"], 40, p["ink"], bold=True)
    tb(s, 1.0, 4.75, 11, 0.6, t["sub"], 18, p["ink"])

    s = add_slide(prs, p)
    tb(s, 1.0, 1.2, 11, 0.4, "目录", 13, p["accent"], bold=True)
    tb(s, 1.0, 1.9, 11, 0.9, "今天讲三件事", 30, p["ink"], bold=True)
    for i, name in enumerate(t["sections"]):
        tb(s, 1.0, 3.4 + i * 0.9, 11, 0.6, "%02d   %s" % (i + 1, name), 20, p["ink"])

    s = add_slide(prs, p)
    tb(s, 1.0, 1.2, 11, 0.4, t["sections"][0], 13, p["accent"], bold=True)
    tb(s, 1.0, 1.9, 11, 0.9, "核心要点", 30, p["ink"], bold=True)
    for i, (a, b) in enumerate(t["points"]):
        tb(s, 1.0, 3.4 + i * 0.95, 11, 0.4, a, 17, p["ink"], bold=True)
        tb(s, 1.15, 3.75 + i * 0.95, 10.8, 0.4, b, 12, p["ink"])

    s = add_slide(prs, p)
    tb(s, 1.0, 1.2, 11, 0.4, "关键数据", 13, p["accent"], bold=True)
    tb(s, 1.0, 1.9, 11, 0.9, t["sections"][1], 30, p["ink"], bold=True)
    for i, (num, label) in enumerate(t["stats"]):
        x = 1.0 + i * 3.9
        band(s, x, 3.4, 3.2, 2.0, p["soft"])
        tb(s, x + 0.35, 3.8, 2.6, 0.9, num, 36, p["accent"], bold=True)
        tb(s, x + 0.35, 4.85, 2.6, 0.4, label, 14, p["ink"])

    s = add_slide(prs, p)
    band(s, 7.6, 1.5, 4.6, 4.0, p["accent"])
    tb(s, 1.0, 3.0, 6.2, 1.4, t["quote"], 26, p["ink"], bold=True)
    tb(s, 1.0, 4.6, 6.2, 0.5, "—— " + t["sub"], 14, p["ink"])

    s = add_slide(prs, p)
    tb(s, 1.0, 3.0, 11.3, 1.0, "谢谢观看", 40, p["ink"], bold=True, align=PP_ALIGN.CENTER)
    band(s, 6.1, 4.0, 1.1, 0.05, p["accent"])

    prs.save(path)


def main():
    os.makedirs(TPL_ROOT, exist_ok=True)
    for t in TEMPLATES:
        d = os.path.join(TPL_ROOT, t["slug"])
        sd = os.path.join(d, "slides")
        os.makedirs(sd, exist_ok=True)
        for f in os.listdir(sd):
            os.remove(os.path.join(sd, f))
        for i in range(1, 7):
            with open(os.path.join(sd, "s%d.svg" % i), "w", encoding="utf-8") as fh:
                fh.write(build_svg(t["p"], t, i))
        build_pptx(t, os.path.join(d, "deck.pptx"))
        meta = {k: t[k] for k in ("title", "category", "tags", "color", "desc", "date", "downloads")}
        meta["themeColor"] = meta.pop("color")
        meta["description"] = meta.pop("desc")
        meta["createdAt"] = meta.pop("date")
        with open(os.path.join(d, "meta.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, indent=2)
        print("ok", t["slug"])
    print("templates:", len(TEMPLATES))


main()
