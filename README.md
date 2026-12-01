# ydzh-skill

一点智绘的 Agent Skills 集合：生图、生视频、视频复刻、电商详情页相关的工作流。

## Skills

| Skill | 作用 |
|---|---|
| [video-reshoot](skills/video-reshoot/SKILL.md) | 用参考图生视频模型把一条参考视频重做一版：逐镜生成 AI/人物镜头，保留录屏/UI 镜头，按原时间线拼回，保留原声与字幕。默认适配百炼 `happyhorse-1.0-r2v`，也可通过适配器接入自有生成链路 |
| [detail-page-replica](skills/detail-page-replica/SKILL.md) | 复刻电商详情页长图模板：解析参考图版式，用 HTML 重建，填入商品图与文案，渲染成可上传的 1500px 长图（PNG/JPG） |

## 快速开始

每个 skill 都是标准的 Agent Skills 结构（`SKILL.md` + `references/` + `scripts/`），可以：

- 直接让 Claude Code / Codex 读取对应的 `SKILL.md`；
- 或把整个目录放进项目的 `.claude/skills/` 下；
- 或只把 `scripts/` 当命令行工具用。

以 video-reshoot 为例：

```bash
cd skills/video-reshoot
cp .env.example .env          # 填入 DASHSCOPE_API_KEY
python scripts/generate_shots.py --shots examples/shots.example.json --out-dir out/gen --dry-run
python scripts/assemble.py --shots examples/shots.example.json --gen-dir out/gen --out out/remake.mp4
```

## 依赖

- Python ≥ 3.10
- ffmpeg（`ffmpeg` / `ffprobe` 在 PATH 里）
- 各 skill 自己的模型 API Key（见各自 SKILL.md）
- detail-page-replica 额外需要 Node.js ≥ 18、Chrome/Edge、Pillow

## 说明

- 仓库不包含任何 API Key；`.env` 已被 `.gitignore` 忽略。
- 仓库不包含测试用的视频素材和第三方品牌参考图，示例只给配置和流程。
- 只重做你有权使用的素材；不要复刻真实人物肖像、他人品牌或未授权音乐。发布时遵守平台的 AI 内容标识要求。

## License

暂未指定开源协议。如需对外复用，建议补一个（如 MIT / Apache-2.0）。
