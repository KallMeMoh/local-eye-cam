from firebase_admin import credentials, get_app, initialize_app, messaging
from sqlalchemy.orm import Session, sessionmaker


class PushNotifier:
  def __init__(self, key_path: str, SessionFactory: sessionmaker[Session]) -> None:
    self.sessionFactory: sessionmaker[Session] = SessionFactory
    try:
      _ = get_app()
    except ValueError:
      _ = initialize_app(credentials.Certificate(key_path))

  def broadcast(
    self,
    title: str,
    body: str,
    data: dict[str, str] | None = None,
  ) -> None:
    msg = messaging.MulticastMessage(
      tokens=self.get_users_fcm_token,
      notification=messaging.Notification(title=title, body=body),
      data=data or {},
    )

    try:
      _ = messaging.send_each_for_multicast(multicast_message=msg)
    finally:
      return

  # If we happen to need another method that uses the session
  # I say we move them to a repository layer
  def get_users_fcm_token(self) -> list[str]:
    with self.sessionFactory() as _:
      raise NotImplementedError(
        "[Storage] implement getting and returning the fcm token of every user that has fcm token not null"
      )
