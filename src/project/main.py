import logging

import uvicorn

from project.api.server import Server
from project.constants import API_PORT, FCM_KEY_PATH
from project.core.camera.camera import StreamOutput
from project.core.camera.factory import CameraFactory
from project.core.detector import AIDetector
from project.core.notifier import PushNotifier
from project.storage.database import SessionFactory, engine, init_db


def main():
  logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
  )

  init_db()

  push_notifier: PushNotifier = PushNotifier(
    key_path=FCM_KEY_PATH, SessionFactory=SessionFactory
  )
  # Camera depends on push notifier but I think I will pass
  # it after Camera migrated from opencv to picamera2
  camera = CameraFactory.create_camera()

  def on_detection(labels: list[str]) -> None:
    push_notifier.broadcast(
      title="Detection alert",
      body=f"Detected: {', '.join(labels)}",
      data={"labels": ",".join(labels)},
    )

  detector: AIDetector | None = None
  try:
    detector = AIDetector(camera=camera, on_event=on_detection)
    detector.start()
    app = Server(camera=camera, stream_source=StreamOutput())
    # If the backend ever needs the push notifier we'll pass
    # it just like camera and attach it on app.state

    uvicorn.run(
      app=app,
      host="0.0.0.0",
      port=API_PORT,
      limit_concurrency=30,
      backlog=16,
      timeout_keep_alive=5,
      timeout_graceful_shutdown=3,
      log_config=None,
    )
  finally:
    if detector is not None:
      detector.stop()
    camera.release()
    engine.dispose()


if __name__ == "__main__":
  main()
