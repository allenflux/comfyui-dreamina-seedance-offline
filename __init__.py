# -*- coding: utf-8 -*-
"""
Dreamina Seedance 2.0 ComfyUI 自定义节点
- 文生视频 / 图生视频
- 兼容 VideoHelperSuite Video Combine
- 图生视频支持 IMAGE 输入（LoadImage 等节点直连）
"""

# [comfyui-offline] 运行前内存预检与离线安全辅助加载
def _load_offline_mem_helper():
    import importlib.util as _iu, os as _os, sys as _sys
    _k = '_comfy_offline_mem_6f0c396a1d'
    _m = _sys.modules.get(_k)
    if _m is None:
        _p = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '.', '_offline_memory.py'))
        _sp = _iu.spec_from_file_location(_k, _p)
        _m = _iu.module_from_spec(_sp)
        _sys.modules[_k] = _m
        _sp.loader.exec_module(_m)
    return _m
_om = _load_offline_mem_helper()

import os
import requests
import time
import folder_paths

import cv2
import torch
import numpy as np

# ====================== 加载 .env 配置 ======================
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    config = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    config[key.strip()] = value.strip().strip('"').strip("'")
    return config


ENV_CONFIG = load_env()
BASE_URL = ENV_CONFIG.get("DREAMINA_BASE_URL", os.environ.get("DREAMINA_BASE_URL", "")).strip().rstrip("/")
GET_TASK_URL = f"{BASE_URL}/api/v1/x0api/gptproto/get_task" if BASE_URL else ""
UPLOAD_URL = f"{BASE_URL}/api/v1/file/upload" if BASE_URL else ""

def _require_dreamina_url(var_name: str, value: str, purpose: str) -> str:
    """脱敏配置缺省校验：未配置必填接口地址时立即抛出明确中文报错。"""
    cleaned = (value or "").strip().rstrip("/")
    if not cleaned:
        raise ValueError(
            f"[comfyui-dreamina-seedance] 缺少必填配置 `{var_name}`（用途：{purpose}，原内网默认地址已脱敏移除）。"
            f"请在节点目录 `.env` 文件或运行环境变量中设置 `{var_name}=https://<your-host>` 后重试。"
        )
    return cleaned

# ====================== 视频工具函数 ======================
def video_to_tensor(video_path):
    cap = cv2.VideoCapture(video_path)
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = frame.astype(np.float32) / 255.0
        frames.append(frame)
    cap.release()
    if len(frames) == 0:
        raise RuntimeError("视频读取失败")
    return torch.from_numpy(np.stack(frames))


def video_to_frames(video_path):
    """读取视频每帧，返回 (frames, fps)"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"无法打开视频: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    fps = float(fps) if fps and fps > 0 else 30.0
    frames = []
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = frame.astype(np.float32) / 255.0
        frames.append(frame)
    cap.release()
    if len(frames) == 0:
        raise RuntimeError("视频读取失败")
    return torch.from_numpy(np.stack(frames)), fps


def image_tensor_to_bgr(image_tensor):
    """将 ComfyUI IMAGE tensor 转为 BGR numpy 图像并保存"""
    # ComfyUI IMAGE tensor: (B, C, H, W) channels-first 格式，值范围 [0, 1] float32
    if image_tensor.dim() == 4:
        image_tensor = image_tensor[0]  # -> (C, H, W)
    # (C, H, W) channels-first → (H, W, C) channels-last
    img_np = image_tensor.cpu().numpy()
    if img_np.shape[0] in (1, 3, 4):
        # channels-first: transpose (C, H, W) → (H, W, C)
        img_np = np.transpose(img_np, (1, 2, 0))
    img_np = (img_np * 255).astype(np.uint8)
    # img_np 现在是 (H, W, C) channels-last
    if img_np.shape[2] == 3:
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    elif img_np.shape[2] == 4:
        img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGBA2BGRA)
    else:
        img_bgr = img_np
    return img_bgr


def load_audio_file(audio_path):
    """
    加载音频文件为 ComfyUI AUDIO 格式 dict。
    返回 {"waveform": Tensor, "sample_rate": int} 或 None（加载失败时）
    优先用 ComfyUI 内置 load()（PyAV 解码），fallback 到 Python wave 标准库。
    """
    if not audio_path or not os.path.exists(audio_path):
        return None
    try:
        # 优先使用 ComfyUI 内置的音频加载（PyAV，支持所有格式）
        from comfy_extras.nodes_audio import load as comfy_load
        waveform, sample_rate = comfy_load(audio_path)
        return {"waveform": waveform.unsqueeze(0), "sample_rate": sample_rate}
    except Exception as e:
        print(f"⚠️ ComfyUI load 失败，fallback: {e}")
        try:
            import wave, torch
            with wave.open(audio_path, "rb") as w:
                channels = w.getnchannels()
                sample_width = w.getsampwidth()
                sample_rate = w.getframerate()
                n_frames = w.getnframes()
                raw = w.readframes(n_frames)
            if sample_width == 1:
                data = np.frombuffer(raw, dtype=np.uint8).astype(np.float32) / 127.5 - 1.0
            elif sample_width == 2:
                data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            elif sample_width == 4:
                data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
            else:
                print(f"⚠️ 不支持的采样宽度: {sample_width}")
                return None
            waveform = torch.from_numpy(data).reshape(1, channels, -1)
            return {"waveform": waveform, "sample_rate": sample_rate}
        except Exception as e2:
            print(f"⚠️ 音频加载失败: {e2}")
            return None


# 递归剥离多层 data
def deep_get_data(obj):
    while isinstance(obj, dict) and "data" in obj:
        obj = obj["data"]
    return obj


def upload_image_file(file_path, base_url):
    """上传本地图片文件，返回 URL"""
    with open(file_path, "rb") as f:
        files = {"file": (os.path.basename(file_path), f, "image/png")}
        _legacy_base = _require_dreamina_url("DREAMINA_BASE_URL", BASE_URL or os.environ.get("DREAMINA_BASE_URL", ""), "旧版图片上传")
        resp = requests.post(f"{_legacy_base}/api/v1/file/upload", data={"category": "image"}, files=files, timeout=30)
    j = resp.json()
    if j.get("success"):
        return j["data"].get("url", "")
    return j.get("data", {}).get("storage_path", "")


# ====================== 公共基类 ======================
class DreaminaSeedanceBase:
    def download_video(self, video_url, task_id, prefix="dreamina"):
        try:
            output_dir = folder_paths.get_output_directory()
            filename = f"{prefix}_{task_id[-8:]}_{int(time.time())}.mp4"
            filepath = os.path.join(output_dir, filename)

            print(f"📥 开始下载视频: {video_url}")
            resp = requests.get(video_url, timeout=60, stream=True)
            resp.raise_for_status()

            with open(filepath, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"✅ 视频已保存至: {filepath}")
            return filepath
        except Exception as e:
            print(f"⚠️ 下载失败: {e}")
            return ""

    def download_audio(self, audio_url, task_id, prefix="dreamina_audio"):
        try:
            output_dir = folder_paths.get_output_directory()
            filename = f"{prefix}_{task_id[-8:]}_{int(time.time())}.wav"
            filepath = os.path.join(output_dir, filename)

            print(f"🎵 开始下载音频: {audio_url}")
            resp = requests.get(audio_url, timeout=60, stream=True)
            resp.raise_for_status()

            with open(filepath, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    f.write(chunk)

            print(f"✅ 音频已保存至: {filepath}")
            return filepath
        except Exception as e:
            print(f"⚠️ 音频下载失败: {e}")
            return ""


# ====================== 文生视频 ======================
class DreaminaSeedanceTextToVideo(DreaminaSeedanceBase):
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "海边少女缓步散步，落日柔光，发丝随风飘动，画面流畅自然，写实画质", "forceInput": True}),
                "base_url": ("STRING", {"default": BASE_URL, "multiline": False}),
                "aspect_ratio": (["16:9", "9:16", "1:1", "4:3", "3:4"], {"default": "16:9"}),
                "duration": ("INT", {"default": 5, "min": 3, "max": 10, "step": 1}),
                "resolution": (["720p", "1080p"], {"default": "480p"}),
                "generate_audio": ("BOOLEAN", {"default": False}),
                "camera_fixed": ("BOOLEAN", {"default": False}),
                "seed": ("INT", {"default": -1, "min": -1, "max": 999999999}),
                "poll_interval": ("FLOAT", {"default": 3.0, "min": 1.0, "max": 10.0, "step": 0.5}),
                "max_wait_time": ("INT", {"default": 600, "min": 60, "max": 1200, "step": 30}),
            },
            "optional": {
                "negative_prompt": ("STRING", {"multiline": True, "default": "模糊、畸形、水印、裸体、画面闪烁、肢体错乱"}),
                "use_env_url": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("IMAGE", "INT", "FLOAT", "STRING", "AUDIO")
    RETURN_NAMES = ("images", "frame_count", "fps", "status", "audio")
    FUNCTION = "generate_video"
    CATEGORY = "Video Generation/Dreamina"
    OUTPUT_NODE = True

    def generate_video(self, prompt, base_url, aspect_ratio, duration, resolution,
                       generate_audio, camera_fixed, seed, poll_interval, max_wait_time,
                       negative_prompt="", use_env_url=True):
        final_base = (BASE_URL or os.environ.get("DREAMINA_BASE_URL", "")).strip().rstrip("/") if use_env_url else (base_url or "").strip().rstrip("/")
        final_base = _require_dreamina_url("DREAMINA_BASE_URL（或关闭 use_env_url 并填写节点参数 base_url）", final_base, "提交文生视频任务")
        submit_url = f"{final_base}/api/v1/x0api/dreamina-seedance-2-0-fast-260128/text-to-video"
        _poll_task_url = f"{final_base}/api/v1/x0api/gptproto/get_task"

        payload = {
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "duration": duration,
            "resolution": resolution,
            "generate_audio": generate_audio,
            "camera_fixed": camera_fixed,
            "seed": seed
        }
        if negative_prompt:
            payload["negative_prompt"] = negative_prompt

        headers = {
            'accept': 'application/json',
            'Content-Type': 'application/json',
            'User-Agent': 'ComfyUI-Dreamina-Seedance/1.0',
        }

        try:
            print(f"🚀 提交 text-to-video 任务")
            response = requests.post(submit_url, headers=headers, json=payload, timeout=60)
            result = response.json()
            inner_data = deep_get_data(result)

            task_id = inner_data.get("id") if isinstance(inner_data, dict) else None
            if not task_id:
                return (
                    _om.guarded_zeros((1, 512, 512, 3)),
                    0,
                    30.0,
                    "提交失败，未获取 task_id",
                    None
                )

            print(f"✅ 任务提交成功！Task ID: {task_id}")

            start_time = time.time()
            finish_status = {"succeeded", "completed", "success", "done", "finished"}

            while True:
                if time.time() - start_time > max_wait_time:
                    return (
                        _om.guarded_zeros((1, 512, 512, 3)),
                        0,
                        30.0,
                        "⏰ 任务超时",
                        None
                    )

                try:
                    status_resp = requests.post(
                        _poll_task_url,
                        params={"task_id": task_id},
                        headers={'accept': 'application/json'},
                        json={},
                        timeout=20
                    )
                    status_data = status_resp.json()
                    task_inner = deep_get_data(status_data)
                    status = str(task_inner.get("status", "")).lower()

                    print(f"⌛ 状态: {status}")

                    if status in finish_status:
                        outputs = task_inner.get("outputs", [])
                        video_url = outputs[0] if outputs else None
                        audio_url_output = ""
                        if video_url:
                            local_path = self.download_video(video_url, task_id, "dreamina_txt2vid")
                            if local_path:
                                # 尝试下载音频（outputs[1] 可能是音频）
                                if generate_audio and len(outputs) > 1:
                                    audio_url_raw = outputs[1]
                                    if audio_url_raw:
                                        audio_local = self.download_audio(audio_url_raw, task_id, "dreamina_txt2vid_audio")
                                        if audio_local:
                                            audio_url_output = audio_local
                                frames, fps = video_to_frames(local_path)
                                return (
                                    frames,
                                    frames.shape[0],
                                    fps,
                                    f"✅ 生成完成 | {local_path}",
                                    audio_url_output
                                )
                        return (
                            _om.guarded_zeros((1, 512, 512, 3)),
                            0,
                            30.0,
                            "❌ 未获取视频地址",
                            None
                        )
                except Exception as e:
                    print(f"查询异常: {e}")
                time.sleep(poll_interval)

        except Exception as e:
            print(f"❌ 错误: {e}")
            return (
                _om.guarded_zeros((1, 512, 512, 3)),
                0,
                30.0,
                f"异常: {str(e)}",
                None
            )


# ====================== 图生视频 ======================
class DreaminaSeedanceImageToVideo(DreaminaSeedanceBase):
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "人物自然舞动，画面流畅", "forceInput": True}),
                "image_url": ("STRING", {"multiline": False, "default": "", "forceInput": True}),
                "aspect_ratio": (["16:9", "9:16", "1:1", "4:3", "3:4"], {"default": "9:16"}),
                "duration": ("INT", {"default": 5, "min": 3, "max": 10, "step": 1}),
                "resolution": (["480p", "720p", "1080p"], {"default": "480p"}),
                "generate_audio": ("BOOLEAN", {"default": False}),
                "camera_fixed": ("BOOLEAN", {"default": False}),
                "seed": ("INT", {"default": -1, "min": -1, "max": 999999999}),
                "poll_interval": ("FLOAT", {"default": 3.0, "min": 1.0, "max": 10.0, "step": 0.5}),
                "max_wait_time": ("INT", {"default": 600, "min": 60, "max": 1200, "step": 30}),
            },
            "optional": {
                "audio_url": ("AUDIO",),
                "negative_prompt": ("STRING", {"multiline": True, "default": "畸形、闪烁、多余肢体、低俗"}),
                "use_env_url": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("IMAGE", "INT", "FLOAT", "STRING", "AUDIO")
    RETURN_NAMES = ("images", "frame_count", "fps", "status", "audio")
    FUNCTION = "generate_video"
    CATEGORY = "Video Generation/Dreamina"
    OUTPUT_NODE = True

    def generate_video(self, prompt, image_url, aspect_ratio, duration, resolution,
                       generate_audio, camera_fixed, seed, poll_interval, max_wait_time,
                       negative_prompt="", audio_url=None, use_env_url=True):

        final_base = _require_dreamina_url("DREAMINA_BASE_URL", BASE_URL or os.environ.get("DREAMINA_BASE_URL", ""), "提交图生视频任务")
        _poll_task_url = f"{final_base}/api/v1/x0api/gptproto/get_task"

        if not image_url or not str(image_url).strip():
            return (
                _om.guarded_zeros((1, 512, 512, 3)),
                0,
                30.0,
                "❌ 必须提供 image_url（图片直链）",
                None
            )

        image_input = str(image_url).strip()
        print(f"🖼️ image_url: {image_input[:100]}")

        if audio_url:
            print(f"🎵 audio_url 已连接: {str(audio_url)[:100]}（当前版本暂不使用）")

        submit_url = f"{final_base}/api/v1/x0api/dreamina-seedance-2-0-fast-260128/img-to-video"

        payload = {
            "prompt": prompt,
            "images": [image_input],
            "aspect_ratio": aspect_ratio,
            "duration": duration,
            "resolution": resolution,
            "generate_audio": generate_audio,
            "camera_fixed": camera_fixed,
            "seed": seed,
            "is_upload_media": "true"
        }
        if negative_prompt:
            payload["negative_prompt"] = negative_prompt

        headers = {
            'accept': 'application/json',
            'Content-Type': 'application/json',
            'User-Agent': 'ComfyUI-Dreamina-Seedance/1.0',
        }

        try:
            print(f"🚀 提交 img-to-video 任务 | image_url: {image_input[:100]}...")
            response = requests.post(submit_url, headers=headers, json=payload, timeout=60)
            result = response.json()
            inner_data = deep_get_data(result)

            task_id = inner_data.get("id") if isinstance(inner_data, dict) else None
            if not task_id:
                return (
                    _om.guarded_zeros((1, 512, 512, 3)),
                    0,
                    30.0,
                    "提交失败，未获取 task_id",
                    None
                )

            print(f"✅ 任务提交成功！Task ID: {task_id}")

            start_time = time.time()
            finish_status = {"succeeded", "completed", "success", "done", "finished"}

            while True:
                if time.time() - start_time > max_wait_time:
                    return (
                        _om.guarded_zeros((1, 512, 512, 3)),
                        0,
                        30.0,
                        "⏰ 任务超时",
                        None
                    )

                try:
                    status_resp = requests.post(
                        _poll_task_url,
                        params={"task_id": task_id},
                        headers={'accept': 'application/json'},
                        json={},
                        timeout=20
                    )
                    status_data = status_resp.json()
                    task_inner = deep_get_data(status_data)
                    status = str(task_inner.get("status", "")).lower()

                    print(f"⌛ 状态: {status}")

                    if status in finish_status:
                        outputs = task_inner.get("outputs", [])
                        video_url = outputs[0] if outputs else None
                        audio_url_output = ""
                        if video_url:
                            local_path = self.download_video(video_url, task_id, "dreamina_img2vid")
                            if local_path:
                                # 尝试下载音频（outputs[1] 可能是音频）
                                if generate_audio and len(outputs) > 1:
                                    audio_url_raw = outputs[1]
                                    if audio_url_raw:
                                        audio_local = self.download_audio(audio_url_raw, task_id, "dreamina_img2vid_audio")
                                        if audio_local:
                                            audio_url_output = audio_local
                                frames, fps = video_to_frames(local_path)
                                return (
                                    frames,
                                    frames.shape[0],
                                    fps,
                                    f"✅ 生成完成 | {local_path}",
                                    audio_url_output
                                )
                        return (
                            _om.guarded_zeros((1, 512, 512, 3)),
                            0,
                            30.0,
                            "❌ 未获取视频地址",
                            None
                        )
                except Exception as e:
                    print(f"查询异常: {e}")
                time.sleep(poll_interval)

        except Exception as e:
            print(f"❌ 图生视频错误: {e}")
            return (
                _om.guarded_zeros((1, 512, 512, 3)),
                0,
                30.0,
                f"异常: {str(e)}",
                None
            )


# ====================== 节点注册 ======================
NODE_CLASS_MAPPINGS = {
    "DreaminaSeedanceTextToVideo": DreaminaSeedanceTextToVideo,
    "DreaminaSeedanceImageToVideo": DreaminaSeedanceImageToVideo
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "DreaminaSeedanceTextToVideo": "🌊 Dreamina Seedance 2.0 (文生视频)",
    "DreaminaSeedanceImageToVideo": "🌊 Dreamina Seedance 2.0 (图生视频)"
}

WEB_DIRECTORY = "web"

print("🌊 Dreamina Seedance 节点加载成功！")

# ====================== Seedance 2.0 图生视频 (FRW 新接口) ======================
class DreaminaSeedance20ImageToVideo(DreaminaSeedanceBase):
    """
    Seedance 2.0 图生视频节点 (FRW 新接口)
    - 任务提交: <DREAMINA_TASK_BASE_URL>/api/frwapi/v1/tasks
    - 图片上传: <DREAMINA_UPLOAD_BASE_URL>/api/files/upload
    - Token 自动从 .env 获取，401 时自动刷新
    - 支持 IMAGE tensor 输入（自动上传）或 image_url 直传
    """

    UPLOAD_BASE_URL = ENV_CONFIG.get("DREAMINA_UPLOAD_BASE_URL", os.environ.get("DREAMINA_UPLOAD_BASE_URL", "")).strip().rstrip("/")
    UPLOAD_URL = f"{UPLOAD_BASE_URL}/api/files/upload" if UPLOAD_BASE_URL else ""
    AUTH_TOKEN_URL = f"{UPLOAD_BASE_URL}/api/auth/api-key/token" if UPLOAD_BASE_URL else ""

    # .env 中的 key
    ENV_API_KEY = "FRW_API_KEY"
    ENV_TOKEN = "FRW_TOKEN"
    ENV_USER_ID = "FRW_USER_ID"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),  # IMAGE 输入，自动上传获取 URL
                "prompt": ("STRING", {"default": "", "multiline": True, "placeholder": "描述视频内容..."}),
                "aspect_ratio": (["1:1", "16:9", "9:16", "3:4", "4:3"], {"default": "1:1"}),
                "resolution": (["480p", "720p"], {"default": "480p"}),
                "duration": ("INT", {"default": 5, "min": 4, "max": 15, "step": 1}),
                "seed": ("INT", {"default": -1, "min": -1, "max": 2147483647}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "camera_fixed": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "image_url": ("STRING", {"default": "", "multiline": False, "placeholder": "公网图片直链（可选，优先于 IMAGE 输入）"}),
                "negative_prompt": ("STRING", {"default": "", "multiline": True}),
            },
            "hidden": {
                "template_id": ("STRING", {"default": "3469316249878532098"}),
                "max_wait_time": ("INT", {"default": 600}),
                "poll_interval": ("INT", {"default": 5}),
            }
        }

    RETURN_TYPES = ("IMAGE", "INT", "FLOAT", "STRING", "AUDIO")
    RETURN_NAMES = ("frames", "frame_count", "fps", "status_message", "audio")
    FUNCTION = "generate"
    CATEGORY = "dreamina/seedance"
    OUTPUT_NODE = True

    def __init__(self):
        self.base_url = ENV_CONFIG.get("DREAMINA_TASK_BASE_URL", os.environ.get("DREAMINA_TASK_BASE_URL", "")).strip().rstrip("/")
        self._token_cache = {}  # instance-level token 缓存

    def _get_env(self, key, default=""):
        """从 .env 文件读取配置（进程内优先读文件，保证写入后立即可读）"""
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        if k.strip() == key:
                            return v.strip().strip('"').strip("'")
        return os.environ.get(key, default)

    def _save_to_env(self, key, value):
        """保存配置到 .env（追加或替换）"""
        env_path = os.path.join(os.path.dirname(__file__), ".env")
        lines = []
        updated = False
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#") and "=" in stripped:
                        k = stripped.split("=", 1)[0].strip()
                        if k == key:
                            lines.append(f'{key}="{value}"\n')
                            updated = True
                            continue
                    lines.append(line)
        if not updated:
            lines.append(f'{key}="{value}"\n')
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        # 同步更新 os.environ，同进程内后续读取可见
        os.environ[key] = value

    def extract_audio_from_video(self, video_path, task_id, prefix="seedance20_audio"):
        """
        从 MP4 中提取音频轨，返回 ComfyUI AUDIO dict。
        ComfyUI AUDIO 类型 = {"waveform": Tensor, "sample_rate": int}
        依赖 ffmpeg + torchaudio，找不到时静默返回 None。
        """
        try:
            import shutil, os
            # 常见路径 + shutil.which 兜底
            known_paths = ["/opt/homebrew/bin", "/usr/local/bin", "/usr/bin"]
            search_path = os.environ.get("PATH", "")
            extra_dirs = [p for p in known_paths if p not in search_path]
            ffprobe_bin = shutil.which("ffprobe") or next(
                (os.path.join(d, "ffprobe") for d in extra_dirs if os.path.exists(os.path.join(d, "ffprobe"))), None
            )
            ffmpeg_bin = shutil.which("ffmpeg") or next(
                (os.path.join(d, "ffmpeg") for d in extra_dirs if os.path.exists(os.path.join(d, "ffmpeg"))), None
            )
            if not ffprobe_bin or not ffmpeg_bin:
                print("⚠️ ffmpeg/ffprobe 未安装，跳过音频提取")
                return None

            output_dir = folder_paths.get_output_directory()
            filename = f"{prefix}_{task_id[-8:]}_{int(time.time())}.wav"
            wav_path = os.path.join(output_dir, filename)

            print(f"🎵 检测视频音轨并提取: {video_path}")
            import subprocess, json as _json
            probe = subprocess.run(
                [ffprobe_bin, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name",
                 "-of", "json", video_path],
                capture_output=True, text=True, timeout=15
            )
            streams = []
            try:
                data = _json.loads(probe.stdout)
                streams = data.get("streams", [])
            except Exception:
                pass

            if not streams:
                print("⚠️ 视频无内嵌音轨，跳过音频提取")
                return None

            print(f"🎵 检测到 {len(streams)} 条音轨，开始提取...")
            subprocess.run(
                [ffmpeg_bin, "-y", "-i", video_path, "-vn", "-acodec", "pcm_s16le",
                 "-ar", "44100", "-ac", "2", wav_path],
                capture_output=True, text=True, timeout=60
            )
            if os.path.exists(wav_path) and os.path.getsize(wav_path) > 0:
                print(f"✅ 音频已提取: {wav_path}")
                return load_audio_file(wav_path)
            else:
                print("⚠️ 音频提取失败（文件为空）")
                return None
        except Exception as e:
            print(f"⚠️ 音频提取异常: {e}")
            return None

    def _fetch_token(self, api_key):
        """从 auth 接口获取新 token"""
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        session = requests.Session()
        session.mount("https://", HTTPAdapter(max_retries=Retry(total=3, backoff_factor=0.5)))

        resp = session.post(
            f"{_require_dreamina_url('DREAMINA_UPLOAD_BASE_URL', self._get_env('DREAMINA_UPLOAD_BASE_URL', self.UPLOAD_BASE_URL), '鉴权换取 Token')}/api/auth/api-key/token",
            json={"apiKey": api_key},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        result = resp.json()
        if result.get("success"):
            data = result["data"]
            return data.get("accessToken", ""), data.get("user", {}).get("id", "")
        raise Exception(f"获取 Token 失败: {result.get('error', {}).get('message', result)}")

    def _ensure_token(self, api_key):
        """
        获取有效的 access_token 和 user_id：
        1. 优先从 .env 缓存读取
        2. 检查 token 是否过期（简单比对 exp 时间戳）
        3. 过期或不存在则自动从 auth 接口刷新并保存 .env
        """
        cached = self._token_cache
        if cached.get("token") and cached.get("exp", 0) > time.time() + 60:
            return cached["token"], cached["user_id"]

        token = self._get_env(self.ENV_TOKEN)
        user_id = self._get_env(self.ENV_USER_ID)

        # 尝试从 token 解析 exp（不依赖 jwt 库）
        exp = 0
        if token:
            parts = token.split(".")
            if len(parts) >= 2:
                import base64
                try:
                    payload_b64 = parts[1] + "=" * (4 - len(parts[1]) % 4)
                    payload_json = base64.urlsafe_b64decode(payload_b64)
                    import json as _json
                    payload = _json.loads(payload_json)
                    exp = payload.get("exp", 0)
                except Exception:
                    pass

        if not token or not exp or exp < time.time() + 60:
            print(f"🔑 Token 不存在或即将过期，自动刷新...")
            token, user_id = self._fetch_token(api_key)
            self._save_to_env(self.ENV_TOKEN, token)
            self._save_to_env(self.ENV_USER_ID, user_id)
            print(f"✅ Token 已刷新并保存到 .env | user_id={user_id}")

        # 解析 exp
        exp = 0
        parts = token.split(".")
        if len(parts) >= 2:
            import base64
            try:
                payload_b64 = parts[1] + "=" * (4 - len(parts[1]) % 4)
                payload = base64.urlsafe_b64decode(payload_b64)
                import json as _json
                exp = _json.loads(payload).get("exp", 0)
            except Exception:
                pass

        self._token_cache = {"token": token, "user_id": user_id, "exp": exp}
        return token, user_id

    def _image_cache_path(self):
        """图片 URL 缓存文件路径（hash→URL 映射）"""
        return os.path.join(os.path.dirname(__file__), ".image_cache.json")

    def _load_image_cache(self):
        """加载图片 URL 缓存"""
        cache_path = self._image_cache_path()
        if os.path.exists(cache_path):
            try:
                import json
                with open(cache_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _save_image_cache(self, cache):
        """保存图片 URL 缓存"""
        try:
            import json
            with open(self._image_cache_path(), "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False)
        except Exception as e:
            print(f"⚠️ 图片缓存保存失败: {e}")

    def upload_image(self, image_tensor, access_token, user_id):
        """将 IMAGE tensor 上传至 DREAMINA_UPLOAD_BASE_URL，返回图片 URL"""
        import tempfile, hashlib
        access_token = str(access_token).strip()
        user_id = str(user_id).strip()

        # 计算图片内容 hash
        img_bgr = image_tensor_to_bgr(image_tensor)
        img_bytes = cv2.imencode(".png", img_bgr)[1].tobytes()
        img_hash = hashlib.sha256(img_bytes).hexdigest()[:16]

        # 检查缓存
        cache = self._load_image_cache()
        if img_hash in cache:
            cached_url = cache[img_hash]
            print(f"🖼️ 图片已在缓存中，跳过上传: {cached_url[:80]}...")
            return cached_url

        print(f"📤 上传图片 | hash={img_hash} | token长度={len(access_token)} | user_id={user_id[:20]}...")

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            temp_path = tmp.name
            cv2.imwrite(temp_path, img_bgr)

        headers = {
            "Authorization": f"Bearer {access_token}",
            "X-User-ID": user_id,
            "Referer": self._get_env("DREAMINA_REFERER", ""),
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
        }

        for attempt in range(4):
            if attempt > 0:
                import random
                wait = (2 ** attempt) + random.uniform(0, 1)
                print(f"   上传重试 {attempt}/3，等待 {wait:.1f}s...")
                time.sleep(wait)

            try:
                with open(temp_path, "rb") as f:
                    files = {"file": ("upload.png", f, "image/png")}
                    _up_base = _require_dreamina_url("DREAMINA_UPLOAD_BASE_URL", self._get_env("DREAMINA_UPLOAD_BASE_URL", self.UPLOAD_BASE_URL), "图片上传")
                    resp = requests.post(f"{_up_base}/api/files/upload", headers=headers, data={"category": "image"}, files=files, timeout=30)
                result = resp.json()
                if result.get("success"):
                    file_url = result.get("data", {}).get("fileURL", "")
                    print(f"✅ 图片上传成功: {file_url[:100]}")
                    # 写入缓存
                    cache = self._load_image_cache()
                    cache[img_hash] = file_url
                    self._save_image_cache(cache)
                    return file_url
                # 401 刷新 token 后重试
                if result.get("error", {}).get("code") == 401:
                    print(f"⚠️ Token 过期，刷新中...")
                    _, new_user_id = self._ensure_token(self._get_env(self.ENV_API_KEY))
                    new_token = self._token_cache["token"]
                    headers["Authorization"] = f"Bearer {new_token}"
                    headers["X-User-ID"] = str(new_user_id)
                    continue
                print(f"⚠️ 上传失败: {result}")
                return ""
            except Exception as e:
                err_str = str(e)
                is_ssl = any(x in err_str for x in ["SSL", "EOF", "connection", "timeout"])
                if is_ssl:
                    print(f"   ⚠️ 上传 SSL/网络异常: {e}")
                else:
                    print(f"⚠️ 图片上传异常: {e}")
                continue

        return ""

    def generate(
        self,
        image,
        prompt,
        aspect_ratio,
        resolution,
        duration,
        seed,
        generate_audio,
        camera_fixed,
        image_url="",
        negative_prompt="",
        template_id="3469316249878532098",
        max_wait_time=600,
        poll_interval=5,
    ):
        # 优先使用 image_url，其次上传 IMAGE tensor
        if image_url and str(image_url).strip():
            image_url = str(image_url).strip()
            print(f"🖼️ 使用 image_url: {image_url[:100]}")
        else:
            if isinstance(image, torch.Tensor):
                image_tensor = image[0] if image.dim() == 4 else image
            else:
                image_tensor = image

            print(f"📤 正在上传图片...")
            api_key = self._get_env(self.ENV_API_KEY)
            if not api_key or not str(api_key).strip() or str(api_key).strip() == "your_api_key_here":
                raise ValueError(
                    "[comfyui-dreamina-seedance] 缺少必填配置 `FRW_API_KEY`（用途：换取上传 Token，原示例密钥已脱敏移除）。"
                    "请在节点目录 `.env` 文件或运行环境变量中设置 `FRW_API_KEY=<your-real-key>` 后重试。"
                )
            access_token, user_id = self._ensure_token(api_key)
            image_url = self.upload_image(image_tensor, access_token, user_id)
            if not image_url:
                return (
                    _om.guarded_zeros((1, 512, 512, 3)),
                    0,
                    30.0,
                    "❌ 图片上传失败",
                    None
                )

        # 提交任务
        _task_base = _require_dreamina_url("DREAMINA_TASK_BASE_URL", self._get_env("DREAMINA_TASK_BASE_URL", self.base_url), "提交与轮询 Seedance 2.0 任务")
        self.base_url = _task_base
        submit_url = f"{self.base_url}/api/frwapi/v1/tasks"
        payload = {
            "templateId": template_id,
            "clientUserId": "comfyui_seedance",
            "parameters": {
                "prompt": prompt or "视频生成",
                "model": "seedance2.0",
                "imageUrl": image_url,
                "aspectRatio": aspect_ratio,
                "resolution": resolution,
                "duration": str(duration),
                "seed": str(seed),
                "extra": {
                    "generate_audio": generate_audio,
                    "camera_fixed": camera_fixed
                }
            }
        }
        if negative_prompt:
            payload["parameters"]["negativePrompt"] = negative_prompt

        # api_key 仅从 .env 读取（节点已隐藏 UI 输入框）
        api_key = self._get_env(self.ENV_API_KEY)
        if not api_key or not str(api_key).strip() or str(api_key).strip() == "your_api_key_here":
            raise ValueError(
                "[comfyui-dreamina-seedance] 缺少必填配置 `FRW_API_KEY`（原示例密钥已脱敏移除）。"
                "请在节点目录 `.env` 文件或运行环境变量中设置 `FRW_API_KEY=<your-real-key>` 后重试。"
            )
        api_key = str(api_key).strip()
        print(f"🔑 任务提交 api_key: {api_key[:10]}... (长度={len(api_key)})")

        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "X-Api-Key": api_key,
        }
        # 打印完整 curl 命令方便调试
        import json as _json
        _payload_str = _json.dumps(payload, ensure_ascii=False)
        print(f"🔍 curl '{submit_url}' \\")
        for _k, _v in headers.items():
            print(f"  -H '{_k}: {_v}' \\")
        print(f"  --data-raw '{_payload_str}'")

        try:
            print(f"🚀 提交 Seedance 2.0 任务 | image_url: {image_url[:80]}...")
            result = None
            for attempt in range(4):
                if attempt > 0:
                    import random
                    wait = (2 ** attempt) + random.uniform(0, 1)
                    print(f"   重试 {attempt}/3，等待 {wait:.1f}s...")
                    time.sleep(wait)
                try:
                    resp = requests.post(submit_url, headers=headers, json=payload, timeout=60)
                    if resp.status_code in (200, 201):
                        result = resp.json()
                        print(f"📋 提交响应(attempt {attempt+1}): {result}")
                        break
                    elif resp.status_code in (502, 503, 504):
                        print(f"   ⚠️ HTTP {resp.status_code}，准备重试...")
                        continue
                    else:
                        result = resp.json()
                        print(f"📋 提交响应(attempt {attempt+1}): {result}")
                        break
                except Exception as e:
                    # SSL EOF / 连接错误也需要重试
                    err_str = str(e)
                    is_ssl_err = any(x in err_str for x in ["SSL", "EOF", "connection", "timeout"])
                    if is_ssl_err:
                        print(f"   ⚠️ SSL/网络异常: {e}, 重试...")
                    else:
                        print(f"   请求异常: {e}")
                    continue
            if result is None or result.get("success") is not True:
                msg = result.get("error", {}).get("message", "") if result else "网络异常"
                return (_om.guarded_zeros((1, 512, 512, 3)), 0, 30.0, f"❌ 任务提交失败（服务端 502，需稍后重试）: {msg}", None)

            task_id = result.get("data", {}).get("taskId") or result.get("taskId")
            if not task_id:
                return (
                    _om.guarded_zeros((1, 512, 512, 3)),
                    0,
                    30.0,
                    f"❌ 提交失败: {result.get('message', '未知错误')}",
                    None
                )

            print(f"✅ 任务提交成功！Task ID: {task_id}")

            # 轮询任务状态
            status_url = f"{self.base_url}/api/frwapi/v1/tasks/{task_id}"
            start_time = time.time()
            finish_status = {"succeeded", "completed", "success", "done", "finished"}

            while True:
                if time.time() - start_time > max_wait_time:
                    return (
                        _om.guarded_zeros((1, 512, 512, 3)),
                        0,
                        30.0,
                        "⏰ 任务超时",
                        None
                    )

                try:
                    import random
                    _wait = 1 + random.uniform(0, 0.5)
                    try:
                        status_resp = requests.get(status_url, headers=headers, timeout=20)
                    except Exception as e:
                        print(f"   网络异常: {e}, 等待{_wait:.1f}s后重试...")
                        time.sleep(_wait)
                        status_resp = requests.get(status_url, headers=headers, timeout=20)
                    status_data = status_resp.json()
                    status_info = status_data.get("data", {}) or status_data
                    status = str(status_info.get("status", "")).lower()
                    print(f"⌛ 状态解析: status='{status}' | status_info keys={list(status_info.keys())} | raw={status_data}")

                    if status in finish_status:
                        # 优先从 results 数组取（FRW 新接口），再从 outputs 取
                        results = status_info.get("results", [])
                        if results and isinstance(results, list):
                            video_url = results[0].get("url") if isinstance(results[0], dict) else None
                            mime = results[0].get("mimeType", "") if isinstance(results[0], dict) else ""
                            audio_url = results[1].get("url") if len(results) > 1 and isinstance(results[1], dict) else None
                            print(f"   从 results 取到 video_url: {video_url}")
                        else:
                            outputs = status_info.get("outputs", {})
                            video_url = outputs.get("videoUrl") or outputs.get("url")
                            audio_url = outputs.get("audioUrl")
                            print(f"   从 outputs 取到 video_url: {video_url}")
                        audio_local = ""

                        if video_url:
                            local_path = self.download_video(video_url, task_id, "seedance20_img2vid")
                            if local_path:
                                audio_output = None
                                if generate_audio:
                                    audio_file = ""
                                    if audio_url:
                                        audio_file = self.download_audio(audio_url, task_id, "seedance20_audio")
                                    if not audio_file:
                                        audio_output = self.extract_audio_from_video(local_path, task_id)
                                    elif audio_file:
                                        audio_output = load_audio_file(audio_file)
                                frames, fps = video_to_frames(local_path)
                                return (
                                    frames,
                                    frames.shape[0],
                                    fps,
                                    f"✅ 生成完成 | {local_path}",
                                    audio_output
                                )
                        if not video_url:
                            print(f"⚠️ status={status} 但未找到视频 URL")
                        return (
                            _om.guarded_zeros((1, 512, 512, 3)),
                            0,
                            30.0,
                            f"❌ 未获取视频: status={status}",
                            None
                        )
                except Exception as e:
                    print(f"查询异常: {e}")

                time.sleep(poll_interval)

        except Exception as e:
            print(f"❌ Seedance 2.0 错误: {e}")
            return (
                _om.guarded_zeros((1, 512, 512, 3)),
                0,
                30.0,
                f"异常: {str(e)}",
                None
            )





# 更新节点映射
NODE_CLASS_MAPPINGS["DreaminaSeedance20ImageToVideo"] = DreaminaSeedance20ImageToVideo
NODE_DISPLAY_NAME_MAPPINGS["DreaminaSeedance20ImageToVideo"] = "🌊 Seedance 2.0 (FRW图生视频)"

print("🌊 Seedance 2.0 (FRW新接口) 节点加载成功！")
