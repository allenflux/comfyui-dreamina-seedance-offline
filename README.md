# Dreamina Seedance

简体中文 · [English](README.en.md)

## 简介

通过 Dreamina 在线服务把文字或图片生成视频。节点在 ComfyUI 内提交任务，完成后可把画面和音频交给后续节点。

**主要功能**

- 以文字、图片链接或画布上的图像作为输入
- 文生视频支持 720p、1080p 和固定镜头
- 分别返回画面、帧数、帧率、状态和音频

<details>
<summary>常用参数的可选值</summary>

- [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2) · `aspect_ratio`  
  `16:9` · `9:16` · `1:1` · `4:3` · `3:4`
- [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2) · `resolution`  
  `720p` · `1080p`

</details>

<a name="catalog"></a>

[查看全部 3 个节点及接线图](#ports)

## 示例

<details>
<summary>用文字描述生成视频</summary>

相关节点　[🌊 Dreamina Seedance 2.0 (文生视频)](#node-2)

![用文字描述生成视频](docs-cn/art/workflow.svg)

![🌊 Dreamina Seedance 2.0 (文生视频) 接线图](docs-cn/art/node-002.svg)

</details>

## ComfyUI 工作流

在画布上添加 [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2)。

填写服务地址和画面描述，选择画幅、时长与分辨率。生成完成后，将返回的帧序列与帧率一起接入视频合成节点。

文生视频开启 `use_env_url` 时读取 `DREAMINA_BASE_URL`，关闭时填写 `base_url`。`DreaminaSeedanceImageToVideo` 读取 `DREAMINA_BASE_URL`。2.0 图生视频需要 `DREAMINA_TASK_BASE_URL` 和 `FRW_API_KEY`，上传本地图片还需 `DREAMINA_UPLOAD_BASE_URL`。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-dreamina-seedance-offline@1.0.6 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `🌊 Dreamina Seedance 2.0 (文生视频)`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

<a name="ports"></a>

## 参数与接线图

<a name="node-1"></a>

<details>
<summary>🌊 Dreamina Seedance 2.0 (图生视频)</summary>

工作流标识 `DreaminaSeedanceImageToVideo`　·　菜单 `Video Generation/Dreamina`

![🌊 Dreamina Seedance 2.0 (图生视频) · 接线图](docs-cn/art/node-001.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `prompt` | `STRING` | 接线输入 |
| 必填 | `image_url` | `STRING` | 接线输入 |
| 必填 | `aspect_ratio` | `COMBO` | 下拉选项 |
| 必填 | `duration` | `INT` | 3 ～ 10 |
| 必填 | `resolution` | `COMBO` | 下拉选项 |
| 必填 | `generate_audio` | `BOOLEAN` | 布尔值 |
| 必填 | `camera_fixed` | `BOOLEAN` | 布尔值 |
| 必填 | `seed` | `INT` | 整数 |
| 必填 | `poll_interval` | `FLOAT` | 1.0 ～ 10.0 |
| 必填 | `max_wait_time` | `INT` | 60 ～ 1200 |
| 可选 | `audio_url` | `AUDIO` | 音频 |
| 可选 | `negative_prompt` | `STRING` | 文本 |
| 可选 | `use_env_url` | `BOOLEAN` | 布尔值 |
| 输出 1 | `images` | `IMAGE` | 图像批次 |
| 输出 2 | `frame_count` | `INT` | 整数 |
| 输出 3 | `fps` | `FLOAT` | 浮点数 |
| 输出 4 | `status` | `STRING` | 文本 |
| 输出 5 | `audio` | `AUDIO` | 音频 |

可作为工作流执行终点。

</details>

<a name="node-2"></a>

<details>
<summary>🌊 Dreamina Seedance 2.0 (文生视频)</summary>

工作流标识 `DreaminaSeedanceTextToVideo`　·　菜单 `Video Generation/Dreamina`

![🌊 Dreamina Seedance 2.0 (文生视频) · 接线图](docs-cn/art/node-002.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `prompt` | `STRING` | 接线输入 |
| 必填 | `base_url` | `STRING` | 文本 |
| 必填 | `aspect_ratio` | `COMBO` | 下拉选项 |
| 必填 | `duration` | `INT` | 3 ～ 10 |
| 必填 | `resolution` | `COMBO` | 下拉选项 |
| 必填 | `generate_audio` | `BOOLEAN` | 布尔值 |
| 必填 | `camera_fixed` | `BOOLEAN` | 布尔值 |
| 必填 | `seed` | `INT` | 整数 |
| 必填 | `poll_interval` | `FLOAT` | 1.0 ～ 10.0 |
| 必填 | `max_wait_time` | `INT` | 60 ～ 1200 |
| 可选 | `negative_prompt` | `STRING` | 文本 |
| 可选 | `use_env_url` | `BOOLEAN` | 布尔值 |
| 输出 1 | `images` | `IMAGE` | 图像批次 |
| 输出 2 | `frame_count` | `INT` | 整数 |
| 输出 3 | `fps` | `FLOAT` | 浮点数 |
| 输出 4 | `status` | `STRING` | 文本 |
| 输出 5 | `audio` | `AUDIO` | 音频 |

可作为工作流执行终点。

</details>

<a name="node-3"></a>

<details>
<summary>🌊 Seedance 2.0 (FRW图生视频)</summary>

工作流标识 `DreaminaSeedance20ImageToVideo`　·　菜单 `dreamina/seedance`

![🌊 Seedance 2.0 (FRW图生视频) · 接线图](docs-cn/art/node-003.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `image` | `IMAGE` | 图像批次 |
| 必填 | `prompt` | `STRING` | 文本 |
| 必填 | `aspect_ratio` | `COMBO` | 下拉选项 |
| 必填 | `resolution` | `COMBO` | 下拉选项 |
| 必填 | `duration` | `INT` | 4 ～ 15 |
| 必填 | `seed` | `INT` | 整数 |
| 必填 | `generate_audio` | `BOOLEAN` | 布尔值 |
| 必填 | `camera_fixed` | `BOOLEAN` | 布尔值 |
| 可选 | `image_url` | `STRING` | 文本 |
| 可选 | `negative_prompt` | `STRING` | 文本 |
| 输出 1 | `frames` | `IMAGE` | 图像批次 |
| 输出 2 | `frame_count` | `INT` | 整数 |
| 输出 3 | `fps` | `FLOAT` | 浮点数 |
| 输出 4 | `status_message` | `STRING` | 文本 |
| 输出 5 | `audio` | `AUDIO` | 音频 |

可作为工作流执行终点。

</details>

---

[打包说明](PACKAGING.md)

<a name="original"></a>

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-dreamina-seedance-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`comfyui-dreamina-seedance`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`15` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 清理.env.example密钥与内网API域名+4项必填配置缺省明确报错.
- **Built-in offline fallbacks**: none required.

## 必填配置项与缺省报错说明（Required Configuration）

本仓库公开化时已彻底清除内网地址与密钥默认值；运行时若以下必填项未配置，节点将直接抛出明确报错并指出缺失的环境变量/参数名：

| 配置项（环境变量 / 节点参数） | 说明 | 示例 / 备注 |
| --- | --- | --- |
| `FRW_API_KEY` | Seedance 2.0 任务提交密钥（必填，原 `.env.example` 示例密钥已移除） | 在 `.env` 或环境变量中设置 |
| `DREAMINA_TASK_BASE_URL` | Seedance 2.0 任务提交与轮询服务地址（必填，原内网地址已脱敏） | 如 `https://<your-task-host>` |
| `DREAMINA_UPLOAD_BASE_URL` | Seedance 2.0 鉴权与图片上传服务地址（未传 `image_url` 时必填，原内网地址已脱敏） | 如 `https://<your-upload-host>` |
| `DREAMINA_BASE_URL`（或节点参数 `base_url`） | 旧版文生/图生视频接口地址（使用旧版节点时必填） | 如 `https://<your-host>` |
| `DREAMINA_REFERER` | 可选请求头 `Referer` | 按需设置，默认为空 |


</details>
