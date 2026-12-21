from os import getenv


class CameraFactory:
  @staticmethod
  def create_camera():
    if getenv("CAMERA", "picamera") == "picamera":
      from .camera import Camera

      return Camera()
    else:
      from .mock_camera import MockCamera

      return MockCamera()

  @staticmethod
  def create_stream_source():
    if getenv("CAMERA", "picamera") == "picamera":
      from .camera import StreamOutput

      return StreamOutput()
    else:
      from .mock_camera import MockStreamSource

      return MockStreamSource()
