import gc
import weakref
from typing import TYPE_CHECKING, Literal

import pytest

from pireader.common import enums, models
from pireader.render import widget
from pireader.touch_input import gestures
from tests import utils

if TYPE_CHECKING:
    import pytest_mock

ST_State = enums.SingleTouchState
MT_State = enums.MultiTouchState
type Widget = widget.Widget
type SingleTouch = models.SingleTouchGesture
type MultiTouch = models.MultiTouchGesture
type Gesture = SingleTouch | MultiTouch


class TestOnGestureDecorator:
    """on_gesture decorator."""

    st_down = utils.new_st_gesture()
    mt_down = utils.new_mt_gesture()
    all_gestures = (st_down, mt_down)

    def test_on_gesture_functions(self) -> None:
        """Callbacks are functions."""
        target = widget.Widget()

        @gestures.on_gesture()
        def widget_gesture_cb(rcv: Widget, gesture: Gesture) -> bool:
            assert rcv is target
            return gesture in self.all_gestures

        @gestures.on_gesture()
        def gesture_widget_cb(gesture: Gesture, rcv: Widget) -> bool:
            assert rcv is target
            return gesture in self.all_gestures

        @gestures.on_gesture()
        def widget_cb(rcv: Widget) -> bool:
            return rcv is target

        @gestures.on_gesture()
        def gesture_cb(gesture: Gesture) -> bool:
            return gesture in self.all_gestures

        @gestures.on_gesture(ST_State.DOWN, MT_State.PAN)
        def empty_cb() -> bool:
            return True

        assert widget_gesture_cb.states == ()
        assert widget_gesture_cb.receiver is None
        assert widget_gesture_cb.owner is None
        assert not widget_gesture_cb.is_classmethod
        assert widget_gesture_cb(target, self.st_down)
        assert widget_gesture_cb(target, self.mt_down)

        assert gesture_widget_cb.states == ()
        assert gesture_widget_cb.receiver is None
        assert gesture_widget_cb.owner is None
        assert not gesture_widget_cb.is_classmethod
        assert gesture_widget_cb(self.st_down, target)
        assert gesture_widget_cb(self.mt_down, target)

        assert widget_cb.states == ()
        assert widget_cb.receiver is None
        assert widget_cb.owner is None
        assert not widget_cb.is_classmethod
        assert widget_cb(target)

        assert gesture_cb.states == ()
        assert gesture_cb.receiver is None
        assert gesture_cb.owner is None
        assert not gesture_cb.is_classmethod
        assert gesture_cb(self.st_down)
        assert gesture_cb(self.mt_down)

        assert empty_cb.states == (ST_State.DOWN, MT_State.PAN)
        assert empty_cb.receiver is None
        assert empty_cb.owner is None
        assert not empty_cb.is_classmethod
        assert empty_cb()

    def test_on_gesture_classmethod_functions(self) -> None:
        """Callbacks are classmethods."""

        @gestures.on_gesture()
        @classmethod
        def widget_gesture_cls(cls: type[Widget], gesture: Gesture) -> bool:
            assert isinstance(cls, type)
            assert cls is widget.Widget
            return gesture in self.all_gestures

        @gestures.on_gesture(ST_State.DOWN, MT_State.PAN)
        @classmethod
        def widget_cls(cls: type[Widget]) -> bool:
            assert isinstance(cls, type)
            return cls is widget.Widget

        assert widget_gesture_cls.states == ()
        assert widget_gesture_cls.receiver is None
        assert widget_gesture_cls.is_classmethod
        with pytest.raises(TypeError):
            widget_gesture_cls(self.st_down)

        assert widget_cls.states == (ST_State.DOWN, MT_State.PAN)
        assert widget_cls.receiver is None
        assert widget_cls.is_classmethod
        with pytest.raises(TypeError):
            widget_cls()

    def test_on_gesture_staticmethod_functions(self) -> None:
        """Callbacks are staticmethods."""
        target = widget.Widget()

        @gestures.on_gesture(static=True)
        @staticmethod
        def widget_gesture_static(rcv: Widget, gesture: Gesture) -> bool:
            assert rcv is target
            return gesture in self.all_gestures

        @gestures.on_gesture(static=True)
        @staticmethod
        def gesture_widget_static(gesture: Gesture, rcv: Widget) -> bool:
            assert rcv is target
            return gesture in self.all_gestures

        @gestures.on_gesture(static=True)
        @staticmethod
        def widget_static(rcv: Widget) -> bool:
            return rcv is target

        @gestures.on_gesture(static=True)
        @staticmethod
        def gesture_static(gesture: Gesture) -> bool:
            return gesture in self.all_gestures

        @gestures.on_gesture(ST_State.DOWN, MT_State.PAN, static=True)
        @staticmethod
        def empty_static() -> bool:
            return True

        @gestures.on_gesture(static=True)
        def empty_non_static() -> bool:
            return True

        assert widget_gesture_static.states == ()
        assert widget_gesture_static.receiver is None
        assert widget_gesture_static.owner is None
        assert not widget_gesture_static.is_classmethod
        assert widget_gesture_static(target, self.st_down)
        assert widget_gesture_static(target, self.mt_down)

        assert gesture_widget_static.states == ()
        assert gesture_widget_static.receiver is None
        assert gesture_widget_static.owner is None
        assert not gesture_widget_static.is_classmethod
        assert gesture_widget_static(self.st_down, target)
        assert gesture_widget_static(self.mt_down, target)

        assert widget_static.states == ()
        assert widget_static.receiver is None
        assert widget_static.owner is None
        assert not widget_static.is_classmethod
        assert widget_static(target)

        assert gesture_static.states == ()
        assert gesture_static.receiver is None
        assert gesture_static.owner is None
        assert not gesture_static.is_classmethod
        assert gesture_static(self.st_down)
        assert gesture_static(self.mt_down)

        assert empty_static.states == (ST_State.DOWN, MT_State.PAN)
        assert empty_static.receiver is None
        assert empty_static.owner is None
        assert not empty_static.is_classmethod
        assert empty_static()

        assert empty_non_static.states == ()
        assert empty_non_static.receiver is None
        assert empty_non_static.owner is None
        assert not empty_non_static.is_classmethod
        assert empty_non_static()

    def test_on_gesture_methods(self) -> None:
        """Callbacks are methods."""
        all_gestures = self.all_gestures

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture()
            def widget_gesture_mt(self, gesture: Gesture) -> bool:
                assert isinstance(self, DecoratedWidget)
                return gesture in all_gestures

            @gestures.on_gesture()
            def widget_mt(self) -> bool:
                return isinstance(self, DecoratedWidget)

            @gestures.on_gesture(ST_State.DOWN, MT_State.PAN)
            def widget_mt_states(self) -> bool:
                return isinstance(self, DecoratedWidget)

        target = DecoratedWidget()

        assert target.widget_gesture_mt.states == ()
        assert target.widget_gesture_mt.receiver is target
        assert target.widget_gesture_mt.owner is DecoratedWidget
        assert not target.widget_gesture_mt.is_classmethod
        assert target.widget_gesture_mt(self.st_down)
        assert target.widget_gesture_mt(self.mt_down)

        assert target.widget_mt.states == ()
        assert target.widget_mt.receiver is target
        assert target.widget_mt.owner is DecoratedWidget
        assert not target.widget_mt.is_classmethod
        assert target.widget_mt()

        assert target.widget_mt_states.states == (ST_State.DOWN, MT_State.PAN)
        assert target.widget_mt_states.receiver is target
        assert target.widget_mt_states.owner is DecoratedWidget
        assert not target.widget_mt_states.is_classmethod
        assert target.widget_mt_states()

        assert DecoratedWidget.widget_gesture_mt.states == ()
        assert DecoratedWidget.widget_gesture_mt.receiver is None
        assert DecoratedWidget.widget_gesture_mt.owner is DecoratedWidget
        assert not DecoratedWidget.widget_gesture_mt.is_classmethod
        assert DecoratedWidget.widget_gesture_mt(target, self.st_down)
        assert DecoratedWidget.widget_gesture_mt(target, self.mt_down)

        assert DecoratedWidget.widget_mt.states == ()
        assert DecoratedWidget.widget_mt.receiver is None
        assert DecoratedWidget.widget_mt.owner is DecoratedWidget
        assert not DecoratedWidget.widget_mt.is_classmethod
        assert DecoratedWidget.widget_mt(target)

        assert DecoratedWidget.widget_mt_states.states == (
            ST_State.DOWN,
            MT_State.PAN,
        )
        assert DecoratedWidget.widget_mt_states.receiver is None
        assert DecoratedWidget.widget_mt_states.owner is DecoratedWidget
        assert not DecoratedWidget.widget_mt_states.is_classmethod
        assert DecoratedWidget.widget_mt_states(target)

    def test_on_gesture_classmethod_methods(self) -> None:
        """Callbacks are classmethod methods."""
        all_gestures = self.all_gestures

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture()
            @classmethod
            def widget_gesture_cls(cls, gesture: Gesture) -> bool:
                assert isinstance(cls, type)
                assert cls is DecoratedWidget
                return gesture in all_gestures

            @gestures.on_gesture()
            @classmethod
            def widget_cls(cls) -> bool:
                assert isinstance(cls, type)
                return cls is DecoratedWidget

            @gestures.on_gesture(ST_State.DOWN, MT_State.PAN)
            @classmethod
            def widget_cls_states(cls) -> bool:
                assert isinstance(cls, type)
                return cls is DecoratedWidget

        target = DecoratedWidget()

        assert target.widget_gesture_cls.states == ()
        assert target.widget_gesture_cls.receiver is DecoratedWidget
        assert target.widget_gesture_cls.owner is DecoratedWidget
        assert not target.widget_gesture_cls.is_classmethod
        assert target.widget_gesture_cls(self.st_down)
        assert target.widget_gesture_cls(self.mt_down)

        assert target.widget_cls.states == ()
        assert target.widget_cls.receiver is DecoratedWidget
        assert target.widget_cls.owner is DecoratedWidget
        assert not target.widget_cls.is_classmethod
        assert target.widget_cls()

        assert target.widget_cls_states.states == (ST_State.DOWN, MT_State.PAN)
        assert target.widget_cls_states.receiver is DecoratedWidget
        assert target.widget_cls_states.owner is DecoratedWidget
        assert not target.widget_cls_states.is_classmethod
        assert target.widget_cls_states()

        assert DecoratedWidget.widget_gesture_cls.states == ()
        assert DecoratedWidget.widget_gesture_cls.receiver is DecoratedWidget
        assert DecoratedWidget.widget_gesture_cls.owner is DecoratedWidget
        assert not DecoratedWidget.widget_gesture_cls.is_classmethod
        assert DecoratedWidget.widget_gesture_cls(self.st_down)
        assert DecoratedWidget.widget_gesture_cls(self.mt_down)

        assert DecoratedWidget.widget_cls.states == ()
        assert DecoratedWidget.widget_cls.receiver is DecoratedWidget
        assert DecoratedWidget.widget_cls.owner is DecoratedWidget
        assert not DecoratedWidget.widget_cls.is_classmethod
        assert DecoratedWidget.widget_cls()

        assert DecoratedWidget.widget_cls_states.states == (
            ST_State.DOWN,
            MT_State.PAN,
        )
        assert DecoratedWidget.widget_cls_states.receiver is DecoratedWidget
        assert DecoratedWidget.widget_cls_states.owner is DecoratedWidget
        assert not DecoratedWidget.widget_cls_states.is_classmethod
        assert DecoratedWidget.widget_cls_states()

    def test_on_gesture_staticmethod_methods(self) -> None:  # noqa: PLR0915
        """Callbacks are staticmethod methods."""
        injected = widget.Widget()

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture(static=True)
            @staticmethod
            def widget_gesture_static(rcv: Widget, gesture: Gesture) -> bool:
                assert rcv is injected
                return gesture in self.all_gestures

            @gestures.on_gesture(static=True)
            @staticmethod
            def gesture_widget_static(gesture: Gesture, rcv: Widget) -> bool:
                assert rcv is injected
                return gesture in self.all_gestures

            @gestures.on_gesture(static=True)
            @staticmethod
            def widget_static(rcv: Widget) -> bool:
                return rcv is injected

            @gestures.on_gesture(static=True)
            @staticmethod
            def gesture_static(gesture: Gesture) -> bool:
                return gesture in self.all_gestures

            @gestures.on_gesture(ST_State.DOWN, MT_State.PAN, static=True)
            @staticmethod
            def empty_static() -> bool:
                return True

        target = DecoratedWidget()

        assert target.widget_gesture_static.states == ()
        assert target.widget_gesture_static.receiver is None
        assert target.widget_gesture_static.owner is DecoratedWidget
        assert not target.widget_gesture_static.is_classmethod
        assert target.widget_gesture_static(injected, self.st_down)
        assert target.widget_gesture_static(injected, self.mt_down)

        assert target.gesture_widget_static.states == ()
        assert target.gesture_widget_static.receiver is None
        assert target.gesture_widget_static.owner is DecoratedWidget
        assert not target.gesture_widget_static.is_classmethod
        assert target.gesture_widget_static(self.st_down, injected)
        assert target.gesture_widget_static(self.mt_down, injected)

        assert target.widget_static.states == ()
        assert target.widget_static.receiver is None
        assert target.widget_static.owner is DecoratedWidget
        assert not target.widget_static.is_classmethod
        assert target.widget_static(injected)

        assert target.gesture_static.states == ()
        assert target.gesture_static.receiver is None
        assert target.gesture_static.owner is DecoratedWidget
        assert not target.gesture_static.is_classmethod
        assert target.gesture_static(self.st_down)
        assert target.gesture_static(self.mt_down)

        assert target.empty_static.states == (ST_State.DOWN, MT_State.PAN)
        assert target.empty_static.receiver is None
        assert target.empty_static.owner is DecoratedWidget
        assert not target.empty_static.is_classmethod
        assert target.empty_static()

        assert DecoratedWidget.widget_gesture_static.states == ()
        assert DecoratedWidget.widget_gesture_static.receiver is None
        assert DecoratedWidget.widget_gesture_static.owner is DecoratedWidget
        assert not DecoratedWidget.widget_gesture_static.is_classmethod
        assert DecoratedWidget.widget_gesture_static(injected, self.st_down)
        assert DecoratedWidget.widget_gesture_static(injected, self.mt_down)

        assert DecoratedWidget.gesture_widget_static.states == ()
        assert DecoratedWidget.gesture_widget_static.receiver is None
        assert DecoratedWidget.gesture_widget_static.owner is DecoratedWidget
        assert not DecoratedWidget.gesture_widget_static.is_classmethod
        assert DecoratedWidget.gesture_widget_static(self.st_down, injected)
        assert DecoratedWidget.gesture_widget_static(self.mt_down, injected)

        assert DecoratedWidget.widget_static.states == ()
        assert DecoratedWidget.widget_static.receiver is None
        assert DecoratedWidget.widget_static.owner is DecoratedWidget
        assert not DecoratedWidget.widget_static.is_classmethod
        assert DecoratedWidget.widget_static(injected)

        assert DecoratedWidget.gesture_static.states == ()
        assert DecoratedWidget.gesture_static.receiver is None
        assert DecoratedWidget.gesture_static.owner is DecoratedWidget
        assert not DecoratedWidget.gesture_static.is_classmethod
        assert DecoratedWidget.gesture_static(self.st_down)
        assert DecoratedWidget.gesture_static(self.mt_down)

        assert DecoratedWidget.empty_static.states == (
            ST_State.DOWN,
            MT_State.PAN,
        )
        assert DecoratedWidget.empty_static.receiver is None
        assert DecoratedWidget.empty_static.owner is DecoratedWidget
        assert not DecoratedWidget.empty_static.is_classmethod
        assert DecoratedWidget.empty_static()

    def test_on_gesture_widget_does_not_leak(self) -> None:
        """Widget reference drops to zero on delete."""

        @gestures.on_gesture()
        def callback() -> None: ...

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture()
            def callback(self) -> None: ...

        target = DecoratedWidget()
        ref = weakref.ref(target)

        target.connect(callback)
        del target
        gc.collect()

        assert ref() is None


class TestNormalizeCallback:
    """normalize_callback function."""

    st_down = utils.new_st_gesture()
    st_drag = utils.new_st_gesture(ST_State.DRAG)
    mt_down = utils.new_mt_gesture()
    all_gestures = (st_down, st_drag, mt_down)

    def test_normalize_functions(self) -> None:
        """Callbacks are functions."""
        target = widget.Widget()

        @gestures.on_gesture(ST_State.DOWN)
        def widget_gesture_cb(rcv: Widget, gesture: SingleTouch) -> bool:
            assert rcv is target
            return gesture is self.st_down

        @gestures.on_gesture(ST_State.DOWN)
        def gesture_widget_cb(gesture: SingleTouch, rcv: Widget) -> bool:
            assert rcv is target
            return gesture is self.st_down

        @gestures.on_gesture(ST_State.DOWN)
        def widget_cb(rcv: Widget) -> bool:
            return rcv is target

        @gestures.on_gesture(ST_State.DOWN)
        def gesture_cb(gesture: SingleTouch) -> bool:
            return gesture is self.st_down

        @gestures.on_gesture(ST_State.DOWN, MT_State.POINTER_DOWN)
        def empty_cb() -> bool:
            return True

        w_g_handler = gestures.normalize_callback(widget_gesture_cb, target)
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        g_w_handler = gestures.normalize_callback(gesture_widget_cb, target)
        assert g_w_handler(self.st_down)
        assert g_w_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(widget_cb, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        g_handler = gestures.normalize_callback(gesture_cb, target)
        assert g_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        empty_handler = gestures.normalize_callback(empty_cb, target)
        assert empty_handler(self.st_down)
        assert empty_handler(self.mt_down)
        assert empty_handler(self.st_drag) is None

    def test_normalize_classmethod_functions(self) -> None:
        """Callbacks are classmethod functions."""
        target = widget.Widget()

        @gestures.on_gesture(ST_State.DOWN)
        @classmethod
        def widget_gesture_cls(cls: type[Widget], gesture: Gesture) -> bool:
            assert isinstance(cls, type)
            assert cls is widget.Widget
            return gesture is self.st_down

        @gestures.on_gesture(ST_State.DOWN, MT_State.POINTER_DOWN)
        @classmethod
        def widget_cls(cls: type[Widget]) -> bool:
            assert isinstance(cls, type)
            return cls is widget.Widget

        w_g_handler = gestures.normalize_callback(widget_gesture_cls, target)
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(widget_cls, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down)
        assert w_handler(self.st_drag) is None

    def test_normalize_staticmethod_functions(self) -> None:
        """Callbacks are staticmethod functions."""
        target = widget.Widget()

        @gestures.on_gesture(ST_State.DOWN, static=True)
        @staticmethod
        def widget_gesture_static(rcv: Widget, gesture: SingleTouch) -> bool:
            assert rcv is target
            return gesture in self.all_gestures

        @gestures.on_gesture(ST_State.DOWN, static=True)
        @staticmethod
        def gesture_widget_static(gesture: SingleTouch, rcv: Widget) -> bool:
            assert rcv is target
            return gesture in self.all_gestures

        @gestures.on_gesture(ST_State.DOWN, static=True)
        @staticmethod
        def widget_static(rcv: Widget) -> bool:
            return rcv is target

        @gestures.on_gesture(ST_State.DOWN, static=True)
        @staticmethod
        def gesture_static(gesture: SingleTouch) -> bool:
            return gesture in self.all_gestures

        @gestures.on_gesture(ST_State.DOWN, MT_State.POINTER_DOWN, static=True)
        @staticmethod
        def empty_static() -> bool:
            return True

        w_g_handler = gestures.normalize_callback(
            widget_gesture_static, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        g_w_handler = gestures.normalize_callback(
            gesture_widget_static, target
        )
        assert g_w_handler(self.st_down)
        assert g_w_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(widget_static, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        g_handler = gestures.normalize_callback(gesture_static, target)
        assert g_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        empty_handler = gestures.normalize_callback(empty_static, target)
        assert empty_handler(self.st_down)
        assert empty_handler(self.mt_down)
        assert empty_handler(self.st_drag) is None

    def test_normalize_methods(self) -> None:
        """Callbacks are methods."""
        st_down = self.st_down

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture(ST_State.DOWN)
            def widget_gesture_mt(self, gesture: SingleTouch) -> bool:
                assert isinstance(self, DecoratedWidget)
                return gesture is st_down

            @gestures.on_gesture(ST_State.DOWN)
            def widget_mt(self) -> bool:
                return isinstance(self, DecoratedWidget)

            @gestures.on_gesture(ST_State.DOWN, MT_State.POINTER_DOWN)
            def widget_mt_states(self) -> bool:
                return isinstance(self, DecoratedWidget)

        target = DecoratedWidget()

        w_g_handler = gestures.normalize_callback(
            target.widget_gesture_mt, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(target.widget_mt, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_handler_states = gestures.normalize_callback(
            target.widget_mt_states, target
        )
        assert w_handler_states(self.st_down)
        assert w_handler_states(self.mt_down)
        assert w_handler_states(self.st_drag) is None

        w_g_handler = gestures.normalize_callback(
            DecoratedWidget.widget_gesture_mt, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(
            DecoratedWidget.widget_mt, target
        )
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_handler_states = gestures.normalize_callback(
            DecoratedWidget.widget_mt_states, target
        )
        assert w_handler_states(self.st_down)
        assert w_handler_states(self.mt_down)
        assert w_handler_states(self.st_drag) is None

    def test_normalize_classmethod_methods(self) -> None:
        """Callbacks are classmethod methods."""

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture(ST_State.DOWN)
            @classmethod
            def widget_gesture_cls(cls, gesture: Gesture) -> bool:
                assert isinstance(cls, type)
                assert cls is DecoratedWidget
                return gesture is self.st_down

            @gestures.on_gesture(ST_State.DOWN)
            @classmethod
            def widget_cls(cls) -> bool:
                assert isinstance(cls, type)
                return cls is DecoratedWidget

            @gestures.on_gesture(ST_State.DOWN, MT_State.POINTER_DOWN)
            @classmethod
            def widget_cls_states(cls) -> bool:
                assert isinstance(cls, type)
                return cls is DecoratedWidget

        target = DecoratedWidget()

        w_g_handler = gestures.normalize_callback(
            target.widget_gesture_cls, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(target.widget_cls, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_handler_states = gestures.normalize_callback(
            target.widget_cls_states, target
        )
        assert w_handler_states(self.st_down)
        assert w_handler_states(self.mt_down)
        assert w_handler_states(self.st_drag) is None

        w_g_handler = gestures.normalize_callback(
            DecoratedWidget.widget_gesture_cls, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(
            DecoratedWidget.widget_cls, target
        )
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_handler_states = gestures.normalize_callback(
            DecoratedWidget.widget_cls_states, target
        )
        assert w_handler_states(self.st_down)
        assert w_handler_states(self.mt_down)
        assert w_handler_states(self.st_drag) is None

    def test_normalize_staticmethod_methods(self) -> None:
        """Callbacks are staticmethod methods."""
        injected = widget.Widget()

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture(ST_State.DOWN, static=True)
            @staticmethod
            def widget_gesture_static(rcv: Widget, gesture: Gesture) -> bool:
                assert rcv is injected
                return gesture in self.all_gestures

            @gestures.on_gesture(ST_State.DOWN, static=True)
            @staticmethod
            def gesture_widget_static(gesture: Gesture, rcv: Widget) -> bool:
                assert rcv is injected
                return gesture in self.all_gestures

            @gestures.on_gesture(ST_State.DOWN, static=True)
            @staticmethod
            def widget_static(rcv: Widget) -> bool:
                return rcv is injected

            @gestures.on_gesture(ST_State.DOWN, static=True)
            @staticmethod
            def gesture_static(gesture: Gesture) -> bool:
                return gesture in self.all_gestures

            @gestures.on_gesture(
                ST_State.DOWN, MT_State.POINTER_DOWN, static=True
            )
            @staticmethod
            def empty_static() -> bool:
                return True

        target = DecoratedWidget()

        w_g_handler = gestures.normalize_callback(
            target.widget_gesture_static, injected
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        g_w_handler = gestures.normalize_callback(
            target.gesture_widget_static, injected
        )
        assert g_w_handler(self.st_down)
        assert g_w_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(target.widget_static, injected)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        g_handler = gestures.normalize_callback(
            target.gesture_static, injected
        )
        assert g_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        empty_handler = gestures.normalize_callback(
            target.empty_static, injected
        )
        assert empty_handler(self.st_down)
        assert empty_handler(self.mt_down)
        assert empty_handler(self.st_drag) is None

        w_g_handler = gestures.normalize_callback(
            DecoratedWidget.widget_gesture_static, injected
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        g_w_handler = gestures.normalize_callback(
            DecoratedWidget.gesture_widget_static, injected
        )
        assert g_w_handler(self.st_down)
        assert g_w_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(
            DecoratedWidget.widget_static, injected
        )
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        g_handler = gestures.normalize_callback(
            DecoratedWidget.gesture_static, injected
        )
        assert g_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        empty_handler = gestures.normalize_callback(
            DecoratedWidget.empty_static, injected
        )
        assert empty_handler(self.st_down)
        assert empty_handler(self.mt_down)
        assert empty_handler(self.st_drag) is None

    def test_normalize_default_parameters(self) -> None:
        """Normalize callback with default params on no annotations."""
        st_down = self.st_down
        injected = widget.Widget()

        @gestures.on_gesture(ST_State.DOWN)
        def widget_gesture_cb(rcv, gesture) -> bool:  # noqa: ANN001
            assert rcv is injected
            return gesture is st_down

        @gestures.on_gesture(ST_State.DOWN)
        def widget_cb(rcv) -> bool:  # noqa: ANN001
            return rcv is injected

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture(ST_State.DOWN)
            def widget_gesture_mt(self, gesture) -> bool:  # noqa: ANN001
                assert isinstance(self, DecoratedWidget)
                return gesture is st_down

            @gestures.on_gesture(ST_State.DOWN)
            def widget_mt(self) -> bool:
                return isinstance(self, DecoratedWidget)

            @gestures.on_gesture(ST_State.DOWN)
            @classmethod
            def widget_gesture_cls(cls, gesture) -> bool:  # noqa: ANN001
                assert isinstance(cls, type)
                assert cls is DecoratedWidget
                return gesture is st_down

            @gestures.on_gesture(ST_State.DOWN)
            @classmethod
            def widget_cls(cls) -> bool:
                assert isinstance(cls, type)
                return cls is DecoratedWidget

            @gestures.on_gesture(ST_State.DOWN)
            @staticmethod
            def widget_gesture_static(rcv, gesture) -> bool:  # noqa: ANN001
                assert rcv is injected
                return gesture is st_down

            @gestures.on_gesture(ST_State.DOWN)
            @staticmethod
            def widget_static(rcv) -> bool:  # noqa: ANN001
                return rcv is injected

        target = DecoratedWidget()

        w_g_handler = gestures.normalize_callback(widget_gesture_cb, injected)
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(widget_cb, injected)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_g_handler = gestures.normalize_callback(
            target.widget_gesture_mt, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(target.widget_mt, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_g_handler = gestures.normalize_callback(
            target.widget_gesture_cls, target
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(target.widget_cls, target)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

        w_g_handler = gestures.normalize_callback(
            target.widget_gesture_static, injected
        )
        assert w_g_handler(self.st_down)
        assert w_g_handler(self.mt_down) is None

        w_handler = gestures.normalize_callback(target.widget_static, injected)
        assert w_handler(self.st_down)
        assert w_handler(self.mt_down) is None

    def test_normalize_too_many_parameters(self) -> None:
        """Raise error on too many parameters."""

        @gestures.on_gesture()  # pyright: ignore[reportArgumentType, reportCallIssue]
        def callback(rcv: Widget, gesture: Gesture, wrong: int) -> None: ...

        with pytest.raises(TypeError, match="Too many parameters"):
            gestures.normalize_callback(callback, widget.Widget())  # pyright: ignore[reportArgumentType]

    def test_normalize_wrong_annotation_type(self) -> None:
        """Raise error on invalid annotation type."""

        @gestures.on_gesture()  # pyright: ignore[reportArgumentType, reportCallIssue]
        def callback(rcv: Widget, gesture: int) -> None: ...

        with pytest.raises(TypeError, match="Expected a Widget or Gesture"):
            gestures.normalize_callback(callback, widget.Widget())  # pyright: ignore[reportArgumentType]

    def test_normalize_mixed_multi_touch_state_types(self) -> None:
        """Normalize callbacks for mixed multi-touch state types."""
        target = widget.Widget()
        pan = utils.new_mt_gesture(MT_State.PAN)
        pan_zoom = utils.new_mt_gesture(MT_State.PAN | MT_State.ZOOM)

        @gestures.on_gesture(MT_State.PAN)
        def pan_callback() -> bool:
            return True

        @gestures.on_gesture(MT_State.PAN | MT_State.ZOOM)
        def pan_zoom_callback() -> bool:
            return True

        @gestures.on_gesture(MT_State.ROTATE)
        def rotate_callback() -> bool:
            return True

        @gestures.on_gesture(MT_State.ROTATE | MT_State.PAN)
        def rotate_pan_callback() -> bool:
            return True

        p_handler = gestures.normalize_callback(pan_callback, target)
        assert p_handler(self.st_down) is None
        assert p_handler(pan)
        assert p_handler(pan_zoom)

        p_z_handler = gestures.normalize_callback(pan_zoom_callback, target)
        assert p_z_handler(self.st_down) is None
        assert p_z_handler(pan) is None
        assert p_z_handler(pan_zoom)

        r_handler = gestures.normalize_callback(rotate_callback, target)
        assert r_handler(self.st_down) is None
        assert r_handler(pan) is None
        assert r_handler(pan_zoom) is None

        r_p_handler = gestures.normalize_callback(rotate_pan_callback, target)
        assert r_p_handler(self.st_down) is None
        assert r_p_handler(pan) is None
        assert r_p_handler(pan_zoom) is None


@pytest.mark.parametrize(
    ("arg1", "arg2"), [("RECEIVER", "RECEIVER"), ("GESTURE", "GESTURE")]
)
def test_adapt_handler_invalid_arg_combination(
    mocker: pytest_mock.MockerFixture,
    arg1: Literal["RECEIVER", "GESTURE"],
    arg2: Literal["RECEIVER", "GESTURE"],
) -> None:
    """Argument combination is invalid."""
    with pytest.raises(ValueError, match="Invalid argument combination"):
        gestures._adapt_handler(mocker.Mock(), mocker.Mock(), arg1, arg2)
