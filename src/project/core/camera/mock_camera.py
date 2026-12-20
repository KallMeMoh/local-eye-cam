from asyncio import AbstractEventLoop, Queue

from project.core.protocols import Broadcaster


class MockStreamSource:
  def bind_loop(self, loop: AbstractEventLoop):
    pass

  def unbind_loop(self):
    pass

  def subscribe(self, q: Queue[bytes]):
    pass

  def unsubscribe(self, q: Queue[bytes]):
    pass


class MockCamera:
  def attach_stream(self, stream: Broadcaster):
    pass

  def remove_stream(self):
    pass

  def start_recording(self):
    pass

  def stop_recording(self):
    pass

  def get_latest_frame(self):
    pass

  def release(self):
    pass
