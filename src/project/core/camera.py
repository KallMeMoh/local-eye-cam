from typing import final

from picamera2 import Picamera2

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

  def get_latest_frame(self):
    return self._cam.capture_array("lores")

  def release(self):
    self._cam.close()