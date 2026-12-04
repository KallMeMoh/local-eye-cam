from time import time
from typing import final

from picamera2 import Picamera2
from picamera2.outputs import CircularOutput2, PyavOutput

@final
class Camera: 
  def __init__(self) -> None:
    self._cam = Picamera2()

    config = self._cam.create_video_configuration(
      main={
        "size": (1920, 1080),
        "format": "RGB888"
      },
      lores={
        "size": (640, 360),
        "format": "RGB888"
      },
      controls={"FrameRate": 30.0}
    )
    self._cam.start(config=config)

    self._diskGate = CircularOutput2(buffer_duration_ms=1000)

  def start_recording(self):
    epoch = int(time())
    self._diskGate.open_output(PyavOutput(output_name=f"{epoch}.mp4"))

  def stop_recording(self):
    self._diskGate.close_output()

  def get_latest_frame(self):
    return self._cam.capture_array("lores")

  def release(self):
    self._cam.close()