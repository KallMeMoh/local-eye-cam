from asyncio import Queue, get_running_loop
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from project.api.Auth.router import router as auth_router
from project.core.protocols import Broadcaster, CameraProtocol


def Server(camera: CameraProtocol, stream_source: Broadcaster) -> FastAPI:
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

  app.include_router(auth_router)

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
