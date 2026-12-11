import dataclasses

from pireader.ui import ctx_widget


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True, eq=False)
class BaseCtx:
    """Base context."""

    field1: int
    field2: str


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True, eq=False)
class InheritedCtx(BaseCtx):
    """Context that inherits the base context with an additional field."""

    field3: bool


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True, eq=False)
class ComposedCtx:
    """Context that composes the base context with an additional field."""

    base: BaseCtx
    field3: bool


class BaseTest(ctx_widget.ContextWidgetFactory[BaseCtx, BaseCtx]):
    """Test widget that returns the base context."""

    def _create_context(self, context: BaseCtx) -> BaseCtx:
        return context


class InheritedTest(ctx_widget.ContextWidgetFactory[BaseCtx, InheritedCtx]):
    """Test widget that creates an inherited context."""

    def _create_context(self, context: BaseCtx) -> InheritedCtx:
        return InheritedCtx(
            field1=context.field1, field2=context.field2, field3=True
        )


class CompositionTest(ctx_widget.ContextWidgetFactory[BaseCtx, ComposedCtx]):
    """Test widget that creates a composed context."""

    def _create_context(self, context: BaseCtx) -> ComposedCtx:
        return ComposedCtx(base=context, field3=True)


class TestContextWidgetFactoryContext:
    """ContextWidgetFactory context."""

    def test_base_context_returns_base(self) -> None:
        """Context property returns base context."""
        context = BaseCtx(field1=10, field2="field")
        target = BaseTest(context_=context)

        assert target.context is context
        assert target.context.field1 == 10
        assert target.context.field2 == "field"

    def test_base_context_returns_inherited(self) -> None:
        """Context property returns inherited context."""
        context = BaseCtx(field1=10, field2="field")
        target = InheritedTest(context_=context)

        assert target.context is not context
        assert target.context.field1 == 10
        assert target.context.field2 == "field"
        assert target.context.field3 is True

    def test_base_context_returns_composed(self) -> None:
        """Context property returns composed context."""
        context = BaseCtx(field1=10, field2="field")
        target = CompositionTest(context_=context)

        assert target.context is not context
        assert target.context.base is context
        assert target.context.base.field1 == 10
        assert target.context.base.field2 == "field"
        assert target.context.field3 is True


class TestContextWidgetContext:
    """ContextWidget context."""

    def test_base_context_returns_base(self) -> None:
        """Context property returns base context."""
        context = BaseCtx(field1=10, field2="field")
        target = ctx_widget.ContextWidget(context_=context)

        assert target.context is context
        assert target.context.field1 == 10
        assert target.context.field2 == "field"

    def test_inherited_context_returns_inherited(self) -> None:
        """Context property returns inherited context."""
        context = InheritedCtx(field1=10, field2="field", field3=True)
        target = ctx_widget.ContextWidget(context_=context)

        assert target.context is context
        assert target.context.field1 == 10
        assert target.context.field2 == "field"
        assert target.context.field3 is True

    def test_composed_context_returns_composed(self) -> None:
        """Context property returns composed context."""
        base = BaseCtx(field1=10, field2="field")
        context = ComposedCtx(base=base, field3=True)
        target = ctx_widget.ContextWidget(context_=context)

        assert target.context is context
        assert target.context.base is base
        assert target.context.base.field1 == 10
        assert target.context.base.field2 == "field"
        assert target.context.field3 is True
