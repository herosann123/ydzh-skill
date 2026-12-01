# cuckin-2016 主题

轻奢极简电商详情页，10 个板块，1500 × 18847。参考原图未随仓库分发（第三方品牌素材，仅本地分析用）。

## 预览

- `preview.png` — 1500 宽整页（当前为灰色占位块）
- `page-750.png` — 750 宽缩放版
- `contact.jpg` — 8 段总览
- `review/seg_00..07.jpg` — 审阅切片

## 结构

| # | 板块 | 类名 | 图片槽位 |
|---|---|---|---|
| 01 | 封面 | `.hero` | 1500×2120 模特图 |
| 02 | 热卖推荐 | `.grid-3` | 6 张 0.82 竖图 |
| 03 | 商品描述 | `.section` | 无 |
| 04 | 尺码 / 试穿 | `.section` | 无 |
| 05 | 面料信息 | `.fabric` | 1500×1480 面料图 |
| 06 | 色卡 | `.color-strip` | 4 张 1500×300 |
| 07 | 面料细节 | `.collage` | 1 张 4:5 + 2 张横图 |
| 08 | 穿搭指南 | `.guide` | 460×613 穿搭图 |
| 09 | 模特展示 | `.model-imgs` | 2 张 1500×1900 |
| 10 | 购物须知 | `.shop-row` | 无 |

## 怎么用

```bash
# <skill> = 本 skill 根目录，例如 /path/to/detail-page-replica
# 1. 复制主题到工作目录
cp -r <skill>/templates/cuckin-2016 work/my-product
cd work/my-product
mkdir -p output

# 2. 把图片放进 assets/（按 content.example.json 命名）
# 3. 按 content.example.json 写 content.json（内容清单，不会自动注入）
# 4. 替换 theme.html 里的 .ph 占位块为 <img>，并同步改文字
#    例如：
#    <div class="ph" data-label="封面模特图"></div>
#    → <img src="assets/01-hero.jpg" alt="">
# 5. 渲染
node <skill>/scripts/render.mjs theme.html output/page-1500.png 1500 1
python <skill>/scripts/export.py output/page-1500.png output
```

## 改版提醒

- 换文字只改 `theme.html` 对应板块，不动 CSS。
- 换尺寸改 `theme.css` 顶部 `:root` 的 `--px`，以及各板块的 `font-size`。
- 图片比例要匹配槽位，不匹配就换图或改版式，不要拉伸。
- 品牌名 `N°01` 是占位，必须换成用户自己的。

## 参考

原图未随仓库分发（第三方品牌素材）；解析结论见 `spec.json`。
