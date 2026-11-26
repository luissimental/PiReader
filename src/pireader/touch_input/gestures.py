import contextlib
import dataclasses
import functools
import inspect
import types
import weakref
from typing import (
    TYPE_CHECKING,
    Concatenate,
    Literal,
    Protocol,
    Self,
    TypeAliasType,
    TypeVar,
    Union,
    get_args,
    get_origin,
    overload,
)

from pireader.common import models
lazy from pireader.render import widget

if TYPE_CHECKING:
    from collections.abc import Callable

    from pireader.common import enums

SingleTouch = models.SingleTouchGesture
MultiTouch = models.MultiTouchGesture
Gesture = SingleTouch | MultiTouch
type Widget = widget.Widget
type GestureState = enums.SingleTouchState | enums.MultiTouchState

# --- Public Types ---
type Callback[R: _Return] = _Wrapper[..., R]
type Handler[R: _Return = _Return] = _Wrapper[[Gesture], R]
type CallbackKey = Callable[..., _Return]
type HandlerKey = tuple[
    Callable[..., _Return],
    type[Widget] | weakref.ReferenceType[Widget] | None,
]

type _Return = bool | None
type _TargetType = type | types.UnionType
type _ArgSlots = Literal["RECEIVER", "GESTURE"] | None
type _ReceiverGetter = (
    Callable[[], type[Widget]] | weakref.ReferenceType[Widget]
)
_MAX_PARAMS = 2
_TYPES_WITH_ORIGIN = frozenset({Union, types.UnionType, type})
_HANDLER_BINDINGS: frozendict[
    tuple[_ArgSlots, _ArgSlots],
    Callable[
        [Callable[..., _Return], _ReceiverGetter],
        Callable[[Gesture], _Return],
    ],
] = frozendict(
    {
        ("RECEIVER", "GESTURE"): lambda fn, get_rcv: (
            lambda gest: None if (rcv := get_rcv()) is None else fn(rcv, gest)
        ),
        ("GESTURE", "RECEIVER"): lambda fn, get_rcv: (
            lambda gest: None if (rcv := get_rcv()) is None else fn(gest, rcv)
        ),
        ("RECEIVER", None): lambda fn, get_rcv: (
            lambda _: None if (rcv := get_rcv()) is None else fn(rcv)
        ),
        ("GESTURE", None): lambda fn, _: fn,
        (None, None): lambda fn, _: lambda _: fn(),
    }
)


class _CallbackProtocol[G: Gesture](Protocol):
    """Describe callbacks accepted by the @on_gesture decorator."""

    # --- Signature: (Widget, Gesture) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[T, G], R]
    ) -> _WidgetWrapper[T, [G], R]: ...

    # --- Signature: (Gesture, Widget) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[G, T], R]
    ) -> _Wrapper[[G, T], R]: ...

    # --- Signature: (Widget) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[T], R]
    ) -> _WidgetWrapper[T, [], R]: ...

    # --- Signature: (Gesture) -> Return ---
    @overload
    def __call__[R: _Return](
        self, func: Callable[[G], R]
    ) -> _Wrapper[[G], R]: ...

    # --- Signature: () -> Return ---
    @overload
    def __call__[R: _Return](
        self, func: Callable[[], R]
    ) -> _Wrapper[[], R]: ...

    # --- Decorated with @classmethod ---
    # --- Signature: (type[Widget], Gesture) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[type[T], G], R]
    ) -> _Wrapper[[G], R]: ...

    # --- Signature: (type[Widget]) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[type[T]], R]
    ) -> _Wrapper[[], R]: ...


class _StaticCallbackProtocol[G: Gesture](Protocol):
    """Describe callbacks explicitly marked as static."""

    # --- Signature: (Widget, Gesture) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[T, G], R]
    ) -> _Wrapper[[T, G], R]: ...

    # --- Signature: (Gesture, Widget) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[G, T], R]
    ) -> _Wrapper[[G, T], R]: ...

    # --- Signature: (Widget) -> Return ---
    @overload
    def __call__[T: Widget, R: _Return](
        self, func: Callable[[T], R]
    ) -> _Wrapper[[T], R]: ...

    # --- Signature: (Gesture) -> Return ---
    @overload
    def __call__[R: _Return](
        self, func: Callable[[G], R]
    ) -> _Wrapper[[G], R]: ...

    # --- Signature: () -> Return ---
    @overload
    def __call__[R: _Return](
        self, func: Callable[[], R]
    ) -> _Wrapper[[], R]: ...


@dataclasses.dataclass
class _Wrapper[**P, R: _Return]:
    """Wrap a gesture callback."""

    func: Callable[P, R]
    states: tuple[GestureState, ...]
    _: dataclasses.KW_ONLY
    raw_func: Callable[..., R]
    receiver_: dataclasses.InitVar[type[Widget] | Widget | None] = None
    owner: type[Widget] | None = dataclasses.field(default=None)

    is_classmethod: bool = dataclasses.field(init=False, default=False)
    target_func: Callable[P, R] = dataclasses.field(init=False)
    _receiver_ref: type[Widget] | weakref.ReferenceType[Widget] | None = (
        dataclasses.field(init=False, default=None)
    )
    _is__wrapper__: Literal[True] = dataclasses.field(init=False, default=True)

    def __post_init__(self, receiver_: type[Widget] | Widget | None) -> None:
        functools.update_wrapper(self, self.raw_func)

        self.target_func = self.func
        if isinstance(self.func, classmethod):
            self.target_func = self.func.__func__
            self.is_classmethod = True

        if isinstance(receiver_, type):
            self._receiver_ref = receiver_
        elif receiver_ is not None:
            handlers = receiver_._handlers  # noqa: SLF001

            def on_gc(handler: _Wrapper[P, R]) -> None:
                """Remove handler when widget is garbage collected."""
                with contextlib.suppress(TypeError):
                    handlers.pop(handler.handler_key, None)

            self._receiver_ref = weakref.ref(receiver_, lambda _: on_gc(self))

    @property
    def receiver(self) -> type[Widget] | Widget | None:
        rcv_ref = self._receiver_ref
        if rcv_ref is None or isinstance(rcv_ref, type):
            return rcv_ref
        return rcv_ref()

    @property
    def callback_key(self) -> CallbackKey:  # pragma: no cover
        """Differentiate between original callbacks."""
        return self.raw_func

    @property
    def handler_key(self) -> HandlerKey:
        """Differentiate between bound and unbound normalized callbacks."""
        return (self.raw_func, self._receiver_ref)

    def __set_name__(self, owner: type[Widget] | None, _: str) -> None:
        self.owner = owner

    def __get__(
        self, instance: Widget | None = None, owner: type[Widget] | None = None
    ) -> _Wrapper[P, R]:
        if isinstance(self.func, classmethod):
            new_func = types.MethodType(self.target_func, owner)
            return dataclasses.replace(
                self, func=new_func, receiver_=owner, owner=owner
            )
        if isinstance(self.func, staticmethod) or instance is None:
            return self
        new_func = types.MethodType(self.target_func, instance)
        return dataclasses.replace(
            self, func=new_func, receiver_=instance, owner=owner
        )

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R:
        return self.func(*args, **kwargs)


class _WidgetWrapper[T: Widget, **P, R: _Return](  # pragma: no cover
    _Wrapper[Concatenate[T, P], R]
):
    """Wrap a widget method callback while preserving descriptor binding."""

    # --- Accessed on the class itself (MyClass.method) ---
    @overload
    def __get__(self, instance: None, owner: type[T]) -> Self: ...
    # --- Accessed on the instance (obj.method) ---
    @overload
    def __get__(
        self: _Wrapper[Concatenate[T, P], R], instance: T, owner: type[T]
    ) -> _Wrapper[P, R]: ...
    def __get__(
        self, instance: Widget | None = None, owner: type[Widget] | None = None
    ) -> _Wrapper[..., R]:
        return super().__get__(instance, owner)


# --- Static method typing ---
# --- Single-touch states only accept single-touch callbacks ---
@overload
def on_gesture(
    state: enums.SingleTouchState,
    *states: enums.SingleTouchState,
    static: Literal[True],
) -> _StaticCallbackProtocol[SingleTouch]: ...
# --- Multi-touch states only accept multi-touch callbacks ---
@overload
def on_gesture(
    state: enums.MultiTouchState,
    *states: enums.MultiTouchState,
    static: Literal[True],
) -> _StaticCallbackProtocol[MultiTouch]: ...
# --- Mixed single-touch and multi-touch states only accept mixed gestures ---
@overload
def on_gesture(
    *states: GestureState, static: Literal[True]
) -> _StaticCallbackProtocol[Gesture]: ...


# --- Non-static or @classmethod typing ---
# --- Single-touch states only accept single-touch callbacks ---
@overload
def on_gesture(
    state: enums.SingleTouchState, *states: enums.SingleTouchState
) -> _CallbackProtocol[SingleTouch]: ...
# --- Multi-touch states only accept multi-touch callbacks ---
@overload
def on_gesture(
    state: enums.MultiTouchState, *states: enums.MultiTouchState
) -> _CallbackProtocol[MultiTouch]: ...
# --- Mixed single-touch and multi-touch states only accept mixed gestures ---
@overload
def on_gesture(*states: GestureState) -> _CallbackProtocol[Gesture]: ...


def on_gesture(
    state: GestureState | None = None,
    *states: GestureState,
    static: bool = False,
) -> Callable[[Callable], _Wrapper]:
    """Decorate callback to run when a gesture enters one of the given states.

    The callback is always fired when no states are given. The callback must
    return True to prevent the gesture from dispatching to other widgets.
    Returning False or None will skip widget capture and continue dispatching
    (falling through).

    Set `static=True` for a callback that must not bind to its containing
    widget. This explicit marker preserves the static callback signature for
    type checkers.
    """
    if state:
        states = (state, *states)

    def decorator(func: Callable) -> _Wrapper:
        new_func = func
        if static and not isinstance(func, staticmethod):
            new_func = staticmethod(func)
        return _Wrapper(new_func, states, raw_func=func)

    return decorator


def _adapt_handler[**P, R: _Return](
    func: _Wrapper[P, R],
    receiver: type[Widget] | Widget,
    arg1: _ArgSlots,
    arg2: _ArgSlots,
) -> Callable[[Gesture], _Return]:
    """Return a handler that adapts to the original function's arguments."""
    binder = _HANDLER_BINDINGS.get((arg1, arg2))
    if binder is None:
        msg = f"Invalid argument combination: {arg1!r}, {arg2!r}"
        raise ValueError(msg)

    target_func = func.target_func
    if isinstance(receiver, type):
        adapted = binder(target_func, lambda: receiver)
    else:
        adapted = binder(target_func, weakref.ref(receiver))

    if adapted is not target_func:
        raw_func = func.raw_func
        functools.update_wrapper(adapted, raw_func)
    return adapted


def _handler_factory[**P, R: _Return](
    func: _Wrapper[P, R],
    receiver: type[Widget] | Widget,
    arg1: _ArgSlots = None,
    arg2: _ArgSlots = None,
) -> _Wrapper:
    """Inject a receiver and return a _Wrapper that accepts a gesture."""
    adapted = _adapt_handler(func, receiver, arg1, arg2)

    states = func.states
    if not states:
        return dataclasses.replace(func, func=adapted, receiver_=receiver)

    def state_filtered(gesture: Gesture) -> _Return:
        if gesture.state in states:
            return adapted(gesture)
        return None  # pyright: ignore[reportReturnType]

    raw_fn = func.raw_func
    functools.update_wrapper(state_filtered, raw_fn)
    return dataclasses.replace(func, func=state_filtered, receiver_=receiver)


def normalize_callback[R: _Return](
    func: Callback[R], receiver: Widget
) -> Handler[R | None]:
    """Normalize a callback to inject a widget and accept a gesture.

    Normalizing a bound method from an instance does not inject the receiver.
    If the callback is configured with gesture states, then a state filter is
    applied before dispatching.
    """
    if not isinstance(func, _Wrapper):  # pragma: no cover
        func = _Wrapper(func, (), raw_func=func)

    target_func = func.target_func
    params = list(inspect.signature(target_func).parameters.values())
    len_params = len(params)
    if len_params > _MAX_PARAMS:
        msg = f"Too many parameters. Expected 0, 1, or 2, got {len_params}"
        raise TypeError(msg)

    # Default arguments for non-annotated params
    injectable = type(receiver) if func.is_classmethod else receiver
    annotations = [p.annotation for p in params if p.annotation is not p.empty]
    if len(annotations) != len_params:
        if inspect.ismethod(target_func):  # func is bound with extra param
            return _handler_factory(func, injectable, "GESTURE")
        if len_params == 1:
            return _handler_factory(func, injectable, "RECEIVER")
        if len_params == _MAX_PARAMS:  # pragma: no branch
            return _handler_factory(func, injectable, "RECEIVER", "GESTURE")

    # Find argument order for annotated params
    ordered_args: list[Literal["RECEIVER", "GESTURE"]] = []
    for ann in annotations:
        if _is_param_subclass(ann, widget.Widget):
            ordered_args.append("RECEIVER")
        elif _is_param_subclass(ann, Gesture):
            ordered_args.append("GESTURE")
        else:
            msg = f"Expected a Widget or Gesture subclass parameter, got {ann}"
            raise TypeError(msg)

    return _handler_factory(func, injectable, *ordered_args)


def _get_origin_classes(  # pragma: no cover
    annotation: object,
) -> tuple[type, ...]:
    """Return the classes represented by an annotation."""
    classes = []
    if get_origin(annotation) in _TYPES_WITH_ORIGIN:
        for arg in get_args(annotation):
            classes.extend(_get_origin_classes(arg))
        return tuple(classes)
    if isinstance(annotation, type):
        return (annotation,)
    if isinstance(annotation, TypeAliasType):
        return _get_origin_classes(annotation.__value__)
    return ()


def _get_typevar_classes(  # pragma: no cover
    bound: object,
) -> tuple[type, ...]:
    """Return the classes represented by a type variable bound."""
    if isinstance(bound, type):
        return (bound,)
    if isinstance(bound, TypeAliasType):
        return _get_typevar_classes(bound.__value__)
    return _get_origin_classes(bound)


def _is_param_subclass(  # pragma: no cover
    annotation: object, target: _TargetType
) -> bool:
    """Return whether an annotation is a subclass of the target type."""
    # Unwrap Unions
    origin = get_origin(annotation)
    if origin in _TYPES_WITH_ORIGIN:
        classes = _get_origin_classes(annotation)
        return all(_is_param_subclass(cls, target) for cls in classes)

    # Unwrap TypeVars
    if isinstance(annotation, TypeVar):
        bound = annotation.__bound__
        if bound is not None:
            classes = _get_typevar_classes(bound)
            return all(_is_param_subclass(cls, target) for cls in classes)
        constraints = annotation.__constraints__
        if constraints:
            return all(_is_param_subclass(c, target) for c in constraints)

    # Unwrap TypeAliasTypes
    if isinstance(annotation, TypeAliasType):
        return _is_param_subclass(annotation.__value__, target)

    # Standard class check
    return isinstance(annotation, type) and issubclass(annotation, target)
