# Dreamina Seedance

[简体中文](README.md) · English

## About

Submit text or image prompts to an online Dreamina endpoint and retrieve video frames, frame rate and audio.

**Features**

- Start with text, an image URL or an image from the canvas
- Choose 720p or 1080p and lock the camera for text-to-video jobs
- Access frames, frame count, frame rate, status and audio separately

<details>
<summary>Supported options for common parameters</summary>

- [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2) · `aspect_ratio`  
  `16:9` · `9:16` · `1:1` · `4:3` · `3:4`
- [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2) · `resolution`  
  `720p` · `1080p`

</details>

<a name="catalog"></a>

[Browse all 3 nodes and wiring diagrams](#ports)

## Examples

<details>
<summary>Generate a video from a text prompt</summary>

Nodes · [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2)

![Generate a video from a text prompt (Chinese diagram)](docs-cn/art/workflow.svg)

![🌊 Dreamina Seedance 2.0 (文生视频) wiring diagram](docs-cn/art/node-002.svg)

</details>

## ComfyUI workflow

Start with [🌊 Dreamina Seedance 2.0 (文生视频)](#node-2).

1. Set the text-to-video endpoint.
2. Describe the scene.
3. Set the duration and submit.
4. Retrieve frames and frame rate.

For text-to-video, enable `use_env_url` to read `DREAMINA_BASE_URL` or disable it and enter `base_url`. `DreaminaSeedanceImageToVideo` reads `DREAMINA_BASE_URL`. The 2.0 image-to-video node needs `DREAMINA_TASK_BASE_URL` and `FRW_API_KEY`. Set `DREAMINA_UPLOAD_BASE_URL` to upload local images.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-dreamina-seedance-offline@1.0.6 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `🌊 Dreamina Seedance 2.0 (文生视频)`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

<a name="ports"></a>

## Parameters and wiring

<a name="node-1"></a>

<details>
<summary>🌊 Dreamina Seedance 2.0 (图生视频)</summary>

Workflow ID `DreaminaSeedanceImageToVideo` · Menu `Video Generation/Dreamina`

![🌊 Dreamina Seedance 2.0 (图生视频) · wiring diagram](docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `prompt` | `STRING` | Connected input |
| Required | `image_url` | `STRING` | Connected input |
| Required | `aspect_ratio` | `COMBO` | Dropdown |
| Required | `duration` | `INT` | 3 to 10 |
| Required | `resolution` | `COMBO` | Dropdown |
| Required | `generate_audio` | `BOOLEAN` | Boolean |
| Required | `camera_fixed` | `BOOLEAN` | Boolean |
| Required | `seed` | `INT` | Integer |
| Required | `poll_interval` | `FLOAT` | 1.0 to 10.0 |
| Required | `max_wait_time` | `INT` | 60 to 1200 |
| Optional | `audio_url` | `AUDIO` | Audio |
| Optional | `negative_prompt` | `STRING` | Text |
| Optional | `use_env_url` | `BOOLEAN` | Boolean |
| Output 1 | `images` | `IMAGE` | Image batch |
| Output 2 | `frame_count` | `INT` | Integer |
| Output 3 | `fps` | `FLOAT` | Float |
| Output 4 | `status` | `STRING` | Text |
| Output 5 | `audio` | `AUDIO` | Audio |

This node can serve as a workflow output.

</details>

<a name="node-2"></a>

<details>
<summary>🌊 Dreamina Seedance 2.0 (文生视频)</summary>

Workflow ID `DreaminaSeedanceTextToVideo` · Menu `Video Generation/Dreamina`

![🌊 Dreamina Seedance 2.0 (文生视频) · wiring diagram](docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `prompt` | `STRING` | Connected input |
| Required | `base_url` | `STRING` | Text |
| Required | `aspect_ratio` | `COMBO` | Dropdown |
| Required | `duration` | `INT` | 3 to 10 |
| Required | `resolution` | `COMBO` | Dropdown |
| Required | `generate_audio` | `BOOLEAN` | Boolean |
| Required | `camera_fixed` | `BOOLEAN` | Boolean |
| Required | `seed` | `INT` | Integer |
| Required | `poll_interval` | `FLOAT` | 1.0 to 10.0 |
| Required | `max_wait_time` | `INT` | 60 to 1200 |
| Optional | `negative_prompt` | `STRING` | Text |
| Optional | `use_env_url` | `BOOLEAN` | Boolean |
| Output 1 | `images` | `IMAGE` | Image batch |
| Output 2 | `frame_count` | `INT` | Integer |
| Output 3 | `fps` | `FLOAT` | Float |
| Output 4 | `status` | `STRING` | Text |
| Output 5 | `audio` | `AUDIO` | Audio |

This node can serve as a workflow output.

</details>

<a name="node-3"></a>

<details>
<summary>🌊 Seedance 2.0 (FRW图生视频)</summary>

Workflow ID `DreaminaSeedance20ImageToVideo` · Menu `dreamina/seedance`

![🌊 Seedance 2.0 (FRW图生视频) · wiring diagram](docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `image` | `IMAGE` | Image batch |
| Required | `prompt` | `STRING` | Text |
| Required | `aspect_ratio` | `COMBO` | Dropdown |
| Required | `resolution` | `COMBO` | Dropdown |
| Required | `duration` | `INT` | 4 to 15 |
| Required | `seed` | `INT` | Integer |
| Required | `generate_audio` | `BOOLEAN` | Boolean |
| Required | `camera_fixed` | `BOOLEAN` | Boolean |
| Optional | `image_url` | `STRING` | Text |
| Optional | `negative_prompt` | `STRING` | Text |
| Output 1 | `frames` | `IMAGE` | Image batch |
| Output 2 | `frame_count` | `INT` | Integer |
| Output 3 | `fps` | `FLOAT` | Float |
| Output 4 | `status_message` | `STRING` | Text |
| Output 5 | `audio` | `AUDIO` | Audio |

This node can serve as a workflow output.

</details>

---

[Packaging](PACKAGING.md) · [Original documentation](README.md#original)
