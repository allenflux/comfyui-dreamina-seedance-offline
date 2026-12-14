# Dreamina · Seedance

通过 Dreamina 服务提交文生视频或图生视频任务。文生视频在 `base_url` 填写服务地址。图生视频可按入口选择图片链接或直接接入 `IMAGE`，生成后可取出帧序列、帧率和音频。

[节点索引](#catalog)　·　[打包说明](PACKAGING.md)　·　[原版说明](#original)

## 使用示例

```mermaid
flowchart LR
    A["设置文生视频服务地址"] --> B["输入场景描述"] --> C["指定时长并提交"] --> D["获取视频帧与帧率"]
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style C fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style D fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

## 安装与定位

接口参考版本 **1.0.6**　·　**3** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

在已配置对应 Registry 的 ComfyUI 环境中，使用以下命令安装指定版本。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install comfyui-dreamina-seedance-offline@1.0.6 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **🌊 Dreamina Seedance 2.0 (图生视频)**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。蓝色表示必填项，橙色表示可选项，绿色表示输出。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [🌊 Dreamina Seedance 2.0 (图生视频)](#node-1) | `DreaminaSeedanceImageToVideo` | 10 / 3 | `IMAGE` · `INT` · `FLOAT` … |
| [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2) | `DreaminaSeedanceTextToVideo` | 10 / 2 | `IMAGE` · `INT` · `FLOAT` … |
| [🌊 Seedance 2.0 (FRW图生视频)](#node-3) | `DreaminaSeedance20ImageToVideo` | 8 / 2 | `IMAGE` · `INT` · `FLOAT` … |

<a name="node-1"></a>

### 🌊 Dreamina Seedance 2.0 (图生视频)

工作流标识 `DreaminaSeedanceImageToVideo`　·　菜单 `Video Generation/Dreamina`

```mermaid
flowchart LR
    N["Dreamina Seedance 2.0 (图生视频)"]
    A["prompt · STRING<br/>image_url · STRING<br/>aspect_ratio · COMBO<br/>duration · INT<br/>另有 6 项"] -->|必填| N
    B["audio_url · AUDIO<br/>negative_prompt · STRING<br/>use_env_url · BOOLEAN"] -->|可选| N
    N -->|输出| Z["images · IMAGE<br/>frame_count · INT<br/>fps · FLOAT<br/>status · STRING<br/>另有 1 项"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#fef3c7,stroke:#d97706,color:#78350f
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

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

<a name="node-2"></a>

### 🌊 Dreamina Seedance 2.0 (文生视频)

工作流标识 `DreaminaSeedanceTextToVideo`　·　菜单 `Video Generation/Dreamina`

```mermaid
flowchart LR
    N["Dreamina Seedance 2.0 (文生视频)"]
    A["prompt · STRING<br/>base_url · STRING<br/>aspect_ratio · COMBO<br/>duration · INT<br/>另有 6 项"] -->|必填| N
    B["negative_prompt · STRING<br/>use_env_url · BOOLEAN"] -->|可选| N
    N -->|输出| Z["images · IMAGE<br/>frame_count · INT<br/>fps · FLOAT<br/>status · STRING<br/>另有 1 项"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#fef3c7,stroke:#d97706,color:#78350f
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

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

<a name="node-3"></a>

### 🌊 Seedance 2.0 (FRW图生视频)

工作流标识 `DreaminaSeedance20ImageToVideo`　·　菜单 `dreamina/seedance`

```mermaid
flowchart LR
    N["Seedance 2.0 (FRW图生视频)"]
    A["image · IMAGE<br/>prompt · STRING<br/>aspect_ratio · COMBO<br/>resolution · COMBO<br/>另有 4 项"] -->|必填| N
    B["image_url · STRING<br/>negative_prompt · STRING"] -->|可选| N
    N -->|输出| Z["frames · IMAGE<br/>frame_count · INT<br/>fps · FLOAT<br/>status_message · STRING<br/>另有 1 项"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#fef3c7,stroke:#d97706,color:#78350f
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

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

<a name="original"></a>

## 原版说明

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
