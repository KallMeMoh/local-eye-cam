from fastapi import FastAPI
from fastapi.responses import JSONResponse
from .exceptions import AppError
from .auth.router import router as auth_router
from.users.router import router as users_router
from.logs.router import router as logs_router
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
  app.include_router(users_router)
  app.include_router(logs_router)

  @app.get("/ping")
  def ping():
    return "pong"

  return app
