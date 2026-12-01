# 板块配方

从 `templates/cuckin-2016/` 里拆出来的可复用板块。新模板先判断每段属于哪种 type，再套对应配方、改尺寸。

所有尺寸按 1500 宽。`--px: 68px` 是左右边距，`--line: #e7e7e7` 是分隔线。

## 1. 三段式板块头（最常用）

```html
<div class="sec-head">
  <div class="sec-en">RECOMMEND</div>
  <div class="sec-cn">热卖推荐</div>
  <div class="sec-rule"></div>
</div>
```

```css
.sec-en { font-size: 46px; font-weight: 300; letter-spacing: .18em; line-height: 1.15; }
.sec-cn { margin-top: 10px; font-size: 50px; font-weight: 600; line-height: 1.35; }
.sec-rule { width: 56px; height: 3px; margin-top: 28px; background: #111; }
```

变体：

- 只有中文（现代/日系）：去掉 `.sec-en`，中文 40–44px。
- 只有英文（极简）：英文 52–60px，字距 0.2em。
- 带通栏分隔线：给 `.sec-head` 加 `sec-head--line`，`border-bottom: 1px solid var(--line)`，左右负边距出血。

## 2. 封面色块（hero）

```html
<section class="hero">
  <div class="hero-img"><img src="hero.jpg" alt=""></div>
  <div class="hero-shade"></div>
  <div class="hero-copy">
    <h1 class="hero-title">N°01</h1>
    <div class="hero-body"><p>品牌故事，120–160 字……</p></div>
    <a class="hero-cta" href="#">探索本期新品</a>
  </div>
</section>
```

```css
.hero { position: relative; height: 2120px; overflow: hidden; }
.hero-img { position: absolute; inset: 0; }
.hero-img img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 30%; }
.hero-shade { position: absolute; inset: 0;
  background: linear-gradient(180deg, transparent 28%, rgba(0,0,0,.06) 52%, rgba(0,0,0,.34) 100%); }
.hero-copy { position: absolute; left: 68px; right: 68px; top: 688px; color: #fff; }
.hero-title { font-size: 245px; font-weight: 200; line-height: 1; }
.hero-body { max-width: 1200px; margin-top: 72px; font-size: 27px; font-weight: 300; line-height: 2.45; }
.hero-cta { display: flex; align-items: center; justify-content: center;
  width: 1000px; height: 112px; margin-top: 78px; background: rgba(243,241,236,.94);
  color: #151515; font-size: 25px; font-weight: 600; text-decoration: underline; }
```

要点：

- 压字必须加遮罩，否则浅色图上的白字会糊。
- 标题用 `font-weight: 200` 的大字号制造「贵感」；不要用粗黑体。
- 文案长度控制在 120–160 字，7 行左右最贴封面比例。

## 3. 商品网格

```html
<div class="grid-3">
  <article class="card">
    <div class="thumb"><img src="p1.jpg" alt=""></div>
    <div class="name">扭结莫代尔混纺衬衫</div>
    <div class="brand">N°01</div>
  </article>
  <!-- ×6 -->
</div>
```

```css
.grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); column-gap: 44px; row-gap: 96px; }
.card .thumb { aspect-ratio: .82; overflow: hidden; }
.card .thumb img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 20%; }
.card .name { margin-top: 30px; text-align: center; font-size: 26px; font-weight: 500; }
.card .brand { margin-top: 12px; text-align: center; font-size: 13px; letter-spacing: .16em; }
```

变体：4 列（column-gap 28）、2 列（大图）、横滑条（`display:flex; overflow-x:auto`，但长图里不建议）。

## 4. 规格表 / 试穿表

```html
<table>
  <thead><tr><th>尺码</th><th>S</th><th>M</th><th>L</th><th>XL</th></tr></thead>
  <tbody>
    <tr><td>衣长</td><td>52</td><td>54</td><td>56</td><td>–</td></tr>
  </tbody>
</table>
```

```css
table { width: 100%; border-collapse: collapse; font-size: 24px; table-layout: fixed; }
th, td { padding: 27px 14px; text-align: center; font-weight: 400; }
th { font-weight: 600; border-bottom: 1px solid #bfbfbf; }
th:first-child, td:first-child { width: 26%; padding-left: 40px; text-align: left; }
tbody tr:nth-child(even) { background: #f7f7f7; }
```

要点：表头下一条线就够，行与行之间不要全画线；隔行浅灰更高级。缺数据用 `–`，不要留空。

## 5. 养护图标行

```html
<div class="care-icons">
  <div class="care-item">
    <svg viewBox="0 0 100 100"><!-- 图标路径 --></svg>
    <span>轻柔手洗</span>
  </div>
  <!-- ×4 -->
</div>
```

```css
.care-icons { display: grid; grid-template-columns: repeat(4, 1fr); margin-top: 46px; }
.care-item { position: relative; display: flex; flex-direction: column; align-items: center; }
.care-item:not(:last-child)::after {
  content: ""; position: absolute; top: 26px; right: 0; width: 1px; height: 150px; background: var(--line);
}
.care-item svg { width: 104px; height: 104px; fill: none; stroke: #4a4a4a; stroke-width: 1.3; }
.care-item span { margin-top: 18px; font-size: 17px; color: #6f6f6f; }
```

图标直接用 `assets/icons/care-*.svg` 的内容内联，改 `stroke` 颜色即可统一风格。

## 6. 全幅图文叠加

```html
<section class="fabric">
  <img src="fabric.jpg" alt="">
  <div class="fabric-copy">
    <p class="bullet">Fabric info</p>
    <p class="bullet">面料说明……</p>
    <p class="bullet">55.1% 绵羊毛 34% 锦纶 6.1% 山羊毛 4.8% 桑蚕丝</p>
  </div>
</section>
```

```css
.fabric { position: relative; height: 1480px; overflow: hidden; }
.fabric > img { width: 100%; height: 100%; object-fit: cover; }
.fabric-copy { position: absolute; left: 68px; right: 160px; bottom: 92px; color: #fff; }
.bullet { position: relative; margin-bottom: 34px; padding-left: 44px; font-size: 27px; line-height: 1.95; }
.bullet::before { content: ""; position: absolute; left: 0; top: .78em;
  width: 13px; height: 13px; border-radius: 50%; background: #fff; }
```

深色面料图可直接白字；浅色图先在 CSS 里垫一层 `linear-gradient` 或给文字加 `text-shadow`。

## 7. 色卡条

```html
<div class="color-strip">
  <img src="color-navy.jpg" alt="">
  <div class="label">藏蓝色</div>
</div>
```

```css
.color-strip { position: relative; height: 300px; margin-top: 13px; overflow: hidden; }
.color-strip img { width: 100%; height: 100%; object-fit: cover; }
.color-strip .label { position: absolute; left: 68px; top: 50%; transform: translateY(-50%);
  display: flex; align-items: center; gap: 24px; color: #fff; font-size: 27px; }
.color-strip .label::before { content: ""; width: 13px; height: 13px; border-radius: 50%; background: #fff; }
```

素材不足时，用同一张面料图加 CSS 滤镜（`filter: sepia() hue-rotate()`）做色卡，比留空好。

## 8. 细节拼图

```html
<div class="collage">
  <div class="big"><img src="d1.jpg" alt=""></div>
  <div class="side">
    <div><img src="d2.jpg" alt=""></div>
    <div><img src="d3.jpg" alt=""></div>
  </div>
</div>
```

```css
.collage { display: grid; grid-template-columns: 1.06fr 1fr; gap: 18px; margin-top: 84px; }
.collage .big { aspect-ratio: 4 / 5; overflow: hidden; }
.collage .side { display: grid; grid-template-rows: 1fr 1fr; gap: 18px; }
.collage img { width: 100%; height: 100%; object-fit: cover; }
```

左右比例按模板来；没有方图时，右列两张可以合并成一张竖图。

## 9. 穿搭 / 关联单品

```html
<div class="guide">
  <div class="guide-img"><img src="look.jpg" alt=""></div>
  <div class="guide-side">
    <div class="guide-kicker">搭配单品 / STYLED WITH</div>
    <div class="guide-name">高腰直筒系带牛仔裤<span class="guide-plus">+</span></div>
  </div>
</div>
```

```css
.guide { display: flex; align-items: flex-start; }
.guide-img { flex: none; width: 460px; aspect-ratio: 3 / 4; overflow: hidden; }
.guide-side { padding: 24px 0 0 56px; }
.guide-kicker { font-size: 15px; letter-spacing: .22em; color: #9a9a9a; }
.guide-name { margin-top: 18px; font-size: 32px; font-weight: 500; line-height: 1.55; }
.guide-plus { display: inline-flex; align-items: center; justify-content: center;
  width: 46px; height: 46px; margin-left: 14px; border: 1px solid #222; border-radius: 50%;
  font-size: 30px; font-weight: 300; vertical-align: 5px; }
```

## 10. 购物须知

```html
<div class="shop-row">
  <div class="shop-icon">
    <svg viewBox="0 0 100 100"><!-- 图标 --></svg>
    <span>发货时效</span>
  </div>
  <p class="shop-text">现货商品付款后 48 小时内完成发货……</p>
</div>
```

```css
.shop-row { display: grid; grid-template-columns: 340px 1fr; gap: 50px;
  padding: 74px 0; border-bottom: 1px solid var(--line); }
.shop-row:first-of-type { border-top: 1px solid var(--line); }
.shop-icon { display: flex; flex-direction: column; align-items: center; gap: 16px; }
.shop-icon svg { width: 110px; height: 110px; fill: none; stroke: #333; stroke-width: 1.4; }
.shop-icon span { font-size: 26px; font-weight: 700; }
.shop-text { padding-top: 26px; font-size: 22px; line-height: 2.15; color: #555; }
```

图标用 `assets/icons/shop-*.svg`。

## 改造原则

1. **先量比例，再套配方**：同一配方在不同模板里只是数字不同，结构别乱改。
2. **板块可增删**：用户没有尺码表就删掉整段，但保持留白节奏；不要塞占位表。
3. **不要为了填满而加板块**：白多图少是这类详情页的常态，空一点比堆满高级。
4. **换图先看比例**：原图 3:4，新图 1:1，必须裁切而不是改槽位，否则整段塌。
