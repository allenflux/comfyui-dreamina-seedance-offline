# Packaging & Hardening Summary — `comfyui-dreamina-seedance-offline`

| Field | Value |
| --- | --- |
| Package Name | `comfyui-dreamina-seedance-offline` |
| Version | `1.0.1` |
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
