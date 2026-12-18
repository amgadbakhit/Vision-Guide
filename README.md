# Vision Guide

**AI-powered visual assistance for scene understanding and spoken guidance.**

Vision Guide is a computer vision graduation project that combines object detection, monocular depth estimation, object tracking and scene reasoning in an interactive Streamlit application. It analyzes images, videos and live camera frames and presents annotated visual results alongside concise scene descriptions in Arabic or English.

> **Research prototype:** Vision Guide is not a certified mobility aid or a substitute for a white cane, guide dog or human assistance. Relative depth estimates cannot determine a safe route or guarantee safe road crossing.

## Contents

- [Features](#features)
- [System architecture](#system-architecture)
- [Models](#models)
- [Getting started](#getting-started)
- [Using the application](#using-the-application)
- [Evaluation](#evaluation)
- [Project structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Contributing](#contributing)

## Features

| Feature | Description |
| --- | --- |
| Image analysis | Upload an image, identify objects and inspect annotated results. |
| Video analysis | Process video frames with detection, depth estimation and tracking; export annotated video. |
| Live camera | Analyze camera frames in real time, subject to hardware performance and browser permissions. |
| Model comparison | Run multiple detection models on an identical input and compare their outputs and measured latency. |
| Spatial reasoning | Describe detected objects on the left, center or right of the scene and estimate their relative proximity. |
| Traffic awareness | Provide scene observations about relevant road objects; these are not crossing instructions. |
| Scene guidance | Present readable guidance based on the available model outputs. |
| Audio guidance | Read only the visible scene guidance, in the displayed order. English and Arabic interfaces are available. Arabic speech uses an internet-dependent TTS service. |

## System architecture

```mermaid
flowchart TD
    A[Image / Video / Camera] --> B[Input Frame]
    B --> C[Object Detection]
    B --> D[Depth Estimation]
    C --> E[Object Tracking for Video / Camera]
    C --> F[Scene Reasoning]
    D --> F
    E --> F
    F --> G[Scene Guidance]
    G --> H[Streamlit Visual Results]
    G --> I[Text-to-Speech]
```

The application selects one detector, one depth estimator and, when relevant, one tracking algorithm. The processing pipeline combines their outputs using a shared representation. The reasoning layer produces descriptive guidance; the audio layer reads the displayed text.

## Models

### Object detection

| Model | Architecture / approach | Role |
| --- | --- | --- |
| YOLO11n | One-stage detector | Default detector for responsive real-time demonstrations |
| RT-DETR R18VD | Transformer-based detector | Higher-accuracy alternative in the COCO evaluation |
| SSDLite MobileNetV3-Large | Lightweight single-shot detector | Comparison baseline |
| Faster R-CNN ResNet50-FPN V2 | Two-stage region-based detector | Custom-trained detector covering 18 foreground classes |

YOLO11n, RT-DETR and SSDLite use pretrained COCO checkpoints. Faster R-CNN uses the supplied trained checkpoint with 19 classifier outputs (18 foreground classes plus background), including the custom pedestrian-crossing class. Its checkpoint stores the original class order and resize settings.

The application normalizes shared class names and preserves custom categories. The four detectors can be compared without training them again.

### Depth estimation

- **Depth Anything V2 Small:** monocular relative depth estimation.
- **MiDaS Small:** a second monocular depth estimator for comparison.

### Object tracking

- **ByteTrack:** associates object detections across frames.
- **SORT:** tracking based on motion estimation and detection association.

Tracking IDs describe continuity across frames, not verified personal identity.

## Getting started

Use 64-bit Python 3.12, Git and [Git LFS](https://git-lfs.com/). The reference environment used Python 3.12.9 on Windows x64 with an NVIDIA Quadro P4000. CPU and other platforms have not been independently tested.

### 1. Clone the repository and download the weights

```sh
git lfs install
git clone https://github.com/amgadbakhit/Vision-Guide.git
cd Vision-Guide
git lfs pull
```

If you already cloned the repository, run `git lfs pull` from its root. The app loads models offline, so the `.pt` and `.safetensors` files under `weights/` must contain the actual checkpoints.

### 2. Create and activate a virtual environment

Run the commands for your shell from the repository root. Keep the environment active for the remaining steps.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux or macOS**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

If PowerShell blocks activation, replace `python` in the commands below with `.\.venv\Scripts\python.exe`.

### 3. Install PyTorch and Torchvision

Choose **one** command before installing `requirements.txt`. Ultralytics depends on PyTorch, so installing the pair first lets you choose the device build.

**CPU on Windows or Linux**

```sh
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cpu
```

**NVIDIA CUDA 12.6 on Windows or Linux**

```sh
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126
```

This matches the `+cu126` builds in the P4000 environment. Use a compatible NVIDIA driver. For a different GPU or CUDA build, check the [official PyTorch wheel combinations](https://pytorch.org/get-started/previous-versions/).

**macOS (CPU in Vision Guide)**

```sh
python -m pip install torch==2.14.1 torchvision==0.29.1
```

### 4. Install and check the application dependencies

```sh
python -m pip install -r requirements.txt
python -m pip check
python -c "import torch, torchvision; print(torch.__version__, torchvision.__version__); print('Device', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

The device check shows what the app will use in automatic mode. The requirements use the bundled tracking solver on Windows x64 with CPython 3.12 and install [SciPy](https://github.com/scipy/scipy/blob/v1.18.0/pyproject.toml) elsewhere. Transformers installs `safetensors` for the Depth Anything checkpoint.

- **Video export** uses the included `imageio_ffmpeg` package and Windows x64 executable. On other platforms, install FFmpeg with the `libx264` encoder and put `ffmpeg` on your `PATH`, or set `IMAGEIO_FFMPEG_EXE` to its full path.
- **Live camera** works with the built-in browser capture. To enable the optional **Use WebRTC** toggle, run `python -m pip install streamlit-webrtc av`.
- **Speech** uses an internet connection for Arabic scene guidance. For offline English speech, enable an English browser or system voice. The server-side speech fallback requires Windows.

### 5. Run Vision Guide

```sh
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, typically [http://127.0.0.1:8501](http://127.0.0.1:8501). Use the command above for a new installation. The included `run.bat` looks for the original development environment outside the repository.

## Using the application

1. Start the application and select the preferred interface language (English or Arabic).
2. Choose a detector and depth estimator in the model configuration.
3. Choose image analysis, video analysis or live camera.
4. Upload a sample or grant camera access.
5. Start analysis and inspect the annotated result, detected objects and scene guidance.
6. Use the scene guidance reading controls to hear the displayed text. Use Stop or Replay as needed.
7. Open the model comparison page to compare detectors on the same input.

Arabic speech is configured through `edge-tts` with `ar-EG-SalmaNeural`. This online service receives the displayed guidance text to synthesize audio; it does not need the source image or video. Arabic audio may fail if the service is inaccessible. Local audible playback was not verified in the final automated test environment.

## Evaluation

### COCO val2017 — detector benchmark

The existing three pretrained detectors were evaluated on all **5,000 COCO val2017 images** on an NVIDIA Tesla T4.

Evaluation confidence threshold: 0.001. COCO AP uses IoU thresholds 0.50–0.95 and maxDets = [1, 10, 100]. Deployment timing was measured at confidence 0.35 using synchronized end-to-end timing. These are detector-only measurements, not full application speed.

| Detector | mAP50–95 | mAP50 | Mean latency | FPS |
| --- | ---: | ---: | ---: | ---: |
| YOLO11n | 38.30% | 55.02% | 12.18 ms | 82.08 |
| RT-DETR R18VD | **46.42%** | **63.72%** | 45.59 ms | 21.93 |
| SSDLite MobileNetV3-Large | 21.27% | 34.30% | 44.01 ms | 22.72 |

RT-DETR achieved the highest COCO AP among these three, while YOLO11n offered the highest measured FPS.

### Custom Faster R-CNN checkpoint

| Metric | Checkpoint metadata |
| --- | ---: |
| Epoch | 7 |
| Foreground classes | 18 |
| Validation mAP50 | 71.44% |
| Validation mAP50–95 | 49.03% |

These figures were recorded in the supplied checkpoint. They must not be ranked directly against the COCO results because the class scope and evaluation dataset differ. The original Arabic training report provides additional context, but the final integrated project did not independently repeat that evaluation.

### Local four-detector demonstration

The refactored project reported real inference on an NVIDIA Quadro P4000 using the same 740 × 492 image, confidence 0.35 and one timed inference after warm-up.

| Detector | Detections | Measured inference time |
| --- | ---: | ---: |
| YOLO11n | 19 | 35.41 ms |
| RT-DETR R18VD | 48 | 97.46 ms |
| SSDLite MobileNetV3-Large | 4 | 127.18 ms |
| Faster R-CNN | 24 | 486.55 ms |

This single-image demonstration is not a statistically robust speed benchmark. The number of detections is not an accuracy metric. YOLO11n remains the default detector for real-time demonstrations.

See [results/](results/) for the original result files and [same_image.json](results/same_image.json) for the reported single-image comparison.

## Project structure

```text
Vision_Guide_Final/
├── app.py            # Streamlit entry point
├── config.py         # Central settings and relative model paths
├── pipeline.py       # Main computer vision processing workflow
├── records.py        # Shared data representations
├── detection/        # Four detectors and shared detection logic
├── depth/            # Two relative depth estimators
├── tracking/         # ByteTrack and SORT
├── reasoning/        # Spatial, traffic and scene guidance logic
├── audio/            # Scene guidance speech
├── interface/        # Streamlit pages and UI components
├── weights/          # Model checkpoints (Git LFS)
├── evaluation/       # Evaluation and comparison tools
├── results/          # Experimental results
├── samples/          # Example inputs
├── tests/            # Automated tests
├── docs/             # Documentation and defense guide
├── imageio_ffmpeg/   # Included video runtime helpers
├── .streamlit/       # Streamlit configuration
├── requirements.txt  # Runtime dependencies after PyTorch and Torchvision
├── README.md
├── run.bat
└── place_final.bat
```

For an Arabic walkthrough intended for the graduation defense, see [docs/defense_ar.md](docs/defense_ar.md).

## Testing

The final refactor report records **20/20 automated regression tests passed**, real GPU inference for all four detectors, both depth estimators, both trackers, bilingual navigation, image download controls, H.264 export and simulated camera processing.

The earlier integrated version had a larger test suite. The final test count alone does not prove identical coverage.

To run the regression suite from the repository root with the environment active, use

```sh
python -m unittest discover -s tests -v
```

Physical webcam operation and audible Arabic playback were not verified in the final automated environment.

## Troubleshooting

| Symptom | Suggested action |
| --- | --- |
| Model weights are missing or only a few bytes | Run `git lfs pull` from the repository root and confirm all checkpoint files are present. |
| CUDA is unavailable | Verify the NVIDIA driver and matching PyTorch/Torchvision wheels. Select CPU if supported by the application. |
| A dependency is missing | Activate the environment used to launch Streamlit, then run `python -m pip install -r requirements.txt` and `python -m pip check`. |
| Arabic audio produces no sound | Check internet connectivity, confirm `edge-tts` is installed, and try the voice independently. |
| Camera does not start | Allow camera access in the browser, close other camera applications, and test again. |
| H.264 export fails | Check that the bundled Windows executable is present or point `IMAGEIO_FFMPEG_EXE` to an FFmpeg build with `libx264`. |
| Slow processing | Select YOLO11n, use a smaller input, and consider disabling optional depth or tracking features where supported. |
| Port 8501 is busy | Stop the previous Streamlit instance or start the application with another port. |

To check Arabic TTS independently:

```powershell
& ".\.venv\Scripts\edge-tts.exe" --voice ar-EG-SalmaNeural --text "توجد سيارة على اليمين" --write-media arabic_test.mp3
Invoke-Item .\arabic_test.mp3
```

## Limitations

- Relative depth is not a calibrated distance measurement.
- Detection quality depends on lighting, scene complexity, occlusion and class coverage.
- The system cannot determine whether it is safe to cross a road.
- Live inference speed depends on device and model selection.
- Arabic speech requires an available network service.
- The model comparison combines different evaluation scopes; results must be interpreted accordingly.
- Fresh-machine installation and full normal-browser operation should be validated before a public demonstration.

## Contributing

Issues and improvement suggestions are welcome. When proposing a change:

1. Create a feature branch.
2. Keep the modular design and standardized output format.
3. Verify the affected model or processing stage.
4. Document changes and submit a pull request.

Review privacy and licensing before uploading sample media or model assets. Never commit API keys, personal information, credentials, virtual environments or private datasets. Large checkpoint files should be managed using Git LFS.

## Acknowledgments and licensing

Vision Guide builds on open-source computer vision and machine learning ecosystems, including PyTorch, Torchvision, Ultralytics, Transformers, Depth Anything V2, MiDaS, ByteTrack, SORT, Streamlit and edge-tts.

Third-party source code, datasets, models and checkpoints may be subject to separate license and redistribution conditions. Public repository visibility does not grant redistribution rights. The maintainers should review the applicable upstream terms and supply the project's license and notices before publication.

---

**Vision Guide — Graduation Project | Computer Vision & AI**
