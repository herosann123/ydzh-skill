# 默认适配器：阿里云百炼 happyhorse-1.0-r2v

实测于 2026-11，模型名 `happyhorse-1.0-r2v`，参考图生视频（reference-to-video）。
这是 `scripts/adapters/bailian.py` 的实现细节；换成自有链路时不需要读这一页。

## 认证与端点

- Key：`DASHSCOPE_API_KEY`，请求头 `Authorization: Bearer <key>`
- 提交（异步）：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
  - 必须带头 `X-DashScope-Async: enable`
- 查询：`GET https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}`

## 请求体

```json
{
  "model": "happyhorse-1.0-r2v",
  "input": {
    "prompt": "竖屏 9:16，夜晚客厅……",
    "media": [
      {"type": "reference_image", "url": "data:image/jpeg;base64,..."}
    ]
  },
  "parameters": {
    "resolution": "720P",
    "duration": 4,
    "ratio": "9:16"
  }
}
```

### input.media

- 必须是对象数组，`type` 只接受 `reference_image`（传 `reference_video` 会报错）。
- `url` 支持 **data URI**：`data:image/jpeg;base64,...`，服务端会自己转存，不必先传 OSS。
- 图片最小 **300×300**，低于这个尺寸报 `resolution must be at least 300x300`。

### parameters

| 字段 | 取值 | 说明 |
|---|---|---|
| `resolution` | `720P` / `1080P` | 其他值报错 |
| `duration` | 3–15（秒） | 超出报 `duration must be between 3 and 15 seconds` |
| `ratio` | `16:9` `9:16` `4:3` `3:4` `1:1` `5:4` `4:5` `9:21` `21:9` `3:1` `1:3` `3.2:1` `1:3.2` `4:1` `1:4` | 不传默认横屏 16:9 |
| `size` | `720*1280` 这种格式 | 也可直接指定像素尺寸 |

注意：**未知参数会被静默忽略**，不会报错。想确认字段是否生效，用非法值探测（例如 `ratio: "zzz"` 会返回枚举错误；不报错说明字段不存在）。

## 响应与轮询

提交成功：

```json
{"output": {"task_id": "…", "task_status": "PENDING"}}
```

轮询结果 `output.task_status`：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED`。

成功时 `output.video_url` 是下载地址；失败时 `output.code` / `output.message` 给出原因。

实测生成耗时约 **75–90 秒 / 段**（4–5 秒 720P）。

## 输出规格

- 720P 竖屏输出为 720×1280，24fps，H.264 + AAC（带环境音）。
- 右下角带 `Happy Horse` 水印，需后期 `delogo` 或裁切。
- 单段时长会比请求值多约 0.1–0.2 秒，剪辑时按原镜头长度裁。

## 常见错误

| 报错 | 原因 |
|---|---|
| `Field required: input.prompt & Field required: input.media` | 缺字段 |
| `Input should be a valid dictionary or instance of MediaItem: input.media.0` | media 传了字符串数组，要对象数组 |
| `Input should be 'reference_image': input.media.0.type` | type 只能是 `reference_image` |
| `Failed to download remote file.` | 图片 URL 不可访问 |
| `resolution must be at least 300x300, got 1x1` | 参考图太小 |
| `Input should be '1080P' or '720P'` | 分辨率取值错误 |
| `duration must be between 3 and 15 seconds` | 时长越界 |
