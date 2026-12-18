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

### Prerequisites

- Python 3.12 (the project was tested with Python 3.12.9 on Windows).
- Git and [Git LFS](https://git-lfs.com/) to obtain the large model files.
- PyTorch and Torchvision compatible with the target device.
- NVIDIA GPU and compatible driver for CUDA acceleration, or CPU execution where supported. CPU performance and complete cross-platform operation have not been independently validated.
- Internet access for the first dependency installation and for Arabic Edge TTS.

The verified local development environment used a Quadro P4000 with 8 GB VRAM, Python 3.12.9, CUDA-enabled PyTorch and Torchvision. Use the wheel recommended for your own GPU at [PyTorch](https://pytorch.org/get-started/locally/). Older Pascal GPUs, including the P4000, require a build that supports their compute capability.

### 1. Clone the repository with its model weights

Copy the HTTPS clone URL from this repository's **Code** button, then run:

```powershell
git lfs install
git clone <repository-url>
cd Vision-Guide
git lfs pull
```

Replace `<repository-url>` with the actual GitHub URL. If the clone was given another directory name, navigate to that directory instead.

Check that the model files under `weights/` were downloaded as real binary checkpoints, not small Git LFS pointer files.

### 2. Prepare a Python environment

From the repository root:

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
```

Install matching PyTorch and Torchvision wheels using the [official installation selector](https://pytorch.org/get-started/locally/). Install them into the same environment, using `& $py -m pip` instead of a global `pip`.

If the delivery contains a tested `requirements.txt`, install it:

```powershell
& $py -m pip install -r requirements.txt
```

**Dependency manifest note:** the latest completion report did not confirm a root requirements file. Until the maintainer supplies a verified manifest, the following is a starting dependency list, based on the integrated project's known packages rather than a validated clean install:

```powershell
& $py -m pip install streamlit "opencv-python>=4.10,<5" "Pillow>=10,<13" "numpy>=1.26,<3" ultralytics transformers timm scipy safetensors imageio-ffmpeg edge-tts
& $py -m pip check
```

The final application also includes local model source assets and runtime helpers. Keep them in their original relative locations. If the final source imports another package, install it according to the maintainer's verified dependency manifest.

### 3. Verify the device

```powershell
& $py -c "import torch, torchvision; print('PyTorch:', torch.__version__); print('Torchvision:', torchvision.__version__); print('CUDA:', torch.cuda.is_available()); print('Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

### 4. Run Vision Guide

From the project root:

```powershell
& $py -m streamlit run app.py
```

Open the Local URL printed by Streamlit, typically:

**http://localhost:8501**

For the original Windows development machine, the included launcher may be used instead:

```powershell
.\run.bat
```

The supplied launcher was configured for the original `.venv-p4000` environment. On a different computer, use the explicit Python command above or configure the launcher to point to that computer's own environment. Do not copy a virtual environment from another machine.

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
├── README.md
├── run.bat
└── place_final.bat
```

For an Arabic walkthrough intended for the graduation defense, see [docs/defense_ar.md](docs/defense_ar.md).

## Testing

The final refactor report records **20/20 automated regression tests passed**, real GPU inference for all four detectors, both depth estimators, both trackers, bilingual navigation, image download controls, H.264 export and simulated camera processing.

The earlier integrated version had a larger test suite. The final test count alone does not prove identical coverage.

Run the tests defined in the repository using the runner documented by the project maintainer. For example, if the test files use standard unittest discovery:

```powershell
& $py -m unittest discover -s tests -v
```

Physical webcam operation and audible Arabic playback were not verified in the final automated environment.

## Troubleshooting

| Symptom | Suggested action |
| --- | --- |
| Model weights are missing or only a few bytes | Run `git lfs pull` from the repository root and confirm all checkpoint files are present. |
| CUDA is unavailable | Verify the NVIDIA driver and matching PyTorch/Torchvision wheels. Select CPU if supported by the application. |
| A dependency is missing | Install it into the same local Python environment used to launch Streamlit, then run `pip check`. |
| Arabic audio produces no sound | Check internet connectivity, confirm `edge-tts` is installed, and try the voice independently. |
| Camera does not start | Allow camera access in the browser, close other camera applications, and test again. |
| H.264 export fails | Check that the included video runtime assets and FFmpeg support remain available. |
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
