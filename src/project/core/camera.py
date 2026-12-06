from time import time
from typing import final

from picamera2 import Picamera2
from picamera2.encoders import MJPEGEncoder
from picamera2.outputs import CircularOutput2, Output, PyavOutput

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

    # when the model detects motion we'll have 1 second earlier of the footage
    self._diskGate = CircularOutput2(buffer_duration_ms=1000)
    self._streamGate = CircularOutput2(buffer_duration_ms=10)

    self._cam.start_recording(
      name="main",
      encoder= MJPEGEncoder(),
      output=[self._streamGate, self._diskGate],
      config=config
    )

  def attach_stream(self, stream: Output):
    self._streamGate.open_output(stream)

  def remove_stream(self):
    self._streamGate.close_output()

  def start_recording(self):
    epoch = int(time())
    self._diskGate.open_output(PyavOutput(output_name=f"{epoch}.mp4"))

  def stop_recording(self):
    # TODO: we'll need to save metadata about the clip in db
    self._diskGate.close_output()

  def get_latest_frame(self):
    return self._cam.capture_array("lores")

  def release(self):
    self._cam.stop_recording()
    self._diskGate.stop()
    self._streamGate.stop()
    self._cam.close()