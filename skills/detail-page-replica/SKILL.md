---
name: detail-page-replica
description: 复刻电商商品详情页长图模板，并把用户自己的商品套进去。当用户给出一张详情页模板图或长图，要求“照着这个做我的详情页”“套版”“复刻这个版式”“换个商品出图”“详情页排版”时使用；也用于把已解析好的模板主题快速套用到新品。输出可直接上传的 1500px 长图（PNG/JPG），以及可继续编辑的 HTML。
---

# 详情页复刻（Detail Page Replica）

把一张参考详情页长图解析成可复用的 HTML 主题，再将用户的商品图与文案填入，渲染成新的长图。

**核心判断：不要用 AI 生图去“重画”详情页。** 中文大段文案、尺码表、图标、价格，生图模型都不可控。正确做法是 HTML 复刻——版式由代码还原，图片只做裁切填充，文字永远清晰、可改、可复用。

## 开始前必须确认

缺什么就直接问用户，不要猜：

1. **模板长图路径**（1500 宽最佳；750/800 宽也能做，按比例换算）
2. **商品素材**：封面模特图、商品图、面料特写、穿搭图、细节图
3. **商品信息**：品名、卖点、材质成分、尺码表、试穿数据、颜色
4. **输出宽度**：默认 1500，再导出 750 版本

## 工作目录与路径

每个商品一个目录，不要把产物写进 skill 本体：

```
work/<商品名>/
├─ assets/          素材（复制进来，按槽位命名）
├─ page.html        从主题复制
├─ page.css         可选：本商品的覆盖样式
├─ theme.css        主题样式
├─ content.json     内容清单
└─ output/          渲染产物
```

命令在商品目录执行；`<skill>` 指 skill 根目录（如 `/path/to/detail-page-replica`）。在 skill 根目录执行时可以把 `<skill>/` 省略。

## 工作流

### 第 0 步 · 选路径

- 主题库 `templates/` 里已有同类模板（有 `spec.json` + `theme.html`）→ 复制 `theme.html` / `theme.css` 到 `work/<商品>/`，把 `theme.html` 改名为 `page.html`，直接跳到第 3 步。
- 新模板 → 先做第 1、2 步；完成后把 spec 和主题存进 `templates/`，下次可复用。

### 第 1 步 · 解析模板

1. 切片查看：`python <skill>/scripts/export.py <模板图> <工作目录>`，逐段读 `review/seg_*.jpg`。
2. 按 `references/template-spec.md` 盘点：板块顺序、每块结构、字号、间距、颜色、图片比例。
3. 写 `spec.json`（字段见 template-spec.md），作为后续复刻的唯一依据。

### 第 2 步 · 搭主题

1. 新建主题：复制 `templates/cuckin-2016/` 为 `templates/<主题名>/`，或从 `assets/theme-base.css` 新建。只是套用现有主题：复制到 `work/<商品>/`。
2. 按 spec 改 `theme.css` 的 token 和板块样式，按板块改 `theme.html`。
3. 图片先用 `.ph` 灰色占位块占住，先渲染骨架：
   ```bash
   node <skill>/scripts/render.mjs theme.html preview.png 1500 1
   python <skill>/scripts/export.py preview.png .
   ```
4. 分段对照模板，调字号、间距、裁切，直到版式接近。**这一步不要填真实图片**，先对齐骨架。

### 第 3 步 · 填内容

1. 按 `references/content-schema.md` 把用户素材映射到槽位，写 `content.json` 作为内容清单；**它不会被脚本自动注入**，实际渲染以 `page.html` 为准，改内容时同步改 HTML。
2. 文案缺失时按 `references/copywriting.md` 的语气生成，**先给用户确认再渲染**。
3. 图片一律 `object-fit: cover`，人像焦点取上 1/3；必要时给单张图设 `object-position`。

### 第 4 步 · 出图与自检

1. 渲染：`node <skill>/scripts/render.mjs page.html output/page-1500.png 1500 1`
2. 导出：`python <skill>/scripts/export.py output/page-1500.png output`
   - 同时产出 `page-1500.jpg`、`page-750.jpg`（体积小，适合上传）、`contact.jpg` 总览图。
3. 平台要求切片时：`python <skill>/scripts/export.py output/page-1500.png output 750 1000`（750 宽、每片 1000 高，输出到 `upload/`）。切片高度按平台要求调整，尽量别切断标题和表格。
4. 按 `references/qa-checklist.md` 逐项检查，先看 `contact.jpg` 的节奏，再分段读图对照模板。
5. 不合格就改，重复直到通过。

### 第 5 步 · 交付

| 文件 | 用途 |
|---|---|
| `output/page-1500.jpg` | 上传用（体积小，优先用它） |
| `output/page-1500.png` | 无损原图（存档、二次编辑） |
| `output/page-750.png` / `.jpg` | 平台常用宽度 |
| `output/upload/01.jpg...` | 平台要求切片时的分片 |
| `work/<商品>/page.html` + `theme.css` | 可继续编辑的源文件 |
| `templates/<主题>/spec.json` / `work/<商品>/content.json` | 下次复用的依据 |

## 硬规则

1. **文字不进图片**：所有文案、表格、图标必须用 HTML 渲染，禁止让生图模型画中文。
2. **宽度固定 1500**：`body` 写死宽度，所有尺寸按 1500 设计；750 版用脚本缩放，不要单独排一套。
3. **图片只裁不拉**：`object-fit: cover` + `object-position`，禁止拉伸变形。
4. **字体克制**：一个无衬线主字体 + 可选一个衬线点缀；中文优先 Noto Sans SC / 思源黑体，避免默认宋体。
5. **占位必须替换**：交付前所有 `.ph` 都要换成真实图片；没素材就明确告诉用户，不要交付灰块。
6. **不抄模板内容**：版式可以像，但品牌名、logo、原文案、原商品图都必须换成用户自己的。
7. **缺图先问**：素材不足时按 `references/ai-fill.md` 处理——会话里有生图工具才补图，否则输出缺图清单。
8. **截图友好**：不要用 `loading="lazy"`（长图会加载不到）、`position: fixed` 或 `100vh`（长图会错位）；图片和字体全部用本地路径，不要外链。
9. **AI 补图要诚实**：用了生成图，就不要保留“100% 实物拍摄”这类声明，改成“图片仅供参考”。

## 文件说明

| 路径 | 内容 |
|---|---|
| `references/template-spec.md` | 模板解析方法、测量换算、spec.json 字段 |
| `references/layout-patterns.md` | 常见板块的 HTML/CSS 配方（封面、网格、表格、图标行等） |
| `references/content-schema.md` | content.json 结构、图片槽位映射规则 |
| `references/copywriting.md` | 按模板语气写文案、避坑（广告法） |
| `references/qa-checklist.md` | 出图前检查清单 |
| `references/ai-fill.md` | 缺图时的补图提示词与流程 |
| `templates/cuckin-2016/` | 示例主题：10 个板块、预览长图（参考图未随仓库分发） |
| `assets/theme-base.css` | 新主题的起点：reset + token + 基础组件 |
| `assets/icons/` | 养护 / 购物图标 SVG |
| `scripts/render.mjs` | 本机 Chrome 渲染整页长图（无 npm 依赖） |
| `scripts/export.py` | 导出 1500/750（PNG+JPG）、审阅切片、总览图、上传分片 |
| `scripts/stitch.py` | 超长页分块截图拼接（render.mjs 自动调用） |

## 环境自检

```bash
node -v                                  # 需要 ≥ 18
python -c "import PIL; print(PIL.__version__)"
```

没有 Pillow：`python -m pip install pillow`。macOS/Linux 把 `python` 换成 `python3`。找不到 Chrome 时设置环境变量 `CHROME` 指向 `chrome.exe` 或 `msedge.exe`。

## 常见情况

- **模板是 750 宽**：所有尺寸 ×2 后按 1500 排；字体用 1500 下的绝对值，不要用 rem。
- **模板有视频/动图**：用静态封面图占位，交付时注明“原模板此处为视频，长图不可播放”。
- **用户只要某几段**：按板块裁剪 theme.html 即可，不必整页复刻。
- **同一模板长期复用**：把主题留在 `templates/`，每次只改 `page.html` 的内容和 `assets/` 图片，重渲染；`content.json` 作为清单同步更新。

## 安装

- 项目内：放在 `<项目>/.claude/skills/detail-page-replica/`。
- 全局：把整个目录复制到 `~/.claude/skills/detail-page-replica/`，任意项目可用。
