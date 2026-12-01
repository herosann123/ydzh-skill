# 生成适配器契约

`generate_shots.py` 不直接调用任何模型。它把每个 AI 镜头写成一个 job 文件，交给一个适配器执行：

```text
<adapter> --job job.json --out clip.mp4
```

适配器可以是 Python、Node、Go、可执行文件或批处理脚本，只要满足下面的契约。

## 输入：job.json

```json
{
  "id": "shot_002",
  "image": "C:/work/refs/shot_002.jpg",
  "prompt": "竖屏 9:16，夜晚客厅……",
  "duration": 4,
  "ratio": "9:16",
  "resolution": "720P",
  "start": 1.375,
  "end": 2.833,
  "extra": {}
}
```

| 字段 | 说明 |
|---|---|
| `id` | 镜头编号，仅用于日志 |
| `image` | 参考图的绝对路径（调用方已解析） |
| `prompt` | 生成提示词 |
| `duration` | 期望时长（秒）。适配器应生成 ≥ 这个长度，拼片时再裁 |
| `ratio` | 画幅，如 `9:16`、`16:9` |
| `resolution` | `720P` / `1080P`（自定义适配器可忽略，改用 `extra`） |
| `start` / `end` | 原片里该镜头的起止秒数，供需要参考视频的链路使用 |
| `extra` | shots.json 里该镜头的其他字段，原样透传 |

## 输出

- 成功：把视频写到 `--out` 指定的路径，退出码 0。
- 失败：退出码非 0，stderr 说明原因；不要写半成品文件。

## 可选：`--describe`

实现 `--describe` 时打印一段 JSON，声明能力，便于调用方提前校验：

```json
{
  "name": "my-product",
  "durations": [3, 15],
  "ratios": ["9:16", "16:9"],
  "resolutions": ["720P", "1080P"],
  "reference_images": 1,
  "reference_video": false
}
```

不实现也能用。

## 接入自有链路

1. 复制 `template.py` 为 `my_product.py`；
2. 在 `generate(job, out)` 里调用你的接口：传参考图 + 提示词 + 时长/比例，拿到 mp4 后写到 `out`；
3. 运行：
   ```bash
   python scripts/generate_shots.py --shots shots.json --out-dir out/gen \
     --adapter my_product
   ```
   或者直接给路径：`--adapter ./adapters/my_product.py`。

适配器只负责「一张参考图 → 一段视频」，拆镜、批量、跳过已完成、拼片、字幕、音轨都由外层脚本处理。

## 默认实现

- `bailian.py`：阿里云百炼 `happyhorse-1.0-r2v`，读取 `DASHSCOPE_API_KEY`（环境变量或 `.env`）。
- `template.py`：接入自有链路的骨架，默认未配置，不会静默产出假视频。
