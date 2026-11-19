from fastapi import FastAPI
from .Auth.router import router as auth_router

from project.core.camera import Camera

def Server(camera: Camera) -> FastAPI:
  app = FastAPI()

  app.state.camera = camera

  app.include_router(auth_router)

  @app.get("/ping")
  def ping():
    return "pong"

  return app

 
 