from typing import Literal

from pireader.common import enums, models
from pireader.render import widget
from pireader.touch_input import gestures, router

type Gesture = models.SingleTouchGesture | models.MultiTouchGesture
SingleTouch = enums.SingleTouchState
MultiTouch = enums.MultiTouchState


class RouterTester:
    """Provide helpers for exercising gesture routing in tests."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

        @gestures.on_gesture()
        def callback(receiver: widget.Widget, gesture: Gesture) -> bool:
            if isinstance(gesture, models.MultiTouchGesture):
                gesture_str = f"MT {gesture.state.name}"
            else:
                gesture_str = f"ST {gesture.state.name} {gesture.start.id}"
            self.calls.append((receiver.name, gesture_str))
            return True

        root = widget.Widget("ROOT", width=100, height=100)
        child1 = widget.Widget("CHILD1", height=50)
        child2 = widget.Widget("CHILD2", y=50, height=50)

        root.add_child(child1)
        root.add_child(child2)
        root.measure()
        root.arrange()

        child1.connect(callback)
        child2.connect(callback)

        self._router = router.GestureRouter(root)
        self._first: models.SingleTouchGesture | None = None
        self._second: models.SingleTouchGesture | None = None

    def route_single_touch(
        self, state: SingleTouch, id_: Literal[1, 2], x: int, y: int
    ) -> bool:
        """Route a single-touch gesture and record its routing calls."""
        touch = models.TouchEvent(id_, x, y, -1)
        gest = models.SingleTouchGesture(state=state, start=touch, end=touch)

        if id_ == 1:
            self._first = gest
        else:
            self._second = gest

        self.calls.clear()
        return self._router.route(gest)

    def route_multi_touch(self, state: MultiTouch) -> bool:
        """Route a multi-touch gesture and record its routing calls."""
        if not self._first or not self._second:
            msg = "Must call route_single_touch at least twice first."
            raise RuntimeError(msg)

        gest = models.MultiTouchGesture(
            state=state, first=self._first, second=self._second
        )

        self.calls.clear()
        return self._router.route(gest)

    def cancel_active_gestures(self) -> bool:
        """Cancel active gestures and record any routing calls."""
        self.calls.clear()
        return self._router.cancel_active_gestures()


class TestGestureRouterSingleTouch:
    """GestureRouter single-touch routing."""

    def test_single_touch_on_single_widget_focus(self) -> None:
        """Single-touch routing on a single widget focus."""
        tester = RouterTester()

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

        assert tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DRAG 1")]

        assert tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST RELEASE 1")]

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 75)
        assert tester.calls == [("CHILD2", "ST DOWN 1")]

    def test_single_touch_on_no_widget_focus(self) -> None:
        """Single-touch routing on no widget focus."""
        tester = RouterTester()

        assert not tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.calls


class TestGestureRouterMultiTouch:
    """GestureRouter multi-touch routing."""

    def test_multi_touch_ignores_single_touch_during_promotion(self) -> None:
        """Ignore single-touch gesture just before multi-touch promotion."""
        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert not tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        assert not tester.calls

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert not tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        assert not tester.calls

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.route_single_touch(SingleTouch.DOWN, 2, -10, 75)
        assert not tester.calls

    def test_multi_touch_promotion_on_single_widget_focus(self) -> None:
        """Dispatch CANCEL and multi-touch gestures on one widget."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)

        assert tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.calls == [
            ("CHILD1", "ST CANCEL 1"),
            ("CHILD1", "MT POINTER_DOWN"),
        ]

    def test_multi_touch_promotion_on_two_widget_focus(self) -> None:
        """Dispatch fresh single-touch gesture and ignore multi-touch."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)

        assert tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.calls == [("CHILD2", "ST DOWN 2")]

    def test_multi_touch_promotion_on_no_widget_focus(self) -> None:
        """No gesture is dispatched."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)

        assert not tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert not tester.calls

    def test_multi_touch_on_single_widget_focus_after_release(self) -> None:
        """Ignore subsequent gestures when the multi-touch gesture ends."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.calls == [("CHILD1", "MT POINTER_UP")]

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, 10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 25)
        assert not tester.calls

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

    def test_multi_touch_on_two_widget_focus_after_release(self) -> None:
        """Single-touch gestures are dispatched after multi-touch ends."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.calls == [("CHILD1", "ST RELEASE 1")]

        assert tester.route_single_touch(SingleTouch.DRAG, 2, 10, 75)
        assert tester.calls == [("CHILD2", "ST DRAG 2")]

        assert tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 75)
        assert tester.calls == [("CHILD2", "ST RELEASE 2")]

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

    def test_multi_touch_on_no_widget_focus_after_release(self) -> None:
        """No gesture is dispatched."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.calls

    def test_multi_touch_on_single_widget_focus_full_test(self) -> None:
        """Full multi-touch test on single widget focus."""
        tester = RouterTester()

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

        assert tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DRAG 1")]

        assert not tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.calls == [
            ("CHILD1", "ST CANCEL 1"),
            ("CHILD1", "MT POINTER_DOWN"),
        ]

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.PAN)
        assert tester.calls == [("CHILD1", "MT PAN")]

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.calls == [("CHILD1", "MT POINTER_UP")]

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, 10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.PAN)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, 10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 25)
        assert not tester.calls

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

    def test_multi_touch_on_two_widget_focus_full_test(self) -> None:
        """Full multi-touch test on two widget focus."""
        tester = RouterTester()

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

        assert tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DRAG 1")]

        assert not tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.calls == [("CHILD2", "ST DOWN 2")]

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.PAN)
        assert tester.calls == [("CHILD1", "ST DRAG 1")]

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 75)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.calls == [("CHILD2", "ST RELEASE 2")]

        assert tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DRAG 1")]

        assert not tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.calls == [("CHILD2", "ST DOWN 2")]

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, 10, 75)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.PAN)
        assert tester.calls == [("CHILD2", "ST DRAG 2")]

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert not tester.calls

        assert tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.calls == [("CHILD1", "ST RELEASE 1")]

        assert tester.route_single_touch(SingleTouch.DRAG, 2, 10, 75)
        assert tester.calls == [("CHILD2", "ST DRAG 2")]

        assert tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 75)
        assert tester.calls == [("CHILD2", "ST RELEASE 2")]

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

    def test_multi_touch_on_no_widget_focus_full_test(self) -> None:
        """Full test on no widget focus."""
        tester = RouterTester()

        assert not tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.PAN)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.PAN)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, -10, 25)
        assert not tester.calls

        assert not tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, -10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.calls


class TestGestureRouterCancelActiveGestures:
    """GestureRouter cancel_active_gestures."""

    def test_cancel_skips_at_no_active_gestures(self) -> None:
        """Cancel skips when no gestures are active."""
        tester = RouterTester()

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)
        tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 25)

        assert not tester.cancel_active_gestures()
        assert not tester.calls

    def test_cancel_at_single_touch_is_active(self) -> None:
        """Cancel active single-touch gesture."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "ST CANCEL 1")]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 75)
        tester.route_single_touch(SingleTouch.DRAG, 1, 10, 75)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD2", "ST CANCEL 1")]

    def test_cancel_skips_single_touch_no_widget_focus(self) -> None:
        """Cancel skips single-touch when no widget focused."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

    def test_cancel_skips_single_touch_until_release(self) -> None:
        """Single-touch gestures after cancel are skipped until release."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.cancel_active_gestures()

        assert not tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert not tester.calls

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 75)
        assert tester.calls == [("CHILD2", "ST DOWN 1")]

    def test_cancel_at_multi_touch_promotion_single_widget_focus(self) -> None:
        """Cancel active gesture just before promotion."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "ST CANCEL 1")]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "MT CANCEL")]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "MT CANCEL")]

    def test_cancel_at_multi_touch_promotion_two_widget_focus(self) -> None:
        """Cancel active single-touch gesture just before promotion."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "ST CANCEL 1")]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        assert tester.cancel_active_gestures()
        assert tester.calls == [
            ("CHILD1", "ST CANCEL 1"),
            ("CHILD2", "ST CANCEL 2"),
        ]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        assert tester.cancel_active_gestures()
        assert tester.calls == [
            ("CHILD1", "ST CANCEL 1"),
            ("CHILD2", "ST CANCEL 2"),
        ]

    def test_cancel_at_multi_touch_promotion_no_widget_focus(self) -> None:
        """Cancel skips single-touch gesture just before promotion."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 75)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, -10, 25)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

    def test_cancel_multi_touch_single_widget_focus(self) -> None:
        """Cancel multi-touch gesture at single widget focus."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "MT CANCEL")]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        tester.route_multi_touch(MultiTouch.PAN)
        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "MT CANCEL")]

    def test_cancel_multi_touch_two_widget_focus(self) -> None:
        """Cancel single-touch gestures at two widget focus."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert tester.cancel_active_gestures()
        assert tester.calls == [
            ("CHILD1", "ST CANCEL 1"),
            ("CHILD2", "ST CANCEL 2"),
        ]

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.DRAG, 1, 10, 25)
        tester.route_multi_touch(MultiTouch.PAN)
        assert tester.cancel_active_gestures()
        assert tester.calls == [
            ("CHILD1", "ST CANCEL 1"),
            ("CHILD2", "ST CANCEL 2"),
        ]

    def test_cancel_multi_touch_no_widget_focus(self) -> None:
        """Cancel skips when no widget is focused."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

        tester = RouterTester()
        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.DRAG, 1, -10, 25)
        tester.route_multi_touch(MultiTouch.PAN)
        assert not tester.cancel_active_gestures()
        assert not tester.calls

    def test_cancel_multi_touch_single_widget_focus_at_release(self) -> None:
        """Cancel skips until all fingers released."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, 10, 25)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 25)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "ST CANCEL 1")]

    def test_cancel_multi_touch_two_widget_focus_at_release(self) -> None:
        """Cancel active gestures then skip until release."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)

        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD2", "ST CANCEL 2")]

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, 10, 75)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, 10, 75)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST DOWN 1")]

        assert tester.cancel_active_gestures()
        assert tester.calls == [("CHILD1", "ST CANCEL 1")]

    def test_cancel_multi_touch_no_widget_focus_at_release(self) -> None:
        """Cancel skips when no widget is focused."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.RELEASE, 1, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DRAG, 2, -10, 25)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.RELEASE, 2, -10, 25)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls

        assert not tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        assert not tester.calls

        assert not tester.cancel_active_gestures()
        assert not tester.calls


class TestGestureRouterBypassRouter:
    """GestureRouter bypass router."""

    def test_bypass_at_single_touch(self) -> None:
        """Bypass router at single-touch routing."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.FAST_TAP, 1, 10, 25)
        assert tester.route_single_touch(SingleTouch.SLOW_TAP, 1, 10, 25)
        assert tester.calls == [("CHILD1", "ST SLOW_TAP 1")]

    def test_bypass_multi_touch_release_single_widget_focus(self) -> None:
        """Bypass router at multi-touch release single widget focus."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.FAST_TAP, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.route_single_touch(SingleTouch.SLOW_TAP, 2, 10, 25)
        assert tester.calls == [("CHILD1", "ST SLOW_TAP 2")]

    def test_bypass_multi_touch_release_two_widget_focus(self) -> None:
        """Bypass router at multi-touch release two widget focus."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.FAST_TAP, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert tester.route_single_touch(SingleTouch.SLOW_TAP, 2, 10, 75)
        assert tester.calls == [("CHILD2", "ST SLOW_TAP 2")]

    def test_bypass_multi_touch_release_no_widget_focus(self) -> None:
        """Bypass router at multi-touch release no widget focus."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, -10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.FAST_TAP, 2, -10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)
        assert not tester.route_single_touch(SingleTouch.SLOW_TAP, 2, -10, 25)
        assert not tester.calls

    def test_bypass_is_skipped_after_cancel(self) -> None:
        """Bypass router is skipped after cancel."""
        tester = RouterTester()

        tester.route_single_touch(SingleTouch.DOWN, 1, 10, 25)
        tester.route_single_touch(SingleTouch.DOWN, 2, 10, 75)
        tester.route_multi_touch(MultiTouch.POINTER_DOWN)
        tester.route_single_touch(SingleTouch.FAST_TAP, 2, 10, 25)
        tester.route_multi_touch(MultiTouch.POINTER_UP)
        tester.cancel_active_gestures()
        assert not tester.route_single_touch(SingleTouch.SLOW_TAP, 2, 10, 25)
        assert not tester.calls
