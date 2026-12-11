import abc
import dataclasses
from typing import override

from pireader.ui import widget


@dataclasses.dataclass(repr=False, slots=True, weakref_slot=True, eq=False)
class ContextWidgetFactory[T, R](abc.ABC, widget.Widget):
    """Widget that transforms an input context into a output context.

    Subclasses implement :meth:`_create_context`. Use :class:`ContextWidget`
    when the context should pass through unchanged.
    """

    _repr_exclude = ("context_",)

    # --- Init Positional Arguments ---
    name: str = "ContextWidget"

    _: dataclasses.KW_ONLY

    # --- Init Keyword Arguments ---
    context_: dataclasses.InitVar[T]

    # --- Tansformed Context Fields ---
    _context: R = dataclasses.field(init=False)

    @override
    def __post_init__(
        self,
        x: int | widget.AUTO,
        y: int | widget.AUTO,
        width: int | widget.AUTO,
        height: int | widget.AUTO,
        context_: T,
    ) -> None:
        self._context = self._create_context(context_)
        super().__post_init__(x=x, y=y, width=width, height=height)

    @abc.abstractmethod
    def _create_context(self, context: T) -> R:
        """Create the transformed context from an input context."""

    @property
    def context(self) -> R:
        """The transformed context of the widget."""
        return self._context


@dataclasses.dataclass(repr=False, slots=True, weakref_slot=True, eq=False)
class ContextWidget[T](ContextWidgetFactory[T, T]):
    """Widget that exposes its input context unchanged."""

    @override
    def _create_context(self, context: T) -> T:
        return context
