"""Streamlit caches model weights. Every video or camera gets fresh tracking state."""

from dataclasses import replace
import subprocess
from threading import RLock
import streamlit as st

from config import DETECTORS, select_device
from pipeline import VisionPipeline, build_mock_pipeline

LOCK = RLock()


@st.cache_data(ttl=120, show_spinner=False)
def hardware():
    try:
        return (
            subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                text=True,
                timeout=3,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            ).strip()
            or "CPU"
        )
    except (OSError, subprocess.SubprocessError):
        return "CPU"


@st.cache_resource(max_entries=8, show_spinner=False)
def _model(key, device):
    if key in DETECTORS:
        from detection.detector import Detector

        return Detector(key, device)
    from depth.estimator import DepthEstimator

    return DepthEstimator(key, device)


class Session:
    def __init__(self, options):
        self.peak_mb = None
        if options.mock:
            self.pipeline = build_mock_pipeline(options.depth, options.tracker)
            self.device = "test"
            return
        self.device = select_device(options.device)
        with LOCK:
            detector = _model(options.model, self.device)
            depth = _model(options.depth, self.device) if options.depth else None
        tracker = None
        if options.tracker:
            from tracking.tracker import Tracker

            tracker = Tracker(options.tracker)
        self.pipeline = VisionPipeline(detector, depth, tracker, options.confidence)

    def run(self, frame, index=0, timestamp=0.0, measure=False):
        with LOCK:
            gpu = measure and self.device == "cuda"
            if gpu:
                import torch

                torch.cuda.synchronize()
                torch.cuda.reset_peak_memory_stats()
                baseline = torch.cuda.memory_allocated()
            result = self.pipeline.process_frame(frame, index, timestamp)
            if gpu:
                torch.cuda.synchronize()
                self.peak_mb = (torch.cuda.max_memory_allocated() - baseline) / 1048576
            return result


def compare(frame, options, progress):
    results = {}
    for i, model in enumerate(DETECTORS):
        progress(i, model)
        try:
            session = Session(replace(options, model=model, depth=None, tracker=None, mock=False))
            session.run(frame)  # same warm-up policy for all detectors
            results[model] = (session.run(frame, measure=True), session.peak_mb)
        except Exception as exc:
            results[model] = str(exc)
    return results
