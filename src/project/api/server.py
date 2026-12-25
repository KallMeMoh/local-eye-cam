from asyncio import Queue, get_running_loop
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect , Depends
from fastapi.responses import JSONResponse

from project.api.auth.router import router as auth_router
from project.api.exceptions import AppError
from project.api.logs.router import router as logs_router
from project.api.users.router import router as users_router
from project.core.protocols import Broadcaster, CameraProtocol
from project.api.auth.dependencies import get_current_user_ws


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

  @app.exception_handler(AppError)
  def app_error_handler(request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

  app.include_router(auth_router)
  app.include_router(users_router)
  app.include_router(logs_router)

  @app.websocket("/stream")
  async def stream(
     ws: WebSocket , 
     user= Depends(get_current_user_ws)):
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
