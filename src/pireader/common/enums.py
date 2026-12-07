# pragma: exclude file
"""System-wide enums that support operation."""

import enum

type GestureState = SingleTouchState | MultiTouchState


class SingleTouchState(enum.Enum):
    """Identifiers for the states of single-touch gestures."""

    NO_OP = 0  # Internal use only
    CANCEL = enum.auto()  # For interrupted gestures
    FAST_TAP = enum.auto()  # For tap actions with no tap counts
    SLOW_TAP = enum.auto()  # For double tap, triple tap, etc.
    SWIPE = enum.auto()
    HOLD = enum.auto()
    DRAG = enum.auto()
    DOWN = enum.auto()
    RELEASE = enum.auto()

    @property
    def is_lifecycle_end(self) -> bool:
        """Return whether this state includes a lifecycle-ending flag."""
        terminal_flags = {
            SingleTouchState.CANCEL,
            SingleTouchState.FAST_TAP,
            SingleTouchState.SLOW_TAP,
            SingleTouchState.SWIPE,
            SingleTouchState.RELEASE,
        }
        return self in terminal_flags

    @property
    def bypass_router(self) -> bool:
        """Return whether this state bypasses the router."""
        return self is SingleTouchState.SLOW_TAP

    def matches(self, target: GestureState) -> bool:
        """Return whether this state matches the target state."""
        return self is target


class MultiTouchState(enum.Flag):
    """Bitmask flags tracking combined multi-touch states."""

    NO_OP = 0  # Internal use only

    # Structural tracking flags
    POINTER_DOWN = enum.auto()  # A secondary finger has made contact
    POINTER_UP = enum.auto()  # A secondary finger has left contact
    CANCEL = enum.auto()  # For interrupted gestures

    # Static multi-touch states
    POINTER_HOLD = enum.auto()  # Both fingers are in the HOLD state

    # Active multi-touch transformation states (can be combined via |)
    PAN = enum.auto()
    ZOOM = enum.auto()
    ROTATE = enum.auto()

    # Misc. multi-touch states
    FAST_TAP = enum.auto()  # For tap actions with no tap counts
    SLOW_TAP = enum.auto()  # For double tap, triple tap, etc.
    ANCHOR_TAP = enum.auto()  # One finger is HOLD/DRAG other is FAST TAP
    FLICK = enum.auto()  # Both fingers swiped in one direction

    @property
    def is_lifecycle_end(self) -> bool:
        """Return whether this state includes a lifecycle-ending flag."""
        terminal_flags = (
            MultiTouchState.POINTER_UP
            | MultiTouchState.CANCEL
            | MultiTouchState.FAST_TAP
            | MultiTouchState.SLOW_TAP
            | MultiTouchState.ANCHOR_TAP
            | MultiTouchState.FLICK
        )
        return bool(self & terminal_flags)

    @property
    def bypass_router(self) -> bool:
        """Return whether this state bypasses the router."""
        return MultiTouchState.SLOW_TAP in self

    def matches(self, target: GestureState) -> bool:
        """Return whether this state matches the target state."""
        if not isinstance(target, MultiTouchState):
            return False
        if target is MultiTouchState.NO_OP:
            return self is MultiTouchState.NO_OP
        return target in self


class Direction(enum.Flag):
    """Flags for general directions."""

    LEFT = enum.auto()
    RIGHT = enum.auto()
    UP = enum.auto()
    DOWN = enum.auto()


class Color(enum.IntEnum):
    """The system's supported colors."""

    BLACK = 0
    DARK_GRAY = 85
    LIGHT_GRAY = 170
    WHITE = 255

    def __repr__(self) -> str:
        """Generate a string representation of the object."""
        return f"{self.__class__.__name__}.{self.name}"
