# 模板库 · 静态版 PPT 模板库

纯静态的个人 PPT 模板库：网格浏览、悬停翻页预览、分类/标签/颜色筛选、详情大图、一键下载。
没有后端、没有数据库、没有构建步骤，**双击 `index.html` 就能看**。

---

## 1. 目录结构

```
ppt-template-library/
├── index.html            # 唯一页面
├── assets/
│   ├── style.css
│   └── app.js            # 全部逻辑（原生 JS，无依赖）
├── templates/            # 模板库本体
│   └── <slug>/           # 一套模板一个文件夹
│       ├── deck.pptx     #   原始文件（下载的就是它）
│       ├── meta.json     #   标题、分类、标签、主色
│       └── slides/       #   预览图，s1.webp / s2.webp ...
├── templates.json        # 自动生成的索引（给以后的 API 用）
├── templates.js          # 自动生成的索引（页面实际读取，file:// 也能用）
├── generate.mjs          # 扫描 + 转图 + 生成索引
└── tools/
    ├── export-slides.ps1 # 用 PowerPoint / WPS 导出逐页 PNG
    ├── shrink.py         # PNG 转 WebP 压缩
    └── make_demo.py      # 生成演示数据，可删
```

## 2. 本地预览

- **直接双击** `index.html` 即可（数据走 `templates.js`，不依赖 fetch，file:// 没问题）。
- 想更接近线上，可起个静态服务：

```bash
python -m http.server 8080
```

## 3. 新增一套模板

**第一步**：导出预览图（见第 4 节），或手动把截图命名成 `s1.png`、`s2.png` 丢进 `slides/`。

**第二步**：在模板文件夹里写 `meta.json`：

```json
{
  "title": "我的新模板",
  "category": "学术答辩",
  "tags": ["商务", "蓝色", "简约"],
  "themeColor": "#2563eb",
  "description": "一句话介绍这套模板适合什么场景。",
  "createdAt": "2026-12-02",
  "downloads": 0,
  "pages": 24
}
```

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` | 是 | 卡片标题 |
| `category` | 是 | 分类，顶部筛选按钮由它自动生成 |
| `tags` | 否 | 标签数组，用于筛选和搜索 |
| `themeColor` | 否 | 主色，右侧色点筛选和卡片配色 |
| `description` | 否 | 详情页简介 |
| `createdAt` | 否 | YYYY-MM-DD，用于「最新添加」排序 |
| `downloads` | 否 | 仅用于「下载最多」排序 |
| `pages` | 否 | 缺省时用预览图数量 |
| `maxSlides` | 否 | 最多生成几张预览图，默认 6 |

**第三步**：重建索引

```bash
node generate.mjs
```

它会：① 找出没有 `slides/` 的模板并自动转图；② 重建 `templates.json` 和 `templates.js`。
已经转过的模板会跳过，所以加 20 套也只转新的那套。加 `--force` 可强制重新转图。

## 4. 生成预览图的两条路

### 用 PowerPoint / WPS 导出（Windows，推荐）

本机装了 Office 或 WPS 的话**不用装任何额外软件**：

```powershell
powershell -ExecutionPolicy Bypass -File ./tools/export-slides.ps1 -Pptx "C:/Users/lenovo/Desktop/新建文件夹/蓝白色医疗器械.pptx" -Slug "medical-blue"
```

它会：建好 `templates/medical-blue/`、把 pptx 复制成 `deck.pptx`、逐页导出 1280×720 的 PNG、按页序改名成 `s1.png` …
之后再补 `meta.json`、跑 `node generate.mjs` 即可。

默认先试 PowerPoint，失败自动回退 WPS（有些 WPS 另存的文件 PowerPoint 打不开）。也可以强制指定：

```powershell
powershell -ExecutionPolicy Bypass -File ./tools/export-slides.ps1 -Pptx "..." -Slug "my-deck" -Engine wps
```

导出图每页约 1MB，建议顺手压缩（PNG → WebP，通常能压到 1/8）：

```powershell
python tools/shrink.py templates/my-deck/slides
```

### 用 LibreOffice 转（跨平台）

`generate.mjs` 在发现 `slides/` 为空时，会调用 LibreOffice 把 pptx 转 PDF，再用 poppler 的 pdftoppm 转 PNG。

```powershell
winget install TheDocumentFoundation.LibreOffice
scoop install poppler
```

`soffice` 不在 PATH 时可以临时指定（也可以直接用绝对路径）：

```powershell
$env:SOFFICE = "C:/Program Files/LibreOffice/program/soffice.exe"
node generate.mjs
```

**中文字体一定要装**（思源黑体 / 微软雅黑）。缺字体时转出来的图会全是方块，这是最常见的翻车点。

## 5. 部署

**GitHub Pages（推荐）**

1. 在 GitHub 新建一个**空仓库**，名字建议 `ppt-template-library`，可见性选 **Public**（免费账号只能用 Public 开 Pages），不要勾选初始化 README。
2. 安装 Git for Windows：https://git-scm.com/download/win（装完重开终端）。
3. 在项目目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File ./deploy.ps1 -User 你的GitHub用户名
```

4. 打开 https://github.com/你的用户名/ppt-template-library/settings/pages ，Source 选 **Deploy from a branch**，分支 **main**，目录 **/(root)**，Save。
5. 等 1～2 分钟，访问 https://你的用户名.github.io/ppt-template-library/

已经放好 `.nojekyll`，防止下划线开头的目录被忽略；页面里全是相对路径，放在子目录下也能正常工作。

**Cloudflare Pages / Vercel**

框架预设选 None / Static，构建命令留空，输出目录填 `/`，直接连仓库即可。

**自己的服务器**

把整个文件夹拷到 Nginx 的 html 目录就行，不需要 Node。

## 6. 常见问题

**加完模板页面没变？**
先跑 `node generate.mjs`，再强制刷新浏览器（Ctrl+F5）。索引是构建时生成的，不是实时扫描。

**导出脚本提示「禁止运行脚本」？**
用 `powershell -ExecutionPolicy Bypass -File ./tools/export-slides.ps1 ...` 调用，或者先执行
`Set-ExecutionPolicy -Scope Process Bypass`。

**PowerPoint 报「无法打开文件」？**
换成 `-Engine wps` 走 WPS 导出。反过来 WPS 导不出来时，用默认的 PowerPoint 路径。

**路径里有中文/空格？**
支持，但部署到某些静态托管时注意 URL 编码。想更保险，文件夹名用英文 slug，标题写中文。

**仓库太大？**
pptx 本身很占体积。可以用 PowerPoint「另存为 → 压缩图片」瘦身，或把 pptx 放到对象存储，下载按钮改指向外链。

**以后想换成后端？**
`templates.json` 的字段就是未来的 API 返回结构。把 `templates.js` 换成一次 fetch 请求，前端渲染逻辑一行都不用改。

## 7. 演示数据

`templates/` 下有几套由 `tools/make_demo.py` 生成的示例模板（标题多为「商务蓝」「学术答辩极简白」这类），目的是让空库时不至于太空。
换成自己的模板后可以删掉：

```powershell
Remove-Item -Recurse templates/business-blue
node generate.mjs
```
