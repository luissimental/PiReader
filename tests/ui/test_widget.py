from typing import TYPE_CHECKING
from unittest import mock

import pytest

from pireader.common import enums, models
from pireader.touch_input import gestures
from pireader.ui import widget
from tests import utils

if TYPE_CHECKING:
    import pytest_mock

AUTO = widget.AUTO


@pytest.fixture
def mock_paint(mocker: pytest_mock.MockerFixture) -> pytest_mock.MockType:
    """Mock paint module."""
    return mocker.patch("pireader.ui.widget.paint")


class TestWidgetProperties:
    """Widget properties."""

    def test_parent_property_gets_none(self) -> None:
        """Parent property returns None when there is no parent."""
        root = widget.Widget()

        assert root.parent is None

    def test_parent_property_gets_parent(self) -> None:
        """Parent property returns parent."""
        root = widget.Widget()
        child = widget.Widget()
        child._set_parent(root)

        assert child.parent is root

    def test_children_property_returns_copy(self) -> None:
        """Children property returns a copy list."""
        children = [widget.Widget(), widget.Widget(), widget.Widget()]
        root = widget.Widget()
        root._children = children

        assert root.children is not children
        assert root.children == children

    def test_init_x_property_returns_value(self) -> None:
        """Init x property returns value."""
        root = widget.Widget()
        root._init_x = 10

        assert root.init_x == 10

    def test_init_y_property_returns_value(self) -> None:
        """Init y property returns value."""
        root = widget.Widget()
        root._init_y = 10

        assert root.init_y == 10

    def test_init_width_property_returns_value(self) -> None:
        """Init width property returns value."""
        root = widget.Widget()
        root._init_w = 10

        assert root.init_width == 10

    def test_init_height_property_returns_value(self) -> None:
        """Init height property returns value."""
        root = widget.Widget()
        root._init_h = 10

        assert root.init_height == 10

    def test_desired_pos_property_returns_value(self) -> None:
        """Desired pos property returns value."""
        pos = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._desired_pos = pos

        assert root.desired_pos is pos

    def test_desired_size_property_returns_value(self) -> None:
        """Desired size property returns value."""
        size = models.Size(10.0, 15.0)
        root = widget.Widget()
        root._desired_size = size

        assert root.desired_size is size

    def test_layout_pos_property_returns_value(self) -> None:
        """Layout pos property returns value."""
        pos = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._layout_pos = pos

        assert root.layout_pos is pos

    def test_layout_size_property_returns_value(self) -> None:
        """Layout size property returns value."""
        size = models.Size(10.0, 15.0)
        root = widget.Widget()
        root._layout_size = size

        assert root.layout_size is size

    def test_offset_property_returns_value(self) -> None:
        """Offset property returns value."""
        offset = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._offset = offset

        assert root.offset is offset

    def test_offset_x_property_returns_value(self) -> None:
        """Offset x property returns value."""
        offset = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._offset = offset

        assert root.offset_x == 10.0

    def test_offset_x_property_sets_value(self) -> None:
        """Offset x property sets value."""
        root = widget.Widget()

        root.offset_x = 10.0

        assert root._offset.x == 10.0

    def test_offset_y_property_returns_value(self) -> None:
        """Offset y property returns value."""
        offset = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._offset = offset

        assert root.offset_y == 15.0

    def test_offset_y_property_sets_value(self) -> None:
        """Offset y property sets value."""
        root = widget.Widget()

        root.offset_y = 15.0

        assert root._offset.y == 15.0

    def test_pivot_property_returns_value(self) -> None:
        """Pivot property returns value."""
        pivot = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._pivot = pivot

        assert root.pivot is pivot

    def test_pivot_x_property_returns_value(self) -> None:
        """Pivot x property returns value."""
        pivot = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._pivot = pivot

        assert root.pivot_x == 10.0

    def test_pivot_x_property_sets_value(self) -> None:
        """Pivot x property sets value."""
        root = widget.Widget()

        root.pivot_x = 10.0

        assert root._pivot.x == 10.0

    def test_pivot_y_property_returns_value(self) -> None:
        """Pivot y property returns value."""
        pivot = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._pivot = pivot

        assert root.pivot_y == 15.0

    def test_pivot_y_property_sets_value(self) -> None:
        """Pivot y property sets value."""
        root = widget.Widget()

        root.pivot_y = 15.0

        assert root._pivot.y == 15.0

    def test_scale_property_returns_scale_factors(self) -> None:
        """Scale property returns both scale x and y."""
        root = widget.Widget()
        root._scale = models.Vector2D(1.5, 2.5)

        scale_x, scale_y = root.scale

        assert scale_x == 1.5
        assert scale_y == 2.5

    def test_scale_property_sets_both_scale_factors(self) -> None:
        """Scale property sets both scale x and y."""
        root = widget.Widget()
        root.scale = 1.5

        scale_x, scale_y = root._scale

        assert scale_x == 1.5
        assert scale_y == 1.5

    def test_scale_x_property_returns_value(self) -> None:
        """Scale x property returns value."""
        scale = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._scale = scale

        assert root.scale_x == 10.0

    def test_scale_x_property_sets_value(self) -> None:
        """Scale x property sets value."""
        root = widget.Widget()

        root.scale_x = 10.0

        assert root._scale.x == 10.0

    def test_scale_y_property_returns_value(self) -> None:
        """Scale y property returns value."""
        scale = models.Vector2D(10.0, 15.0)
        root = widget.Widget()
        root._scale = scale

        assert root.scale_y == 15.0

    def test_scale_y_property_sets_value(self) -> None:
        """Scale y property sets value."""
        root = widget.Widget()

        root.scale_y = 15.0

        assert root._scale.y == 15.0

    def test_rotation_property_returns_value(self) -> None:
        """Rotation property returns value."""
        root = widget.Widget()
        root._rotation = -45.0

        assert root.rotation == -45.0

    def test_rotation_property_sets_value(self) -> None:
        """Rotation property sets value."""
        root = widget.Widget()

        root.rotation = -45.0

        assert root._rotation == -45.0

    def test_widget_origin_property_returns_origin(self) -> None:
        """Widget origin property returns local top-left in screen coords."""
        root = widget.Widget()
        root._offset = models.Vector2D(10.0, 15.0)

        x, y = root.widget_origin

        assert x == pytest.approx(10.0)
        assert y == pytest.approx(15.0)

    def test_style_property_returns_value(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Style property returns value."""
        mock_style = mocker.Mock()
        root = widget.Widget()
        root._style = mock_style

        assert root.style is mock_style

    def test_style_property_sets_value(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Style property sets value."""
        mock_style = mocker.Mock()
        root = widget.Widget()

        root.style = mock_style

        assert root._style is mock_style

    def test_layout_property_returns_value(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Layout property returns value."""
        mock_layout = mocker.Mock()
        root = widget.Widget()
        root._layout = mock_layout

        assert root.layout is mock_layout

    def test_layout_property_sets_value(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Layout property sets value."""
        mock_layout = mocker.Mock()
        root = widget.Widget()

        root.layout = mock_layout

        assert root._layout is mock_layout

    def test_z_index_property_returns_value(self) -> None:
        """Z index property returns value."""
        root = widget.Widget()
        root._z_index = 10

        assert root.z_index == 10

    def test_z_index_property_sets_value(self) -> None:
        """Z index property sets value."""
        root = widget.Widget()

        root.z_index = 10
        assert root._z_index == 10

    def test_render_order_property_returns_copy(self) -> None:
        """Render order property returns a copy list."""
        render_order = [widget.Widget(), widget.Widget(), widget.Widget()]
        root = widget.Widget()
        root._render_order = render_order

        assert root.render_order is not render_order
        assert root.render_order == render_order

    def test_handlers_property_returns_copy(self) -> None:
        """Handlers property returns a copied dict."""
        handlers = {1: object(), 2: object(), 3: object()}
        root = widget.Widget()
        root._handlers = handlers  # pyright: ignore[reportAttributeAccessIssue]

        assert root.handlers is not handlers
        assert root.handlers == handlers


class TestWidgetHierarchy:
    """Widget Hierarchy."""

    def test_add_child_sets_parent(self) -> None:
        """Adding a child sets its parent."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()

        root.add_child(child)

        assert root.parent is None
        assert len(root._children) == 1
        assert len(root._render_order) == 1

        assert child in root._children
        assert child in root._render_order
        assert child.parent is root
        assert len(child._children) == 0
        assert len(child._render_order) == 0

    def test_add_child_measures_and_arranges(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Adding a child measures and arranges the parent."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        measure = mocker.patch.object(root, "measure")
        arrange = mocker.patch.object(root, "arrange")

        root.add_child(child)

        measure.assert_called_once_with()
        arrange.assert_called_once_with()

    def test_add_child_reparents_widget(self) -> None:
        """Adding a child with a parent reparents the widget."""
        root1 = widget.Widget(width=100, height=100)
        root2 = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root1._children = [child]
        root1._render_order = [child]
        child._set_parent(root1)

        root2.add_child(child)

        assert root1.parent is None
        assert len(root1._children) == 0
        assert len(root1._render_order) == 0

        assert root2.parent is None
        assert len(root2._children) == 1
        assert len(root2._render_order) == 1

        assert child in root2._children
        assert child in root2._render_order
        assert child.parent is root2
        assert len(child._children) == 0
        assert len(child._render_order) == 0

    def test_add_child_when_parent_is_self(self) -> None:
        """Adding a child whose parent is self moves to end of children."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        root._render_order = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)

        root.add_child(child1)

        assert root.parent is None
        assert child1.parent is root
        assert child2.parent is root
        assert root._children == [child2, child1]
        assert root._render_order == [child1, child2]

    def test_add_child_raises_error_on_self(self) -> None:
        """Attempt to add self as a child."""
        root = widget.Widget(width=100, height=100)

        with pytest.raises(ValueError, match="Cannot add widget"):
            root.add_child(root)

        assert root.parent is None
        assert len(root._children) == 0
        assert len(root._render_order) == 0

    def test_add_child_raises_error_on_is_ancestor(self) -> None:
        """Attempt to add child that results in circular tree."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root._children = [child]
        root._render_order = [child]
        child._set_parent(root)

        with pytest.raises(ValueError, match="Cannot add ancestor"):
            child.add_child(root)

        assert root.parent is None
        assert len(root._children) == 1
        assert len(root._render_order) == 1

        assert child in root._children
        assert child in root._render_order
        assert child.parent is root
        assert len(child._children) == 0
        assert len(child._render_order) == 0

    def test_insert_child_inserts_at_index(self) -> None:
        """Insert child inserts child at index and appends to render order."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        root._render_order = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)

        new_child = widget.Widget()
        root.insert_child(1, new_child)

        assert root._children == [child1, new_child, child2]
        assert root._render_order == [child1, child2, new_child]

    def test_move_child_reorders_child_at_index(self) -> None:
        """Move child reorders child at index and preserves render order."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        child3 = widget.Widget()
        root._children = [child1, child2, child3]
        root._render_order = [child3, child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)
        child3._set_parent(root)

        root.move_child(1, child3)

        assert root._children == [child1, child3, child2]
        assert root._render_order == [child3, child1, child2]

    def test_move_child_at_index_negative_one(self) -> None:
        """Move child at index -1 moves to end of children."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        child3 = widget.Widget()
        root._children = [child1, child2, child3]
        root._render_order = [child3, child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)
        child3._set_parent(root)

        root.move_child(-1, child1)

        assert root._children == [child2, child3, child1]
        assert root._render_order == [child3, child1, child2]

    def test_move_child_clamps_large_negative_index(self) -> None:
        """Move child at large negative index clamps at zero."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        child3 = widget.Widget()
        root._children = [child1, child2, child3]
        root._render_order = [child3, child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)
        child3._set_parent(root)

        root.move_child(-999, child3)

        assert root._children == [child3, child1, child2]
        assert root._render_order == [child3, child1, child2]

    def test_move_child_clamps_large_positive_index(self) -> None:
        """Move child at large positive index clamps at len(children) - 1."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        child3 = widget.Widget()
        root._children = [child1, child2, child3]
        root._render_order = [child3, child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)
        child3._set_parent(root)

        root.move_child(999, child1)

        assert root._children == [child2, child3, child1]
        assert root._render_order == [child3, child1, child2]

    def test_move_child_measures_and_arranges(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Moving a child measures and arranges the parent."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        root._render_order = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)
        measure = mocker.patch.object(root, "measure")
        arrange = mocker.patch.object(root, "arrange")

        root.move_child(-1, child1)

        measure.assert_called_once_with()
        arrange.assert_called_once_with()

    def test_move_child_skips_measure_and_arrange(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Moving a child skips measure and arrange when not moved."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        root._render_order = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)
        measure = mocker.patch.object(root, "measure")
        arrange = mocker.patch.object(root, "arrange")

        root.move_child(0, child1)

        measure.assert_not_called()
        arrange.assert_not_called()

    def test_move_child_raises_error_on_not_a_child(self) -> None:
        """Attempt to move a widget that is not a child."""
        root1 = widget.Widget(width=100, height=100)
        root2 = widget.Widget(width=100, height=100)

        with pytest.raises(ValueError, match="not a child"):
            root1.move_child(0, root2)

        assert root1.parent is None
        assert len(root1._children) == 0
        assert len(root1._render_order) == 0

        assert root2.parent is None
        assert len(root2._children) == 0
        assert len(root2._render_order) == 0

    def test_remove_child_successfully(self) -> None:
        """Set parent to None and remove from children list."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root._children = [child]
        root._render_order = [child]
        child._set_parent(root)

        root.remove_child(child)

        assert root.parent is None
        assert len(root._children) == 0
        assert len(root._render_order) == 0

        assert child.parent is None
        assert len(child._children) == 0
        assert len(child._render_order) == 0

    def test_remove_child_measures_and_arranges(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Removing a child measures and arranges the parent."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root._children = [child]
        root._render_order = [child]
        child._set_parent(root)
        measure = mocker.patch.object(root, "measure")
        arrange = mocker.patch.object(root, "arrange")

        root.remove_child(child)

        measure.assert_called_once_with()
        arrange.assert_called_once_with()

    def test_remove_child_raises_error_on_not_a_child(self) -> None:
        """Attempt to remove a widget that is not a child."""
        root1 = widget.Widget(width=100, height=100)
        root2 = widget.Widget(width=100, height=100)

        with pytest.raises(ValueError, match="not a child"):
            root1.remove_child(root2)

        assert root1.parent is None
        assert len(root1._children) == 0
        assert len(root1._render_order) == 0

        assert root2.parent is None
        assert len(root2._children) == 0
        assert len(root2._render_order) == 0

    def test_clear_children_removes_all_widgets(self) -> None:
        """Clearing all children removes their parent."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)

        root.clear_children()

        assert root.parent is None
        assert len(root._children) == 0
        assert len(root._render_order) == 0

        assert child1.parent is None
        assert len(child1._children) == 0
        assert len(child1._render_order) == 0

        assert child2.parent is None
        assert len(child2._children) == 0
        assert len(child2._render_order) == 0

    def test_clear_children_measures_and_arranges(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Removing a child measures and arranges the parent."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root._children = [child]
        root._render_order = [child]
        child._set_parent(root)
        measure = mocker.patch.object(root, "measure")
        arrange = mocker.patch.object(root, "arrange")

        root.clear_children()

        measure.assert_called_once_with()
        arrange.assert_called_once_with()

    def test_is_ancestor_of_returns_expected_bool(self) -> None:
        """Widget is or is not an ancestor of another."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        grandchild = widget.Widget()
        root._children = [child]
        root._render_order = [child]
        child._children = [grandchild]
        child._render_order = [grandchild]
        child._set_parent(root)
        grandchild._set_parent(child)

        assert root.is_ancestor_of(child)
        assert root.is_ancestor_of(grandchild)
        assert child.is_ancestor_of(grandchild)

        assert not root.is_ancestor_of(root)
        assert not child.is_ancestor_of(child)
        assert not child.is_ancestor_of(root)
        assert not grandchild.is_ancestor_of(grandchild)
        assert not grandchild.is_ancestor_of(child)
        assert not grandchild.is_ancestor_of(root)


class TestWidgetLayoutPass:
    """Widget Layout Pass."""

    def test_update_layout_persists_inputs_through_parent_layout(self) -> None:
        """Updating explicit inputs survives the next parent layout pass."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root.add_child(child)

        child.update_layout(x=10, height=20)

        assert child.init_x == 10
        assert child.init_width is AUTO
        assert child.layout_pos.x == 10
        assert child.layout_size == models.Size(100, 20)

    def test_update_layout_can_restore_auto(self) -> None:
        """Setting an input to AUTO returns it to automatic layout."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget(width=20, height=30)
        root.add_child(child)

        child.update_layout(width=AUTO)

        assert child.init_width is AUTO
        assert child.layout_size.width == 100

    def test_update_layout_skips_measure_and_arrange(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Attempting to update layout with no changes has no effect."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget(x=0, y=10, width=20, height=30)
        root.add_child(child)
        spy_measure = mocker.spy(root, "measure")
        spy_arrange = mocker.spy(root, "arrange")

        child.update_layout(x=0, y=10, width=20, height=30)

        spy_measure.assert_not_called()
        spy_arrange.assert_not_called()
        assert child.init_x == 0
        assert child.init_y == 10
        assert child.init_width == 20
        assert child.init_height == 30


class TestWidgetMeasure:
    """Widget measure."""

    @pytest.mark.parametrize(
        ("init_x", "init_y"),
        [(AUTO, AUTO), (10, AUTO), (AUTO, 5), (10, 5)],
    )
    def test_measure_sets_desired_position(
        self, init_x: int | AUTO, init_y: int | AUTO
    ) -> None:
        """Set x and y to 0.0 if init values are None."""
        root = widget.Widget(x=init_x, y=init_y)

        root.measure(100.0, 100.0)

        assert root._desired_pos.x == 0.0 if init_x is AUTO else init_x
        assert root._desired_pos.y == 0.0 if init_y is AUTO else init_y

    def test_measure_prioritizes_explicit_size(self) -> None:
        """Explicit widget size is preferred."""
        root = widget.Widget(width=100, height=50)

        root.measure(10.0, 20.0)

        assert root._desired_size.width == 100.0
        assert root._desired_size.height == 50.0

    def test_measure_prioritizes_available_size(self) -> None:
        """Available size is preferred when widget size is auto."""
        root = widget.Widget()

        root.measure(10.0, 20.0)

        assert root._desired_size.width == 10.0
        assert root._desired_size.height == 20.0

    def test_measure_prioritizes_parent_layout_size(self) -> None:
        """Parent layout size is preferred when nothing else is defined."""
        root = widget.Widget()
        child = widget.Widget()
        root._children = [child]
        child._set_parent(root)
        root._layout_size = models.Size(100.0, 50.0)

        child.measure()

        assert child._desired_size.width == 100.0
        assert child._desired_size.height == 50.0

    def test_measure_raises_error_on_missing_dimensions(self) -> None:
        """Measure raises error when dimensions are not defined."""
        root = widget.Widget()

        with pytest.raises(ValueError, match="define a width"):
            root.measure(AUTO, 20.0)

        with pytest.raises(ValueError, match="define a height"):
            root.measure(10.0, AUTO)

    def test_measure_sets_children_desired_positions(self) -> None:
        """Child widgets have desired positions set."""
        root = widget.Widget()
        child = widget.Widget(x=10, y=5)
        root._children = [child]
        child._set_parent(root)

        root.measure(100.0, 50.0)

        assert child._desired_pos.x == 10.0
        assert child._desired_pos.y == 5.0

    def test_measure_sets_children_desired_sizes(self) -> None:
        """Child widgets have desired sizes set."""
        root = widget.Widget()
        child = widget.Widget()
        root._children = [child]
        child._set_parent(root)

        root.measure(100.0, 50.0)

        assert child._desired_size.width == 100.0
        assert child._desired_size.height == 50.0


class TestWidgetArrange:
    """Widget arrange."""

    @pytest.mark.parametrize(
        ("final_x", "final_y"),
        [(AUTO, AUTO), (10.0, AUTO), (AUTO, 5.0), (10.0, 5.0)],
    )
    def test_arrange_sets_layout_position(
        self, final_x: float | AUTO, final_y: float | AUTO
    ) -> None:
        """Set layout position to final position if defined."""
        root = widget.Widget()
        root._desired_pos = models.Vector2D(100.0, 50.0)

        root.arrange(final_x, final_y)

        assert root._layout_pos.x == 100.0 if final_x is AUTO else final_x
        assert root._layout_pos.y == 50.0 if final_y is AUTO else final_y

    @pytest.mark.parametrize(
        ("final_w", "final_h"),
        [(AUTO, AUTO), (10.0, AUTO), (AUTO, 5.0), (10.0, 5.0)],
    )
    def test_arrange_sets_layout_size(
        self, final_w: float | AUTO, final_h: float | AUTO
    ) -> None:
        """Set layout size to final size if defined."""
        root = widget.Widget()
        root._desired_size = models.Size(100.0, 50.0)

        root.arrange(final_w=final_w, final_h=final_h)

        assert root._layout_size.width == 100.0 if final_w is AUTO else final_w
        assert root._layout_size.height == 50.0 if final_h is AUTO else final_h

    def test_arrange_sets_children_layout_positions(self) -> None:
        """Child widgets have layout positions set to desired pos."""
        root = widget.Widget()
        child = widget.Widget()
        root._children = [child]
        child._set_parent(root)
        child._desired_pos = models.Vector2D(100.0, 50.0)

        root.arrange()

        assert child._layout_pos.x == 100.0
        assert child._layout_pos.y == 50.0

    def test_arrange_sets_children_layout_sizes(self) -> None:
        """Child widgets have layout sizes set to desired sizes."""
        root = widget.Widget()
        child = widget.Widget()
        root._children = [child]
        child._set_parent(root)
        child._desired_size = models.Size(100.0, 50.0)

        root.arrange()

        assert child._layout_size.width == 100.0
        assert child._layout_size.height == 50.0


class TestWidgetPaintPass:
    """Widget Paint Pass."""

    def test_z_order_returns_sorted_render_order(self) -> None:
        """Z order returns a sorted render_order by z-index."""
        child1 = widget.Widget()
        child2 = widget.Widget()
        child3 = widget.Widget()
        child1._z_index = 1
        child2._z_index = 1
        child3._z_index = 0
        render_order = [child1, child2, child3]
        root = widget.Widget()
        root._render_order = render_order

        assert root.get_z_order() is not render_order
        assert root.get_z_order() == [child3, child1, child2]

    def test_bring_to_front_moves_to_end(self) -> None:
        """Bringing to front moves to end of parent render order."""
        root = widget.Widget()
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        root._render_order = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)

        child1.bring_to_front()
        assert root._render_order == [child2, child1]

        child1.bring_to_front()
        assert root._render_order == [child2, child1]

    def test_bring_to_front_skips_on_no_parent(self) -> None:
        """Bringing to front is skipped when widget has no parent."""
        root = widget.Widget()
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child1, child2]
        root._render_order = [child1, child2]
        child1._set_parent(root)
        child2._set_parent(root)

        root.bring_to_front()
        assert root._render_order == [child1, child2]

    def test_send_to_back_moves_to_beginning(self) -> None:
        """Sending to back moves to beginning of parent render order."""
        root = widget.Widget()
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child2, child1]
        root._render_order = [child2, child1]
        child1._set_parent(root)
        child2._set_parent(root)

        child1.send_to_back()
        assert root._render_order == [child1, child2]

        child1.send_to_back()
        assert root._render_order == [child1, child2]

    def test_send_to_back_skips_on_no_parent(self) -> None:
        """Sending to back is skipped when widget has no parent."""
        root = widget.Widget()
        child1 = widget.Widget()
        child2 = widget.Widget()
        root._children = [child2, child1]
        root._render_order = [child2, child1]
        child1._set_parent(root)
        child2._set_parent(root)

        root.send_to_back()
        assert root._render_order == [child2, child1]


class TestWidgetRenderLocal:
    """Widget render_local."""

    def test_render_local_gets_image(
        self,
        mocker: pytest_mock.MockerFixture,
        mock_paint: pytest_mock.MockType,
    ) -> None:
        """Return image on size, style, and layout constraints."""
        mock_style = mocker.Mock()
        mock_layout = mocker.Mock()
        root = widget.Widget()
        root._style = mock_style
        root._layout_size = models.Size(100.0, 50.0)
        root.layout = mock_layout

        result = root.render_local()

        mock_paint.get_widget_image.assert_called_once_with(
            (100.0, 50.0), mock_style, mock_layout
        )
        assert result is mock_paint.get_widget_image.return_value

    @pytest.mark.parametrize(
        ("width", "height"), [(0.0, 0.0), (100.0, 0.0), (0.0, 50.0)]
    )
    def test_render_local_skips_on_size_constraints(
        self,
        mocker: pytest_mock.MockerFixture,
        mock_paint: pytest_mock.MockType,
        width: float,
        height: float,
    ) -> None:
        """Return None when width or height are 0 or less."""
        root = widget.Widget()
        root._style = mocker.Mock()
        root._layout_size = models.Size(width, height)
        root.layout = mocker.Mock()

        result = root.render_local()

        mock_paint.get_widget_image.assert_not_called()
        assert result is None

    def test_render_local_skips_on_style_and_layout_being_none(
        self, mock_paint: pytest_mock.MockType
    ) -> None:
        """Return None when style and layout are None."""
        root = widget.Widget()
        root._layout_size = models.Size(100.0, 50.0)

        result = root.render_local()

        mock_paint.get_widget_image.assert_not_called()
        assert result is None


class TestWidgetRenderGlobal:
    """Widget render_global."""

    def test_render_global_resets_screen(
        self,
        mocker: pytest_mock.MockerFixture,
        mock_paint: pytest_mock.MockType,
    ) -> None:
        """Render global resets screen when desired."""
        mock_screen = mocker.Mock()
        root = widget.Widget()

        root.render_global(mock_screen, reset_screen=True)

        mock_paint.reset_screen.assert_called_once_with(mock_screen)

    def test_render_global_draws_local_image(
        self,
        mocker: pytest_mock.MockerFixture,
        mock_paint: pytest_mock.MockType,
    ) -> None:
        """Render global pastes the image onto the screen."""
        root = widget.Widget()
        mocker.patch.object(root, "render_local")

        root.render_global(mocker.Mock())

        mock_paint.draw_screen.assert_called_once()

    def test_render_global_skips_drawing_on_no_local_image(
        self,
        mocker: pytest_mock.MockerFixture,
        mock_paint: pytest_mock.MockType,
    ) -> None:
        """Render global does not paste on screen when local image is None."""
        root = widget.Widget()
        mocker.patch.object(root, "render_local", return_value=None)

        root.render_global(mocker.Mock())

        mock_paint.draw_screen.assert_not_called()

    def test_render_global_draws_children(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Render global draws children local image."""
        mock_screen = mocker.Mock()
        root = widget.Widget()
        child = widget.Widget()
        root._children = [child]
        root._render_order = [child]
        child._set_parent(root)
        spy_render_child = mocker.spy(child, "render_global")

        root.render_global(mock_screen)

        spy_render_child.assert_called_once_with(mock_screen)

    def test_render_global_draws_z_order(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Render global draws z-ordered children."""
        mock_screen = mocker.Mock()
        root = widget.Widget()
        child1 = widget.Widget()
        child2 = widget.Widget()
        child3 = widget.Widget()
        root._children = [child1, child2, child3]
        root._render_order = [child2, child1, child3]
        child1._set_parent(root)
        child2._set_parent(root)
        child3._set_parent(root)
        spy_render_global = mocker.spy(widget.Widget, "render_global")

        root.render_global(mock_screen)

        calls = [
            mock.call(root, mock_screen),
            mock.call(child2, mock_screen),
            mock.call(child1, mock_screen),
            mock.call(child3, mock_screen),
        ]
        spy_render_global.assert_has_calls(calls)


class TestWidgetGetLocalTransform:
    """Widget get_local_transform."""

    def test_local_identity_transform(self) -> None:
        """No transformations occurred."""
        root = widget.Widget()

        mat = root.get_local_transform()

        assert mat.data == pytest.approx([1, 0, 0, 0, 1, 0])

    def test_local_translation_transform(self) -> None:
        """Layout position and offsets translate the widget."""
        root = widget.Widget()
        root._layout_pos = models.Vector2D(10.0, 20.0)
        root._offset = models.Vector2D(3.0, 4.0)

        mat = root.get_local_transform()

        assert mat.data == pytest.approx([1, 0, 13, 0, 1, 24])

    def test_local_scale_transform(self) -> None:
        """Scale x and y scale the widget."""
        root = widget.Widget()
        root._scale = models.Vector2D(2.0, 4.0)

        mat = root.get_local_transform()

        assert mat.data == pytest.approx([2, 0, 0, 0, 4, 0])

    def test_local_scale_transform_with_pivot(self) -> None:
        """Scale widget at nonzero pivot."""
        root = widget.Widget()
        root._scale = models.Vector2D(2.0, 4.0)
        root._pivot = models.Vector2D(100.0, 200.0)

        mat = root.get_local_transform()
        pivot_x, pivot_y = mat.transform_point(100.0, 200.0)

        assert mat.data == pytest.approx([2, 0, -100, 0, 4, -600])
        assert pivot_x == pytest.approx(100.0)
        assert pivot_y == pytest.approx(200.0)

    def test_local_scale_transform_zero_scale(self) -> None:
        """Scale factors at 0 are changed to a small factor."""
        root = widget.Widget()
        root._scale = models.Vector2D(0.0, 0.0)

        mat = root.get_local_transform()

        mat.inverse()  # Does not raise an error
        assert mat.data == pytest.approx([1e-5, 0, 0, 0, 1e-5, 0])

    def test_local_rotation_transform(self) -> None:
        """The rotation in degrees rotates a widget."""
        root = widget.Widget()
        root._rotation = -90

        mat = root.get_local_transform()

        assert mat.data == pytest.approx([0, -1, 0, 1, 0, 0])


class TestWidgetGetGlobalTransform:
    """Widget get_global_transform."""

    def test_global_returns_local_transform(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """A widget with no parent returns its local transform."""
        root = widget.Widget()
        mock_local = mocker.patch.object(root, "get_local_transform")

        mat = root.get_global_transform()

        assert mat is mock_local.return_value

    def test_global_returns_global_transform(self) -> None:
        """A widget with a parent returns the global transform."""
        root = widget.Widget()
        child = widget.Widget()
        root._children = [child]
        child._set_parent(root)
        root._layout_pos = models.Vector2D(10.0, 20.0)
        root.scale_x = 1.5
        child._layout_pos = models.Vector2D(3.0, 4.0)

        mat = child.get_global_transform()

        assert mat.data == pytest.approx([1.5, 0, 14.5, 0, 1, 24])


class TestWidgetRenderCache:
    """Widget cached render invalidation."""

    def test_z_order_is_computed_lazily_and_cached(self) -> None:
        """The z-order is only created when requested, then reused."""
        root = widget.Widget()
        assert root._z_order is None

        z_order = root.get_z_order()

        assert root._z_order is z_order
        assert root.get_z_order() is z_order

    @pytest.mark.parametrize(
        ("attribute", "value", "changes_render"),
        [("z_index", 1, True), ("z_index", 0, False)],
    )
    def test_render_properties_invalidate_expected_caches(
        self, attribute: str, value: int, changes_render: bool
    ) -> None:
        """Z-index updates invalidate z-order cache."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root.add_child(child)

        root_order = root.get_z_order()
        child_order = child.get_z_order()

        setattr(child, attribute, value)

        if changes_render:
            assert root._z_order is None
            assert child._z_order is child_order
        else:
            assert root._z_order is root_order
            assert child._z_order is child_order

    def test_adding_child_invalidates_parent_render_cache(self) -> None:
        """Adding child changes parent render but not ancestors."""
        parent = widget.Widget(width=100, height=100)
        child = widget.Widget()
        grandchild = widget.Widget()
        parent.add_child(child)

        parent_order = parent.get_z_order()
        child.get_z_order()
        grandchild_order = grandchild.get_z_order()

        child.add_child(grandchild)

        assert parent._z_order is parent_order
        assert child._z_order is None
        assert grandchild._z_order is grandchild_order

    def test_removing_child_invalidates_parent_render_cache(self) -> None:
        """Removing child changes parent render but not ancestors."""
        parent = widget.Widget(width=100, height=100)
        child = widget.Widget()
        grandchild = widget.Widget()
        parent.add_child(child)
        child.add_child(grandchild)

        parent_order = parent.get_z_order()
        child.get_z_order()
        grandchild_order = grandchild.get_z_order()

        child.remove_child(grandchild)

        assert parent._z_order is parent_order
        assert child._z_order is None
        assert grandchild._z_order is grandchild_order

    def test_clear_children_invalidates_parent_render_cache(self) -> None:
        """Clearing children changes parent render but not ancestors."""
        parent = widget.Widget(width=100, height=100)
        child = widget.Widget()
        grandchild = widget.Widget()
        parent.add_child(child)
        child.add_child(grandchild)

        parent_order = parent.get_z_order()
        child.get_z_order()
        grandchild_order = grandchild.get_z_order()

        child.clear_children()

        assert parent._z_order is parent_order
        assert child._z_order is None
        assert grandchild._z_order is grandchild_order

    def test_bring_to_front_invalidates_parent_render_cache(self) -> None:
        """Bring to front changes parent render."""
        parent = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        parent.add_child(child1)
        parent.add_child(child2)

        parent.get_z_order()
        child1_order = child1.get_z_order()
        child2_order = child2.get_z_order()

        child1.bring_to_front()

        assert parent._z_order is None
        assert child1._z_order is child1_order
        assert child2._z_order is child2_order

    def test_send_to_back_invalidates_parent_render_cache(self) -> None:
        """Send to back changes parent render."""
        parent = widget.Widget(width=100, height=100)
        child1 = widget.Widget()
        child2 = widget.Widget()
        parent.add_child(child1)
        parent.add_child(child2)

        parent.get_z_order()
        child1_order = child1.get_z_order()
        child2_order = child2.get_z_order()

        child2.send_to_back()

        assert parent._z_order is None
        assert child1._z_order is child1_order
        assert child2._z_order is child2_order


class TestWidgetTransformCache:
    """Widget cached transformation matrix invalidation."""

    def test_global_inverse_is_computed_lazily_and_cached(self) -> None:
        """The inverse is only created when requested, then reused."""
        root = widget.Widget()
        assert root._global_inv_matrix is None

        inverse = root.get_global_inverse_transform()

        assert root._global_inv_matrix is inverse
        assert root.get_global_inverse_transform() is inverse

    @pytest.mark.parametrize(
        ("attribute", "value", "changes_transform"),
        [
            ("offset_x", 1.0, True),
            ("offset_y", 1.0, True),
            ("pivot_x", 1.0, True),
            ("pivot_y", 1.0, True),
            ("scale", 2.0, True),
            ("scale_x", 2.0, True),
            ("scale_y", 2.0, True),
            ("rotation", 45.0, True),
            ("offset_x", 0.0, False),
            ("offset_y", 0.0, False),
            ("pivot_x", 0.0, False),
            ("pivot_y", 0.0, False),
            ("scale", 1.0, False),
            ("scale_x", 1.0, False),
            ("scale_y", 1.0, False),
            ("rotation", 0.0, False),
        ],
    )
    def test_transform_properties_invalidate_expected_caches(
        self, attribute: str, value: float, changes_transform: bool
    ) -> None:
        """Transform updates invalidate local and descendant global caches."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root.add_child(child)

        root_local = root.get_local_transform()
        root_global = root.get_global_transform()
        root_inverse = root.get_global_inverse_transform()
        child_local = child.get_local_transform()
        child_global = child.get_global_transform()
        child_inverse = child.get_global_inverse_transform()

        setattr(root, attribute, value)

        if changes_transform:
            assert root._local_matrix is None
            assert root._global_matrix is None
            assert root._global_inv_matrix is None
            assert child._local_matrix is child_local
            assert child._global_matrix is None
            assert child._global_inv_matrix is None
        else:
            assert root._local_matrix is root_local
            assert root._global_matrix is root_global
            assert root._global_inv_matrix is root_inverse
            assert child._local_matrix is child_local
            assert child._global_matrix is child_global
            assert child._global_inv_matrix is child_inverse

    def test_reparenting_invalidates_only_global_caches(self) -> None:
        """Reparenting changes descendant global but not local matrices."""
        parent = widget.Widget(width=100, height=100)
        new_parent = widget.Widget(width=100, height=100)
        child = widget.Widget()
        grandchild = widget.Widget()
        parent.add_child(child)
        child.add_child(grandchild)

        child_local = child.get_local_transform()
        grandchild_local = grandchild.get_local_transform()
        child.get_global_transform()
        grandchild.get_global_transform()
        child.get_global_inverse_transform()
        grandchild.get_global_inverse_transform()

        new_parent.add_child(child)

        assert child._local_matrix is child_local
        assert grandchild._local_matrix is grandchild_local
        assert child._global_matrix is None
        assert grandchild._global_matrix is None
        assert child._global_inv_matrix is None
        assert grandchild._global_inv_matrix is None

    def test_arrange_invalidates_only_when_position_changes(self) -> None:
        """Changed position invalidates matrices; size doesn't."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget()
        root.add_child(child)
        root._desired_size = models.Size(100.0, 50.0)
        child._desired_pos = models.Vector2D(10.0, 20.0)

        root.arrange()
        root_local = root.get_local_transform()
        root_global = root.get_global_transform()
        root_inverse = root.get_global_inverse_transform()
        child_local = child.get_local_transform()
        child_global = child.get_global_transform()
        child_inverse = child.get_global_inverse_transform()

        root.arrange(final_w=120.0)

        assert root._local_matrix is root_local
        assert root._global_matrix is root_global
        assert root._global_inv_matrix is root_inverse
        assert child._local_matrix is child_local
        assert child._global_matrix is child_global
        assert child._global_inv_matrix is child_inverse

        root.arrange(final_x=20.0)

        assert root._local_matrix is None
        assert root._global_matrix is None
        assert root._global_inv_matrix is None
        assert child._local_matrix is child_local
        assert child._global_matrix is None
        assert child._global_inv_matrix is None

    def test_paint_properties_do_not_invalidate_transform_caches(self) -> None:
        """Style and layout changes leave transformation matrices cached."""
        root = widget.Widget()
        root.get_local_transform()
        root.get_global_transform()
        root.get_global_inverse_transform()
        local = root._local_matrix
        global_ = root._global_matrix
        global_inverse = root._global_inv_matrix

        root.style = models.WidgetStyle()

        def draw_layout(_image: object) -> None:
            pass

        root.layout = draw_layout
        root.z_index = 10

        assert root._local_matrix is local
        assert root._global_matrix is global_
        assert root._global_inv_matrix is global_inverse

    def test_inverse_cache_is_refreshed_after_transform_change(self) -> None:
        """A changed transform produces a new cached inverse."""
        root = widget.Widget()
        old_inverse = root.get_global_inverse_transform()

        root.offset_x = 10.0
        new_inverse = root.get_global_inverse_transform()
        local_origin = new_inverse.transform_point(10.0, 0.0)

        assert new_inverse is not old_inverse
        assert (local_origin.x, local_origin.y) == pytest.approx((0.0, 0.0))


class TestWidgetGestureDispatch:
    """Widget gesture dispatch."""

    def test_no_op_callback_is_registered(self) -> None:
        """NO OP gesture handling is registered."""
        target = widget.Widget()

        handlers = list(target._handlers.values())
        assert len(handlers) == 1
        assert handlers[0].states == (
            enums.SingleTouchState.NO_OP,
            enums.MultiTouchState.NO_OP,
        )

    def test_is_connected_matches_bound_and_unbound(self) -> None:
        """Bound and unbound methods are connected."""

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture()
            def method(self) -> None: ...

            @gestures.on_gesture()
            @classmethod
            def cls_method(cls) -> None: ...

            @gestures.on_gesture(static=True)
            @staticmethod
            def static_method() -> None: ...

        @gestures.on_gesture()
        def standalone() -> None: ...

        @gestures.on_gesture()
        @classmethod
        def cls_standalone(cls: type[DecoratedWidget]) -> None: ...

        @gestures.on_gesture(static=True)
        @staticmethod
        def static_standalone() -> None: ...

        target = DecoratedWidget()
        target.connect(standalone)
        target.connect(cls_standalone)
        target.connect(static_standalone)

        assert target.is_connected(target.method)
        assert target.is_connected(target.cls_method)
        assert target.is_connected(target.static_method)
        assert target.is_connected(DecoratedWidget.method)
        assert target.is_connected(DecoratedWidget.cls_method)
        assert target.is_connected(DecoratedWidget.static_method)
        assert target.is_connected(standalone)
        assert target.is_connected(cls_standalone)
        assert target.is_connected(static_standalone)

    def test_dispatch_returns_false_without_handlers(self) -> None:
        """Dispatch returns False when no handlers are registered."""
        target = widget.Widget()
        target._handlers.clear()

        result = target.dispatch_gesture(utils.new_st_gesture())

        assert result is False

    def test_dispatch_calls_handlers_until_one_consumes_gesture(self) -> None:
        """Dispatch stops at the first handler that consumes the gesture."""
        target = widget.Widget()
        gesture = utils.new_st_gesture()
        calls: list[str] = []

        @gestures.on_gesture()
        def fall_through() -> None:
            calls.append("fallthrough")

        @gestures.on_gesture()
        def consume() -> bool:
            calls.append("consume")
            return True

        @gestures.on_gesture()
        def unreached() -> bool:
            calls.append("unreached")
            return True

        target.connect(fall_through, consume, unreached)

        assert target.dispatch_gesture(gesture) is True
        assert calls == ["fallthrough", "consume"]

    def test_dispatch_skips_handlers_removed_during_dispatch(self) -> None:
        """A handler removed by an earlier callback is not invoked."""
        target = widget.Widget()
        calls: list[str] = []

        @gestures.on_gesture()
        def removing_handler() -> bool:
            calls.append("removing")
            target.disconnect(removed_handler)
            return False

        @gestures.on_gesture()
        def removed_handler() -> bool:
            calls.append("removed")
            return True

        target.connect(removing_handler, removed_handler)

        assert target.dispatch_gesture(utils.new_st_gesture()) is False
        assert calls == ["removing"]

    def test_add_and_remove_widget_aware_handler(self) -> None:
        """Two-argument handlers receive their widget and can be removed."""
        target = widget.Widget()
        single_touch = utils.new_st_gesture()
        calls: list[tuple[widget.Widget, models.Gesture]] = []

        @gestures.on_gesture(enums.SingleTouchState.DOWN)
        def callback(receiver: widget.Widget, gesture: models.Gesture) -> bool:
            calls.append((receiver, gesture))
            return True

        assert target.connect(callback) == [callback]
        assert target.dispatch_gesture(single_touch) is True
        assert calls == [(target, single_touch)]

        assert target.disconnect(callback) == [callback]
        assert target.dispatch_gesture(single_touch) is False
        assert calls == [(target, single_touch)]

    def test_connect_skips_already_present_callback(self) -> None:
        """Skip registering already present callback."""

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture()
            def callback(self) -> None: ...

        @gestures.on_gesture()
        def callback() -> None: ...

        target = DecoratedWidget()
        target.connect(callback)

        assert target.connect(target.callback, callback) == []

    def test_disconnect_skips_already_disconnected_callback(self) -> None:
        """Skip unregistering already disconnected callback."""

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture()
            def callback(self) -> None: ...

        @gestures.on_gesture()
        def callback() -> None: ...

        target = DecoratedWidget()
        target.disconnect(target.callback)

        assert target.disconnect(target.callback, callback) == []

    def test_clear_handlers_can_keep_decorated_methods(self) -> None:
        """Clearing can retain methods registered with @on_gesture."""
        calls: list[models.SingleTouchGesture | str] = []

        class DecoratedWidget(widget.Widget):
            @gestures.on_gesture(enums.SingleTouchState.DOWN)
            def on_down(self, gesture: models.SingleTouchGesture) -> bool:
                calls.append(gesture)
                return True

        @gestures.on_gesture()
        def fall_through() -> None: ...

        target = DecoratedWidget()
        gesture = utils.new_st_gesture(state=enums.SingleTouchState.DOWN)
        target.connect(fall_through)

        target.clear_handlers()
        assert target.dispatch_gesture(gesture) is False

        target.clear_handlers(keep_methods=True)
        assert target.dispatch_gesture(gesture) is True
        assert calls == [gesture]

        calls = []
        target._register_decorated_methods()
        assert target.dispatch_gesture(gesture) is True
        assert calls == [gesture]

    def test_clear_handlers_preserves_no_op_callback(self) -> None:
        """Clearing can retain no-op callback."""
        target = widget.Widget()
        target.clear_handlers()

        no_op_st = utils.new_st_gesture(state=enums.SingleTouchState.NO_OP)
        no_op_mt = utils.new_mt_gesture(state=enums.MultiTouchState.NO_OP)
        assert target.dispatch_gesture(no_op_st) is True
        assert target.dispatch_gesture(no_op_mt) is True

    def test_propagate_dispatches_in_reversed_z_order(
        self, mocker: pytest_mock.MockerFixture
    ) -> None:
        """Children are propagated in reversed z-index order."""
        root = widget.Widget(width=100, height=100)
        child1 = widget.Widget(width=100, height=100)
        child2 = widget.Widget(width=100, height=100)
        child3 = widget.Widget(width=100, height=100)
        root.add_child(child1)
        root.add_child(child2)
        root.add_child(child3)
        root._render_order = [child2, child1, child3]
        spy_propagate = mocker.spy(widget.Widget, "propagate_gesture")

        gesture = utils.new_st_gesture(start=(20, 20, 0))
        root.propagate_gesture(gesture)

        calls = [
            mock.call(root, gesture),
            mock.call(child3, gesture),
            mock.call(child1, gesture),
            mock.call(child2, gesture),
        ]
        spy_propagate.assert_has_calls(calls)

    def test_propagate_dispatches_to_topmost_consuming_child(self) -> None:
        """Children are checked front-to-back before the parent."""
        root = widget.Widget(width=100, height=100)
        back = widget.Widget(x=10, y=10, width=50, height=50)
        front = widget.Widget(x=10, y=10, width=50, height=50)
        calls: list[str] = []

        @gestures.on_gesture()
        def root_callback() -> bool:
            calls.append("root")
            return True

        @gestures.on_gesture()
        def back_callback() -> bool:
            calls.append("back")
            return True

        @gestures.on_gesture()
        def front_callback() -> bool:
            calls.append("front")
            return True

        back.connect(back_callback)
        front.connect(front_callback)
        root.connect(root_callback)
        root.add_child(back)
        root.add_child(front)

        consumed_by = root.propagate_gesture(
            utils.new_st_gesture(start=(20, 20, 0))
        )

        assert consumed_by is front
        assert calls == ["front"]

    def test_propagate_bubbles_when_child_does_not_consume(self) -> None:
        """A gesture not consumed by a child is offered to its parent."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget(x=10, y=10, width=50, height=50)
        calls: list[str] = []

        @gestures.on_gesture()
        def root_callback() -> bool:
            calls.append("root")
            return True

        @gestures.on_gesture()
        def child_callback() -> None:
            calls.append("child")

        child.connect(child_callback)
        root.connect(root_callback)
        root.add_child(child)

        consumed_by = root.propagate_gesture(
            utils.new_st_gesture(start=(20, 20, 0))
        )

        assert consumed_by is root
        assert calls == ["child", "root"]

    def test_propagate_ignores_gestures_outside_widget(self) -> None:
        """A gesture outside the root's bounds is not dispatched."""
        root = widget.Widget(width=100, height=100)
        calls: list[models.Gesture] = []

        @gestures.on_gesture()
        def root_callback(gesture: models.Gesture) -> bool:
            calls.append(gesture)
            return True

        root.connect(root_callback)
        gesture = utils.new_st_gesture(start=(100, 100, 0))

        assert root.propagate_gesture(gesture) is None
        assert calls == []

    def test_propagate_uses_multitouch_start_midpoint(self) -> None:
        """Multi-touch hit testing uses the midpoint of the start touches."""
        root = widget.Widget(width=100, height=100)
        child = widget.Widget(x=25, y=25, width=10, height=10)
        multi_touch = models.MultiTouchGesture(
            state=enums.MultiTouchState.PAN,
            first=utils.new_st_gesture(start=(20, 20, 0)),
            second=utils.new_st_gesture(start=(40, 40, 0)),
        )

        @gestures.on_gesture()
        def child_callback(gesture: models.Gesture) -> bool:
            return gesture is multi_touch

        child.connect(child_callback)
        root.add_child(child)

        assert root.propagate_gesture(multi_touch) is child

    def test_propagate_rejects_unsupported_gesture_type(self) -> None:
        """Unsupported values produce a clear type error."""
        root = widget.Widget(width=100, height=100)

        with pytest.raises(TypeError, match="Expected a single-touch"):
            root.propagate_gesture(object())  # pyright: ignore[reportArgumentType]


class TestWidgetHitTest:
    """Widget hit_test."""

    def test_hit_test_after_translation(self) -> None:
        """Hit test after translation."""
        root = widget.Widget()
        root._layout_pos = models.Vector2D(20.0, 30.0)
        root._layout_size = models.Size(100.0, 50.0)
        root._offset = models.Vector2D(10.0, 15.0)

        assert root.hit_test(40, 55) is True  # local (10, 10)
        assert root.hit_test(130, 55) is False  # local x is outside

    def test_hit_test_after_scaling(self) -> None:
        """Hit test after scaling."""
        root = widget.Widget()
        root._layout_pos = models.Vector2D(20.0, 30.0)
        root._layout_size = models.Size(100.0, 50.0)
        root._scale = models.Vector2D(2.0, 0.5)

        assert root.hit_test(180, 50) is True  # local (80, 40)
        assert root.hit_test(222, 42.5) is False  # local x is outside

    def test_hit_test_after_rotation(self) -> None:
        """Hit test after rotation."""
        root = widget.Widget()
        root._layout_pos = models.Vector2D(20.0, 30.0)
        root._layout_size = models.Size(100.0, 50.0)
        root._rotation = 90

        assert root.hit_test(40, 20) is True  # local (10, 20)
        assert root.hit_test(40, 31) is False  # local (-1, 20) is outside


def test_local_screen_conversion_round_trips() -> None:
    """Conversions between local and screen coordinates are consistent."""
    root = widget.Widget(width=100, height=50)
    root.measure()
    root.arrange(20, 30)
    root._offset = models.Vector2D(15.0, 34.0)
    root._pivot = models.Vector2D(52.0, 0.0)
    root._scale = models.Vector2D(1.0, 0.5)
    root._rotation = -45.0

    screen = root.local_to_screen(10, 12)
    local = root.screen_to_local(screen.x, screen.y)

    assert local.x == pytest.approx(10)
    assert local.y == pytest.approx(12)
