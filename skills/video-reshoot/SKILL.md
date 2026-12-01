---
name: video-reshoot
description: 用参考图生视频模型把一条参考视频重做一版：逐镜提取参考帧，生成新片段，再按原时间线拼回，保留原声、字幕和常驻标题。默认适配阿里云百炼 happyhorse-1.0-r2v，也可通过适配器接入自有生成链路。当用户说「把这条视频重拍一版」「用生图/生视频模型复刻」「换个人物或产品重做这条片」时使用。
---

# 视频重做（Video Reshoot）

用「参考图 → 视频」模型，把原片里的 AI/人物镜头重新生成，再和原片里的真实素材镜头拼回同一条时间线。

## 先判断：哪些镜头重做，哪些必须保留

| 镜头类型 | 处理 |
|---|---|
| AI 生成的人物 / 场景 | **重做**：拿原片关键帧当参考图，重新生成 |
| 录屏、界面截图、代码模板、图表 | **保留原片**：重生成只会把文字和 UI 画错 |
| 实拍（口播、开箱、产品） | 默认保留；要换人/换产品时才重做，参考图要清晰 |
| 静态图推拉 | 可保留，或用图片 + 运镜本地重建 |

不要整条全量重做。重做比例越高，成本越高、跨镜头一致性越难保证。

## 前置

- Python ≥ 3.10、ffmpeg
- 一个生成适配器：
  - 默认 `bailian`：阿里云百炼 `happyhorse-1.0-r2v`，需要 `DASHSCOPE_API_KEY`（环境变量或 `.env`）；
  - 自有链路：按 `scripts/adapters/README.md` 的契约写一个适配器，用 `--adapter` 指定。
- 可选：rea-video 用于自动拆镜、出参考帧（本 skill 不包含它，见 https://github.com/JuneYaooo/rea-video）

## 输入：shots.json

所有脚本都读同一份 `shots.json`：

```json
{
  "source": "reference.mp4",
  "size": [480, 854],
  "fps": 24,
  "shots": [
    {"id": "shot_001", "start": 0.0, "end": 1.375, "kind": "original"},
    {"id": "shot_002", "start": 1.375, "end": 2.833, "kind": "ai",
     "ref": "refs/shot_002.jpg", "prompt": "竖屏 9:16，夜晚客厅……保持参考图中的人物外观、服装、构图和光线。画面不要字幕、不要文字。"}
  ]
}
```

- `kind`：`ai` 表示重做，`original` 表示从原片剪。
- `ref`：参考图，相对 `shots.json` 所在目录；建议 ≥ 300×300，已擦掉字幕。
- `prompt`：只对 `ai` 必填。写清主体、动作、场景、光线、运镜，并强调要保持参考图的外观与构图。
- 有 rea-video 拆解结果时，可先跑 `scripts/from_rea_video.py` 生成骨架，再从 `video/remake.md` 把每镜提示词补进去。

## 工作流

### 1. 拆镜、定时间轴

用 rea-video 拆解（推荐），或手动按原片切点写 `shots.json`。AI 镜头的参考帧优先用擦掉字幕的版本（rea-video 的 `remake/refs/`）。

### 2. 生成

```bash
python scripts/generate_shots.py --shots shots.json --out-dir out/gen
# 接入自有链路：
python scripts/generate_shots.py --shots shots.json --out-dir out/gen --adapter my_product
```

- 逐镜顺序调用，默认 720P、9:16、4 秒；已有文件会跳过。
- 只跑某几镜：`--only shot_002 shot_005`
- 只预览命令不调用：`--dry-run`
- 单镜调试（默认适配器）：`python scripts/r2v.py --image ref.jpg --prompt "..." --out clip.mp4`

默认适配器的参数（`references/bailian-r2v.md`）：时长 3–15 秒，分辨率 720P/1080P，比例支持 `9:16`、`16:9` 等。自有链路按自己的接口能力来。

### 接入自己的生成链路

生成调用集中在 `scripts/adapters/`，外层脚本只认一个契约：

```text
<adapter> --job job.json --out clip.mp4
```

- `job.json` 里有参考图绝对路径、提示词、时长、比例、分辨率、原片起止时间；
- 适配器把视频写到 `--out`，退出码 0 表示成功；
- 复制 `adapters/template.py` 为 `my_product.py`，实现 `generate(job, out)` 即可；
- 拆镜、批量、跳过已完成、拼片、字幕、音轨都不需要改。

适配器契约详见 `scripts/adapters/README.md`。

### 3. 拼片

```bash
python scripts/assemble.py --shots shots.json --src reference.mp4 \
  --gen-dir out/gen --ass overlays.ass --out out/remake.mp4
```

- AI 镜头：生成片段剪到原镜头长度，缩放裁切到原片尺寸，去掉模型水印，烧上该镜头的字幕和常驻标题。
- 其他镜头：直接从原片剪（它们本来就带字幕）。
- 最后接回原片音轨。
- 没有 ASS 字幕文件时可省略 `--ass`；没有水印时可省略 `--delogo`。

### 4. 验收

- 逐镜抽帧看：人物是否一致、关键物件是否还在、构图是否偏离。
- 检查字幕是否只出现一次（原片镜头不要重复烧）。
- 检查音画长度是否一致、原声是否保留。

## 提示词要点

- 开头写画幅与场景：「竖屏 9:16，夜晚客厅。」
- 主体外观照参考图写全：发型、服装、眼镜、道具。
- 动作写清楚，幅度别夸张：「抬头惊讶地询问，眉毛上扬、嘴微张」。
- **强调物件保持**：「右手始终握着手机」「双手始终捧着马克杯」——不写，模型常在 1–2 秒后把物件丢掉。
- 结尾固定两句：「保持参考图中的人物外观、服装、构图和光线。画面不要字幕、不要文字。」

## 已知边界

- **水印**：happyhorse 输出右下角带 `Happy Horse`，用 `--delogo` 去掉；坐标按输出尺寸给。
- **小物件会消失**：生成到后半段常丢手机、杯子等小道具，优先用片段前 1–2 秒。
- **构图会变宽**：模型倾向重新取景，生成版通常比原片更广；必要时按参考帧裁切。
- **跨镜头不是同一张脸**：每镜各自参考图会有随机性；要更稳就额外传同一张人物参考图（多参考图）。
- **口型不对台词**：画面不是按原声驱动的，拼回原声后口型只能大致对上。
- **时长**：单次 3–15 秒，镜头更短就生成最短时长再剪。

## 合规

- 只重做你有权使用的素材；不要复刻真实人物肖像、他人品牌或未授权音乐。
- 发布时遵守平台的 AI 内容标识要求。
- API Key 只放本地 `.env` 或环境变量，不要提交进仓库、不要贴进对话。
