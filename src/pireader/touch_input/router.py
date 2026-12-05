import dataclasses
from typing import TYPE_CHECKING, Literal

from pireader.common import enums, models

if TYPE_CHECKING:
    from pireader.render import widget


type Gesture = models.SingleTouchGesture | models.MultiTouchGesture
_DOWN_STATES = frozenset(
    {enums.SingleTouchState.DOWN, enums.MultiTouchState.POINTER_DOWN}
)
_CANCEL_STATES = frozenset(
    {enums.SingleTouchState.CANCEL, enums.MultiTouchState.CANCEL}
)


def _unwrap_gesture(
    gesture: Gesture | None,
) -> list[models.SingleTouchGesture]:
    """Return the single-touch gestures contained in the gesture."""
    if gesture is None:
        return []

    if isinstance(gesture, models.MultiTouchGesture):
        return [gesture.first, gesture.second]
    return [gesture]


def _make_no_op[T: Gesture](gesture: T) -> T:  # pragma: no cover
    """Replace gesture state with NO_OP."""
    if isinstance(gesture, models.MultiTouchGesture):
        return dataclasses.replace(gesture, state=enums.MultiTouchState.NO_OP)
    return dataclasses.replace(gesture, state=enums.SingleTouchState.NO_OP)


def _make_cancel[T: Gesture](gesture: T) -> T:  # pragma: no cover
    """Replace all gesture states with CANCEL."""
    if isinstance(gesture, models.MultiTouchGesture):
        return dataclasses.replace(
            gesture,
            state=enums.MultiTouchState.CANCEL,
            first=_make_cancel(gesture.first),
            second=_make_cancel(gesture.second),
        )
    return dataclasses.replace(gesture, state=enums.SingleTouchState.CANCEL)


class GestureRouter:
    """Route gestures to focused target widgets based on pointer ownership.

    At most two pointers (fingers) and two target widgets are tracked at once.

    Routing Rules:
      1. Single widget focused (1 pointer): Dispatches single-touch gestures to
         that widget.
      2. Single widget focused (2 pointers): Dispatches a single-touch CANCEL
         for the first pointer, then begins a multi-touch gesture; single-touch
         is ignored.
      3. Two widgets focused (1 pointer each): Dispatches independent
         single-touch gestures to each widget; multi-touch is ignored.
      4. Cancel: Dispatches a matching CANCEL event for each currently active
         gesture stream per rules 1-3.

    """

    def __init__(self, root: widget.Widget) -> None:
        self._root: widget.Widget = root
        self._mode: Literal["NORMAL", "CANCELED", "WAIT"] = "NORMAL"
        self._active_targets: dict[int, widget.Widget] = {}
        self._active_gestures: dict[int, Gesture] = {}
        self._last_gesture: Gesture | None = None

    def cancel_active_gestures(self) -> bool:
        """Cancel active gestures to signal a focus loss to widgets.

        Returns:
          True if the cancellation was handled, otherwise False.

        """
        if not self._active_gestures or self._mode != "NORMAL":
            return False

        # Route multi-touch if present, otherwise route single-touch
        if -1 in self._active_gestures:
            active_gesture = self._active_gestures[-1]
        else:
            active_gesture = next(iter(self._active_gestures.values()))

        handled_cancel = self.route(_make_cancel(active_gesture))
        self._mode = "CANCELED"
        self._active_targets.clear()
        return handled_cancel

    def _record_gesture(self, gesture: Gesture) -> None:
        """Record the active gesture."""
        if isinstance(gesture, models.MultiTouchGesture):
            key = -1
        else:
            key = gesture.start.id

        self._active_gestures[key] = gesture

    def _clean_up_stream(self, gesture: Gesture) -> None:
        """Update active targets and gestures when a gesture lifecycle ends."""
        if (
            not gesture.state.is_lifecycle_end
            or gesture.state in _CANCEL_STATES
        ):
            return

        # Signal to skip subsequent gestures when a multi-touch event on a
        # single- or no-focused widget ends until no fingers remain
        if (
            self._mode == "NORMAL"
            and gesture.state == enums.MultiTouchState.POINTER_UP
            and len(set(self._active_targets.values())) <= 1
        ):
            self._active_targets.clear()
            self._mode = "WAIT"

        current_touches = _unwrap_gesture(gesture)
        endings = [g for g in current_touches if g.state.is_lifecycle_end]
        for single_touch in endings:
            self._active_targets.pop(single_touch.start.id, None)
            self._active_gestures.pop(single_touch.start.id, None)

        if isinstance(gesture, models.MultiTouchGesture):
            self._active_gestures.pop(-1, None)

    def _route_to_targets(self, gesture: Gesture) -> bool:
        """Dispatch a gesture to its active target(s).

        Returns:
          True if any target handled the gesture, otherwise False.

        """
        targets = set(self._active_targets.values())
        if not targets:
            return False

        # Handle multi-touch gestures on a single-focused widget
        if isinstance(gesture, models.MultiTouchGesture) and len(targets) == 1:
            target = targets.pop()
            if gesture.state in _DOWN_STATES:
                cancel = _make_cancel(self._last_gesture or gesture)
                bools = [target.dispatch_gesture(g) for g in (cancel, gesture)]
                handled_focus = any(bools)
            else:
                handled_focus = target.dispatch_gesture(gesture)
            return handled_focus

        # If canceled, dispatch single-touch CANCEL gestures to each focused
        # widget, otherwise, dispatch only fresh single-touch gestures
        current_touches = _unwrap_gesture(gesture)
        if gesture.state in _CANCEL_STATES:
            to_dispatch = current_touches
        else:
            last_touches = _unwrap_gesture(self._last_gesture)
            to_dispatch = [t for t in current_touches if t not in last_touches]

        bools = [
            self._active_targets[touch.start.id].dispatch_gesture(touch)
            for touch in to_dispatch
            if touch.start.id in self._active_targets
        ]
        return any(bools)

    def route(self, gesture: Gesture) -> bool:
        """Route a gesture and return whether a target handled it."""
        if gesture.state.bypass_router and self._mode != "CANCELED":
            return self._root.propagate_gesture(gesture) is not None

        self._record_gesture(gesture)
        if self._mode != "NORMAL":
            self._clean_up_stream(gesture)
            if not self._active_gestures:
                self._mode = "NORMAL"
            return False

        # Record the widget hit by a single-touch DOWN gesture
        if gesture.state == enums.SingleTouchState.DOWN:
            target = self._root.propagate_gesture(_make_no_op(gesture))
            if target is not None:
                # SingleTouchState guarantees single-touch gesture
                self._active_targets[gesture.start.id] = target  # pyright: ignore[reportAttributeAccessIssue]

        # Skip handling single-touch gestures during multi-touch promotion,
        # execpt for CANCEL gestures
        if (
            isinstance(gesture, models.SingleTouchGesture)
            and len(self._active_gestures) > 1
            and gesture.state not in _CANCEL_STATES
        ):
            return False

        handled_gesture = self._route_to_targets(gesture)
        self._clean_up_stream(gesture)
        self._last_gesture = gesture
        return handled_gesture
