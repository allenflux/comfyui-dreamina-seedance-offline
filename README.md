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
