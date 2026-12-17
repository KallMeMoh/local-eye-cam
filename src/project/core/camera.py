from asyncio import AbstractEventLoop, Queue
from time import time
from typing import final, override

from picamera2 import Picamera2
from picamera2.encoders import MJPEGEncoder
from picamera2.outputs import CircularOutput2, Output, PyavOutput

from project.core.protocols import Broadcaster


@final
class Camera:
  def __init__(self) -> None:
    self._cam = Picamera2()

    config = self._cam.create_video_configuration(
      main={"size": (1640, 1232), "format": "RGB888"},
      lores={"size": (640, 480), "format": "RGB888"},
      controls={"FrameRate": 30.0},
    )

    # when the model detects motion we'll have 1 second earlier of the footage
    self._diskGate = CircularOutput2(buffer_duration_ms=1000)
    self._streamGate = CircularOutput2(buffer_duration_ms=10)

    self._cam.start_recording(
      name="main",
      encoder=MJPEGEncoder(),
      output=[self._streamGate, self._diskGate],
      config=config,
    )

  def attach_stream(self, stream: Broadcaster):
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
    self._cam.close()


class StreamOutput(Output):
  def __init__(self):
    self._queues: set[Queue[bytes]] = set[Queue[bytes]]()
    self._loop: AbstractEventLoop | None = None
    super().__init__()

  @override
  def outputframe(
    self, frame: bytes, keyframe=True, timestamp=None, packet=None, audio=False
  ):
    if self._loop:
      _ = self._loop.call_soon_threadsafe(self._publish, frame)

  def _publish(self, frame: bytes):
    for q in self._queues:
      if q.full():
        _ = q.get_nowait()
      q.put_nowait(frame)

  def bind_loop(self, loop: AbstractEventLoop):
    if self._loop:
      raise RuntimeError("Already bind to a loop")
    self._loop = loop

  def unbind_loop(self):
    self._loop = None

  def subscribe(self, q: Queue[bytes]):
    self._queues.add(q)

  def unsubscribe(self, q: Queue[bytes]):
    self._queues.discard(q)
