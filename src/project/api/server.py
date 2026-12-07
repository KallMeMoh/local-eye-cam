from fastapi import FastAPI
from fastapi.responses import JSONResponse
from .exceptions import AppError
from .Auth.router import router as auth_router

from project.core.camera import Camera

def Server(camera: Camera) -> FastAPI:
  app = FastAPI()

  app.state.camera = camera

  @app.exception_handler(AppError)
  def app_error_handler(request, exc: AppError):
   return JSONResponse(
  status_code=exc.status_code ,
   content={"detail": exc.detail})

    


  app.include_router(auth_router)

  @app.get("/ping")
  def ping():
    return "pong"

  return app
