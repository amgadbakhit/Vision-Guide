from __future__ import annotations


from threading import Lock
import time

from interface.display import draw_detections, render_depth_map


def render_live_camera(
    st,
    language: str,
    enable_tts: bool,
    guidance_callback,
    pipeline_factory,
    is_real_mode: bool = False,
    show_depth: bool = True,
):
    try:
        import av
        from streamlit_webrtc import VideoProcessorBase, webrtc_streamer
    except ImportError:
        st.warning(
            "Live camera support is optional. Install it with: " "pip install streamlit-webrtc av"
        )
        return

    # Pre-validate pipeline creation in the main thread so Real Mode errors
    # surface immediately instead of failing silently inside the WebRTC worker.
    try:
        initial_pipeline = pipeline_factory()
    except Exception as exc:
        st.error(
            "Could not initialize the selected pipeline for Live Camera. "
            f"Real Mode remains selected (no fallback to Mock Mode). Details: {exc}"
        )
        return

    class VisionVideoProcessor(VideoProcessorBase):
        def __init__(self):
            self.pipeline = initial_pipeline
            self.frame_id = 0
            self.latest_result = None
            self.latest_error = None
            self.lock = Lock()
            self.started_at = time.monotonic()

        def recv(self, video_frame):
            frame = video_frame.to_ndarray(format="bgr24")
            timestamp = time.monotonic() - self.started_at
            try:
                result = self.pipeline.run(frame, index=self.frame_id, timestamp=timestamp)
                self.frame_id += 1
                annotated = draw_detections(
                    frame, result.detections, tracks=result.tracks, language=language
                )
                with self.lock:
                    self.latest_result = result
                    self.latest_error = None
                return av.VideoFrame.from_ndarray(annotated, format="bgr24")
            except Exception as exc:
                with self.lock:
                    self.latest_error = str(exc)
                return av.VideoFrame.from_ndarray(frame, format="bgr24")

    mode_label = (
        "Real local models (Detection + Depth + Tracking)"
        if is_real_mode
        else "MOCK demo provider (synthetic outputs)"
    )
    st.caption(f"Browser camera streaming via streamlit-webrtc · Active provider: {mode_label}.")

    context = webrtc_streamer(
        key=f"vision-guide-live-{'real' if is_real_mode else 'mock'}",
        video_processor_factory=VisionVideoProcessor,
        media_stream_constraints={"video": True, "audio": False},
        async_processing=True,
    )

    processor = context.video_processor
    if processor is None:
        st.info("Allow browser camera access and press Start to begin.")
        return

    with processor.lock:
        latest_result = processor.latest_result
        latest_error = processor.latest_error

    if latest_error:
        st.error(f"Live camera frame processing error: {latest_error}")

    if latest_result is not None:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Detections", len(latest_result.detections))
        col2.metric("Active tracks", len(latest_result.tracks))
        col3.metric("Latency", f"{latest_result.latency_ms:.1f} ms")
        col4.metric("Provider", "REAL" if is_real_mode else "MOCK")

        if (
            show_depth
            and latest_result.depth is not None
            and latest_result.depth.depth_map is not None
        ):
            depth_image = render_depth_map(latest_result.depth.depth_map)
            if depth_image is not None:
                with st.expander("Latest relative depth map", expanded=False):
                    st.image(depth_image, width="stretch")
                    st.caption(
                        "Relative depth visualization only — not metric distance in meters."
                    )

        guidance_callback(latest_result.events, language, enable_tts)
