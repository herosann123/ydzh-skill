# 模板解析规范

目标：把一张详情页长图，变成一份可执行的 `spec.json`——板块顺序、每块结构、字号、间距、颜色、图片比例全部量化。

## 1. 切片读图

```bash
python scripts/export.py <模板图> <工作目录>
```

会生成 `review/seg_00..07.jpg`（每段 750 宽）。一次读 3–4 段，记录每段的板块边界和全局 y 坐标（第 n 段起点 = n × 段高）。

## 2. 测量与换算

所有尺寸先在 750 宽切片上量，再换算到 1500：

| 模板宽度 | 换算系数 | 说明 |
|---|---|---|
| 750 | ×2 | 淘宝常见宽度 |
| 790 | ×1.899 | |
| 800 | ×1.875 | |
| 1500 | ×1 | 高清原图 |

测量口径：

- **字号**：中文按方块字高度估；英文按大写字母高度 ÷ 0.7。
- **行距**：相邻两行基线距离。
- **间距**：板块头到内容、板块到板块的空白高度。
- **边距**：内容左边缘到页面左边缘。
- **图片比例**：宽 ÷ 高，用比例而非绝对尺寸，换素材时才不崩。

参考基线（1500 宽、白底、留白型详情页）：

| 项目 | 常见值 |
|---|---|
| 左右边距 | 60–80 |
| 正文 | 24–28 / 行高 1.9–2.1 |
| 板块头英文 | 42–50，细体，字距 0.12–0.2em |
| 板块头中文 | 48–54，半粗 |
| 板块间距 | 260–360 |
| 图片全幅高度 | 1200–2200 |

## 3. 取色

```python
from PIL import Image
im = Image.open("review/seg_00.jpg").convert("RGB")
for p in [(10, 10), (400, 600), (60, 900)]:   # 背景 / 正文 / 线条
    print(p, "#%02x%02x%02x" % im.getpixel(p))
```

记录：背景、正文、次要文字、分隔线、强调色（红/金）、按钮底色。

## 4. 字体判断

只判断三件事：

1. 无衬线 / 衬线（看笔画末端有无装饰）。
2. 字重（细 / 常规 / 中粗 / 粗）。
3. 字距（英文标题是否明显拉宽，中文是否疏排）。

CSS 字体栈建议：

```css
--sans: "Helvetica Neue", "Segoe UI", "Noto Sans SC", "Microsoft YaHei", sans-serif;
--serif: "Noto Serif SC", "Songti SC", "SimSun", serif;
```

## 5. spec.json

```json
{
  "name": "cuckin-2016",
  "source": "参考图绝对路径",
  "canvas": { "width": 1500, "height": 21240, "background": "#ffffff" },
  "fonts": { "sans": "Noto Sans SC", "serif": "Noto Serif SC" },
  "palette": {
    "ink": "#161616",
    "body": "#4b4b4b",
    "muted": "#6f6f6f",
    "line": "#e7e7e7",
    "accent": "#b0392e"
  },
  "rhythm": {
    "sidePadding": 68,
    "sectionPadding": 150,
    "headerToBody": 112
  },
  "type": {
    "body": { "size": 26, "lineHeight": 1.95 },
    "sectionEn": { "size": 46, "weight": 300, "tracking": "0.18em" },
    "sectionCn": { "size": 50, "weight": 600 }
  },
  "sections": [
    { "id": "hero", "type": "hero", "fields": ["title", "story", "cta"] },
    { "id": "recommend", "type": "grid", "columns": 3, "rows": 2, "cardRatio": 0.82 },
    { "id": "description", "type": "info", "fields": ["paragraph", "color", "size", "fabric", "care"] },
    { "id": "size", "type": "table", "tables": ["sizeChart", "fitGuide"] },
    { "id": "fabric", "type": "fullImageText", "shot": "fabric", "bullets": 4 },
    { "id": "colors", "type": "colorStrips", "strips": 4 },
    { "id": "fabricDetails", "type": "collage", "layout": "1.06:1", "fields": ["lead", "paragraph"] },
    { "id": "guide", "type": "lookbook", "fields": ["productName"] },
    { "id": "model", "type": "gallery", "shots": 2 },
    { "id": "shopping", "type": "noticeRows", "rows": 3 }
  ],
  "imageSlots": [
    { "id": "hero", "ratio": "1500:2120", "minWidth": 1500, "subject": "model-full-body" },
    { "id": "recommend", "ratio": "0.82", "count": 6, "subject": "product" },
    { "id": "fabric", "ratio": "1500:1480", "subject": "texture" },
    { "id": "collageBig", "ratio": "0.8", "subject": "detail" },
    { "id": "collageSide", "ratio": "1.55", "count": 2, "subject": "detail" },
    { "id": "guide", "ratio": "0.75", "subject": "outfit" },
    { "id": "model", "ratio": "1500:1900", "count": 2, "subject": "model" }
  ]
}
```

板块 `type` 用词尽量固定，方便跨模板复用：`hero`、`grid`、`info`、`table`、`fullImageText`、`colorStrips`、`collage`、`lookbook`、`gallery`、`noticeRows`。

## 6. 保真等级

先和用户确认要哪一级，默认 L1：

- **L1 结构复刻**：板块顺序、栅格、字号层级、留白比例一致。快，适合大多数需求。
- **L2 像素级**：逐段叠图对照，尺寸误差 < 2%。慢，适合直接对打同一款。
- **L3 风格借鉴**：只取配色、字体、气质，自己组版。

## 7. 常见陷阱

- **模板本身被平台压缩过**：边缘发虚、文字有 JPEG 噪点，不要按像素认字号，按比例估。
- **分辨率不一致**：模板 750、你的素材 1500 是好事；反过来素材会糊，提前提醒用户。
- **首屏是否含平台导航**：淘宝截图顶部可能带价格/标题栏，解析时从详情图第一屏开始。
- **图片里的文字**：模板里若有「图片上的字」（如英文标语），它属于图片内容，不要误当 HTML 文字；反过来，能用 HTML 排的字不要做成图片。
