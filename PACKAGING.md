# Packaging & Hardening Summary — `comfyui-dreamina-seedance-offline`

| Field | Value |
| --- | --- |
| Package Name | `comfyui-dreamina-seedance-offline` |
| Version | `1.0.2` |
| PublisherId | `thirdparty` |
| Python Files Modified | `1` / `1` |
| OOM Preflight Call Sites Guarded | `15` |
| HuggingFace Calls Hardened (`local_files_only=True`) | `0` |
| Runtime `pip` Calls Neutralized | `0` |
| `torch.cuda.empty_cache()` Guarded | `0` |
| Public Sanitization | 清理.env.example密钥与内网API域名+4项必填配置缺省明确报错 |
| Non-Runtime Bloat / Venv Files Stripped | `3` |
| Syntax Check (`compile` all `.py`) | **PASS** (`0` compiled) |
| Strict Public Safety Scan (text + binary) | **PASS** (0 internal domains/IPs/secrets) |

## 本轮复核（2026-12-12）

- 执行时校验接口配置，日志省略凭据、签名 URL 和完整响应。
- ZIP 候选版本为 `1.0.2`。此候选包尚缺目标镜像生成的节点清单。完整工作流、GPU 和 OOM 验收等待实测。
