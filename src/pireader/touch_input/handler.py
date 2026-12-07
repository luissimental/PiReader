"""Central handler of processing touch events."""

import contextlib
import queue
from typing import TYPE_CHECKING

from pireader.common import models
from pireader.drivers import touch
from pireader.touch_input import engine, resolver, router

if TYPE_CHECKING:
    from pireader.hardware import hal
    from pireader.render import widget

type Gesture = models.SingleTouchGesture | models.MultiTouchGesture


class TouchHandler:
    """Process touch input and route gestures to the widget tree.

    Attributes:
      driver:
        The touch driver interface.
      router:
        The gesture router interface.

    """

    def __init__(self, hw: hal.PlatformHAL, root: widget.Widget) -> None:
        self.driver = touch.TouchDriver(
            hw, on_touch=self._touch_interrupt_handler
        )
        self._engine = engine.GestureEngine()
        self._resolver = resolver.GestureResolver()
        self.router = router.GestureRouter(root)
        self._queue = queue.Queue[Gesture]()

    def tick(self) -> None:
        """Poll for gestures and route one to the widget tree."""
        gestures = self._resolver.poll_for_resolved_gestures()
        for gesture in gestures:
            self._queue.put_nowait(gesture)

        with contextlib.suppress(queue.Empty):
            self.router.route(self._queue.get_nowait())

    def _touch_interrupt_handler(
        self, touch_events: list[models.TouchEvent]
    ) -> None:
        """Queue gestures generated from touch event processing."""
        gestures = self._engine.process_touch_events(touch_events)
        for gesture in gestures:
            self._queue.put_nowait(gesture)

        self._resolver.resolve_gestures(gestures)
