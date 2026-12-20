import logging
import time
from threading import Event, Thread
from typing import Callable

import cv2
from ultralytics import YOLO

from project.core.protocols import CameraProtocol

logger = logging.getLogger(__name__)
zone_margin = 5
wanted_classes = [
  "person",
  "car",
  "truck",
  "bus",
  "motorcycle",
  "bicycle",
  "dog",
  "cat",
  "bird",
  "horse",
]


class AIDetector:
  def __init__(
    self,
    camera: CameraProtocol,
    on_event: Callable[[list[str]], None] | None = None,
    model_path: str = "yolo11n_ncnn_model",
    alert_duration: float = 1.0,
    record_tail: float = 10.0,
    conf: float = 0.4,
    motion_threshold: int = 2500,
  ) -> None:
    self.camera = camera
    self.on_event = on_event
    self.model = YOLO(model_path, task="detect")
    self.alert_duration = alert_duration
    self.record_tail = record_tail
    self.conf = conf
    self.motion_threshold = motion_threshold
    self.latest_result = None
    self._prev_gray = None
    self.zone_enter_time: float | None = None
    self.last_seen = 0.0
    self.person_last_seen = 0.0
    self.alert_sent = False
    self.recording = False
    self._halt = Event()
    self._thread: Thread | None = None

  def _has_motion(self, frame) -> bool:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (21, 21), 0)
    if self._prev_gray is None:
      self._prev_gray = gray
      return True
    diff = cv2.absdiff(self._prev_gray, gray)
    self._prev_gray = gray
    _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
    return cv2.countNonZero(thresh) > self.motion_threshold

  def _labels_in_zone(self, result, w: int, h: int) -> list[str]:
    found = []
    for box in result.boxes:
      name = self.model.names[int(box.cls[0])]
      if name in wanted_classes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        if zone_margin < cx < w - zone_margin and zone_margin < cy < h - zone_margin:
          found.append(name)
    return found

  def _send_event(self, labels: list[str]) -> None:
    if self.on_event is None:
      return
    Thread(target=self._safe_call, args=(sorted(set(labels)),), daemon=True).start()

  def _safe_call(self, labels: list[str]) -> None:
    try:
      self.on_event(labels)
    except Exception as e:
      logger.exception(f"Error in on_event callback: {e}")

  def _process_frame(self, frame) -> None:
    now = time.time()
    moving = self._has_motion(frame)
    if not moving and not self.recording and self.zone_enter_time is None:
      self.latest_result = None
      if self.alert_sent and now - self.last_seen >= self.record_tail:
        self.alert_sent = False
      return
    h, w = frame.shape[:2]
    self.latest_result = self.model(frame, imgsz=640, conf=self.conf, verbose=False)[0]
    labels = self._labels_in_zone(self.latest_result, w, h)
    has_person = "person" in labels

    if labels:
      self.last_seen = now
      self.zone_enter_time = self.zone_enter_time or now
      if now - self.zone_enter_time >= self.alert_duration:
        if not self.alert_sent:
          self._send_event(labels)
          self.alert_sent = True
        if has_person and not self.recording:
          self.camera.start_recording()
          self.recording = True
    else:
      self.zone_enter_time = None

    if has_person:
      self.person_last_seen = now

    if (
      self.recording
      and not has_person
      and now - self.person_last_seen >= self.record_tail
    ):
      self.camera.stop_recording()
      self.recording = False

    if (
      self.alert_sent
      and not labels
      and not self.recording
      and now - self.last_seen >= self.record_tail
    ):
      self.alert_sent = False

  def _loop(self) -> None:
    try:
      while not self._halt.is_set():
        try:
          frame = self.camera.get_latest_frame()
          if frame is not None:
            self._process_frame(frame)
        except Exception:
          logger.exception("Error processing frame")
        time.sleep(0.1)
    finally:
      if self.recording:
        self.camera.stop_recording()
        self.recording = False

  def start(self) -> None:
    if not (self._thread and self._thread.is_alive()):
      self._halt.clear()
      self._thread = Thread(target=self._loop, daemon=True)
      self._thread.start()

  def stop(self) -> None:
    self._halt.set()
    if self._thread:
      self._thread.join(timeout=5)
