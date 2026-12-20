from asyncio import AbstractEventLoop, Queue, get_running_loop
from contextlib import asynccontextmanager
from typing import override

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from picamera2.outputs import Output

from project.api.auth.router import router as auth_router
from project.api.exceptions import AppError
from project.api.logs.router import router as logs_router
from project.api.users.router import router as users_router
from project.core.camera import Camera
from project.core.protocols import Broadcaster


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


def Server(camera: Camera, stream_source: Broadcaster) -> FastAPI:
  @asynccontextmanager
  async def lifespan(_: FastAPI):
    stream_source.bind_loop(get_running_loop())
    camera.attach_stream(stream_source)

    try:
      yield
    finally:
      camera.remove_stream()
      stream_source.unbind_loop()

  app = FastAPI(lifespan=lifespan)

  app.state.camera = camera

  @app.exception_handler(AppError)
  def app_error_handler(request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

  app.include_router(auth_router)
  app.include_router(users_router)
  app.include_router(logs_router)

  @app.websocket("/stream")
  async def stream(ws: WebSocket):
    # TODO: check th token
    await ws.accept()
    queue: Queue[bytes] = Queue[bytes](maxsize=1)
    stream_source.subscribe(queue)
    try:
      while True:
        frame = await queue.get()
        await ws.send_bytes(frame)
    except WebSocketDisconnect:
      pass
    finally:
      stream_source.unsubscribe(queue)

  @app.get("/ping")
  def ping():
    return "pong"

  return app
