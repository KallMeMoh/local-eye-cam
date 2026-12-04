from asyncio import AbstractEventLoop, Queue, get_running_loop
from contextlib import asynccontextmanager
from typing import override

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from picamera2.outputs import Output

from project.core.camera import Camera
from .Auth.router import router as auth_router


class StreamOutput(Output):
  def __init__(self):
    self._queues: set[Queue[bytes]] = set[Queue[bytes]]()
    self._loop: AbstractEventLoop | None = None
    super().__init__()

  @override
  def outputframe(self, frame: bytes, keyframe=True, timestamp=None, packet=None, audio=False): 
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

def Server(camera: Camera) -> FastAPI:
  stream_output = StreamOutput()

  @asynccontextmanager
  async def lifespan(_: FastAPI):
    stream_output.bind_loop(get_running_loop())

    try:
      camera.attach_stream(stream_output)
      yield
    finally:
      camera.remove_stream()
      stream_output.unbind_loop()

  app = FastAPI(lifespan=lifespan)

  app.state.camera = camera

  app.include_router(auth_router)

  @app.websocket("/stream")
  async def stream(ws: WebSocket):
    # TODO: check th token
    await ws.accept()
    queue: Queue[bytes] = Queue[bytes](maxsize=1)
    stream_output.subscribe(queue)
    try:
      while True:
        frame = await queue.get()
        await ws.send_bytes(frame)
    except WebSocketDisconnect:
      pass
    finally:
      stream_output.unsubscribe(queue)

  @app.get("/ping")
  def ping():
    return "pong"

  return app
