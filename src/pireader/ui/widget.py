"""Base implementation for handling a UI hierarchy."""

import math
import weakref
from dataclasses import KW_ONLY, InitVar, dataclass, field  # noqa: important[import-modules-not-symbols]

from pireader.common import enums, matrix, mixins, models
from pireader.render import paint
lazy from pireader.touch_input import gestures

type Handler = gestures.Handler
type HandlerKey = gestures.HandlerKey
type Callback = gestures.Callback
WidgetStyle = models.WidgetStyle
AffineMatrix = matrix.AffineMatrix
Size = models.Size
Vector2D = models.Vector2D

AUTO = sentinel("AUTO")
_UNSET = sentinel("UNSET")


@dataclass(repr=False, slots=True, weakref_slot=True, eq=False)
class Widget(mixins.InitReprMixin):
    """The base class for handling components in a UI hierarchy.

    Implementation consists of three stages that must be done in the correct
    order to render a widget: Layout Pass, Paint Pass, and Composite Pass.

    * Layout Pass calculates the geometry of a widget based on layout rules
      such as the widget's width and height.
    * Paint Pass uses the widget's style and layout properties to draw pixels.
    * Composite Pass transforms the final image by applying transformations
      such as translation, rotation, and scaling on each widget.

    Step 1: Layout Pass
    * Initialize widgets with init values and assign children with
      `add_child()`.
    * Note: The root widget has no parent so it must define a width and height.

    Example:
    >>> from pireader.common.enums import Color
    >>> from pireader.common.models import WidgetStyle
    >>> from pireader.render.widget import Widget
    >>> root_window = Widget("RootWindow", width=480, height=800)
    >>> main_content = Widget("MainContent", y=10, height=100)  # auto x, width
    >>> main_content.style = WidgetStyle(background_color=Color.DARK_GRAY)
    >>> root_window.add_child(main_content)

    Step 2: Paint Pass
    * Optionally assign the widget's `layout` field to a function that uses
      draw functions from the paint module to customize the widget's appearance
      further.
    * Create a screen image with the same dimensions as the root widget.
    * Traverse the widget tree to draw the root and its descendants on the
      screen.

    Example:
    >>> from pireader.render import paint
    >>> screen_image = paint.new_screen((480, 800))
    >>> root_window.render_global(screen_image)
    >>> # paint.show_screen(screen_image)

    Step 3: Composite Pass
    * Optionally transform the widget using the Composite Pass fields.
    * This stage is best suited for animations or frequent updates to avoid
      constant re-measuring and re-arranging in the Layout Pass stage.
    * Note: Transformations can occur at any time on any widget, but require a
      call to the root's `render_global` with a new screen or a screen reset to
      see results.

    Example:
    >>> main_content.rotation = -45.0  # Rotate by 45 degrees clockwise
    >>> root_window.render_global(screen_image, reset_screen=True)
    >>> # paint.show_screen(screen_image)

    """

    _repr_param_map = frozendict(
        x="init_x", y="init_y", width="init_w", height="init_h"
    )
    _repr_dirty_only = True

    # --- Init Positional Arguments ---
    name: str = "Widget"

    _: KW_ONLY

    # --- Init Keyword Arguments ---
    x: InitVar[int | AUTO] = AUTO
    y: InitVar[int | AUTO] = AUTO
    width: InitVar[int | AUTO] = AUTO
    height: InitVar[int | AUTO] = AUTO

    # --- Widget Hierarchy Input Fields ---
    _parent_ref: weakref.ReferenceType[Widget] | None = field(init=False)
    _children: list[Widget] = field(init=False, default_factory=list)

    # --- Layout Pass Input Fields ---
    _init_x: float | AUTO = field(init=False)
    _init_y: float | AUTO = field(init=False)
    _init_w: float | AUTO = field(init=False)
    _init_h: float | AUTO = field(init=False)

    # --- Layout Pass Output Fields (Calculated Data) ---
    _desired_pos: Vector2D = field(init=False, default_factory=Vector2D)
    _desired_size: Size = field(init=False, default_factory=Size)
    _layout_pos: Vector2D = field(init=False, default_factory=Vector2D)
    _layout_size: Size = field(init=False, default_factory=Size)

    # --- Paint Pass Input Fields ---
    _style: WidgetStyle | None = field(init=False, default=None)
    _layout: paint.AcceptsScreen | None = field(init=False, default=None)
    _z_index: int = field(init=False, default=0)
    _render_order: list[Widget] = field(init=False, default_factory=list)

    # --- Paint Pass Output Fields (Cached Data) ---
    _z_order: list[Widget] | None = field(init=False, default=None)

    # --- Composite Pass Input Fields ---
    _offset: Vector2D = field(init=False, default_factory=Vector2D)
    _pivot: Vector2D = field(init=False, default_factory=Vector2D)
    _scale: Vector2D = field(init=False)
    _rotation: float = field(init=False, default=0.0)

    # --- Composite Pass Output Fields (Cached Data) ---
    _local_matrix: AffineMatrix | None = field(init=False, default=None)
    _global_matrix: AffineMatrix | None = field(init=False, default=None)
    _global_inv_matrix: AffineMatrix | None = field(init=False, default=None)

    # --- Gesture Dispatch Registry ---
    _handlers: dict[HandlerKey, Handler] = field(init=False)

    def __post_init__(
        self,
        x: int | AUTO,
        y: int | AUTO,
        width: int | AUTO,
        height: int | AUTO,
    ) -> None:
        """Assign attributes after init."""
        self._init_x = x
        self._init_y = y
        self._init_w = width
        self._init_h = height
        self._parent_ref = None
        self._scale = Vector2D(1.0, 1.0)
        self._handlers = {}
        self._register_decorated_methods()
        self._on_mount()

    def _on_mount(self) -> None:
        """Perform setup after the widget is initialized."""

    # --- Widget Hierarchy Properties ---
    @property
    def parent(self) -> Widget | None:
        """The parent of this widget."""
        if self._parent_ref is None:
            return None
        return self._parent_ref()

    @property
    def children(self) -> list[Widget]:
        """The copied list of children widgets."""
        return self._children.copy()

    # --- Layout Pass Properties ---
    @property
    def init_x(self) -> float | AUTO:
        """The initial x position of the widget."""
        return self._init_x

    @property
    def init_y(self) -> float | AUTO:
        """The initial y position of the widget."""
        return self._init_y

    @property
    def init_width(self) -> float | AUTO:
        """The initial width of the widget."""
        return self._init_w

    @property
    def init_height(self) -> float | AUTO:
        """The initial height of the widget."""
        return self._init_h

    @property
    def desired_pos(self) -> Vector2D:
        """The measured position of the widget before arrangement."""
        return self._desired_pos

    @property
    def desired_size(self) -> Size:
        """The measured size of the widget before arrangement."""
        return self._desired_size

    @property
    def layout_pos(self) -> Vector2D:
        """The final position of the widget before transformations."""
        return self._layout_pos

    @property
    def layout_size(self) -> Size:
        """The final size of the widget before transformations."""
        return self._layout_size

    # --- Paint Pass Properties ---
    @property
    def style(self) -> WidgetStyle | None:
        """The style of the widget."""
        return self._style

    @style.setter
    def style(self, value: WidgetStyle | None) -> None:
        self._style = value

    @property
    def layout(self) -> paint.AcceptsScreen | None:
        """The layout of the widget."""
        return self._layout

    @layout.setter
    def layout(self, value: paint.AcceptsScreen | None) -> None:
        self._layout = value

    @property
    def z_index(self) -> int:
        """The z-index of the widget."""
        return self._z_index

    @z_index.setter
    def z_index(self, value: int) -> None:
        if value != self._z_index:
            self._z_index = value
            if self.parent:
                self.parent.invalidate_render_cache()

    @property
    def render_order(self) -> list[Widget]:
        """The copied list of render-ordered children widgets."""
        return self._render_order.copy()

    # --- Composite Pass Properties ---
    @property
    def offset(self) -> Vector2D:
        """The x and y translation coordinates."""
        return self._offset

    @property
    def offset_x(self) -> float:
        """The x translation coordinate."""
        return self._offset.x

    @offset_x.setter
    def offset_x(self, value: float) -> None:
        if value != self._offset.x:
            self._offset = Vector2D(value, self._offset.y)
            self.invalidate_transform_cache()

    @property
    def offset_y(self) -> float:
        """The y translation coordinate."""
        return self._offset.y

    @offset_y.setter
    def offset_y(self, value: float) -> None:
        if value != self._offset.y:
            self._offset = Vector2D(self._offset.x, value)
            self.invalidate_transform_cache()

    @property
    def pivot(self) -> Vector2D:
        """The x and y pivot coordinates for rotations and scaling."""
        return self._pivot

    @property
    def pivot_x(self) -> float:
        """The x pivot coordinate for rotations and scaling."""
        return self._pivot.x

    @pivot_x.setter
    def pivot_x(self, value: float) -> None:
        if value != self._pivot.x:
            self._pivot = Vector2D(value, self._pivot.y)
            self.invalidate_transform_cache()

    @property
    def pivot_y(self) -> float:
        """The y pivot coordinate for rotations and scaling."""
        return self._pivot.y

    @pivot_y.setter
    def pivot_y(self, value: float) -> None:
        if value != self._pivot.y:
            self._pivot = Vector2D(self._pivot.x, value)
            self.invalidate_transform_cache()

    @property
    def scale(self) -> Vector2D:
        """The x and y scale factors."""
        return self._scale

    @scale.setter
    def scale(self, value: float) -> None:
        if value != self._scale.x or value != self._scale.y:
            self._scale = Vector2D(value, value)
            self.invalidate_transform_cache()

    @property
    def scale_x(self) -> float:
        """The x scale factor."""
        return self._scale.x

    @scale_x.setter
    def scale_x(self, value: float) -> None:
        if value != self._scale.x:
            self._scale = Vector2D(value, self._scale.y)
            self.invalidate_transform_cache()

    @property
    def scale_y(self) -> float:
        """The y scale factor."""
        return self._scale.y

    @scale_y.setter
    def scale_y(self, value: float) -> None:
        if value != self._scale.y:
            self._scale = Vector2D(self._scale.x, value)
            self.invalidate_transform_cache()

    @property
    def rotation(self) -> float:
        """The angle of the widget in degrees.

        Positive is counterclockwise and negative is clockwise.
        """
        return self._rotation

    @rotation.setter
    def rotation(self, value: float) -> None:
        if value != self._rotation:
            self._rotation = value
            self.invalidate_transform_cache()

    @property
    def widget_origin(self) -> Vector2D:
        """The origin of the widget after transformations."""
        return self.local_to_screen(0.0, 0.0)

    # --- Gesture Dispatch Properties ---
    @property
    def handlers(self) -> dict[HandlerKey, Handler]:
        """The copied dictionary of registered gesture handlers."""
        return self._handlers.copy()

    # --- Widget Hierarchy Methods ---
    def _set_parent(self, value: Widget | None, /) -> None:
        """Set this widget's parent."""
        self._parent_ref = None if value is None else weakref.ref(value)

    def add_child(self, child: Widget) -> None:
        """Append a new or re-parented child to the end of children."""
        self.insert_child(len(self._children), child)

    def insert_child(self, index: int, child: Widget) -> None:
        """Insert a new or re-parented child at index."""
        if child is self:
            msg = f"Cannot add widget {child} as a child of itself"
            raise ValueError(msg)
        if child.is_ancestor_of(self):
            msg = f"Cannot add ancestor {child} as a child of {self}"
            raise ValueError(msg)
        if child.parent is self:
            self.move_child(index, child)
            return

        if child.parent is not None:
            child.parent.remove_child(child)

        child._set_parent(self)
        child.invalidate_global_transform_cache()

        self._children.insert(index, child)
        self._render_order.append(child)
        self.invalidate_render_cache()
        self.measure()
        self.arrange()

    def move_child(self, index: int, child: Widget) -> None:
        """Reorder a child's layout slot at index."""
        if child.parent is not self:
            msg = f"{child} is not a child of {self}"
            raise ValueError(msg)

        # Clamp index to behave like list.insert()
        if index < 0:
            target_index = max(0, len(self._children) + index)
        else:
            target_index = min(index, len(self._children) - 1)

        old_index = self._children.index(child)
        if old_index != target_index:
            self._children.pop(old_index)
            self._children.insert(target_index, child)
            self.measure()
            self.arrange()

    def remove_child(self, child: Widget) -> None:
        """Remove a child from this widget."""
        if child.parent is not self:
            msg = f"{child} is not a child of {self}"
            raise ValueError(msg)

        child._set_parent(None)
        child.invalidate_global_transform_cache()

        self._children.remove(child)
        self._render_order.remove(child)
        self.invalidate_render_cache()
        self.measure()
        self.arrange()

    def clear_children(self) -> None:
        """Remove all children from this widget."""
        for child in self._children:
            child._set_parent(None)  # noqa: SLF001
            child.invalidate_global_transform_cache()

        self._children.clear()
        self._render_order.clear()
        self.invalidate_render_cache()
        self.measure()
        self.arrange()

    def is_ancestor_of(self, target: Widget) -> bool:
        """Determine if this widget is an ancestor of target."""
        current = target.parent
        while current is not None:
            if current is self:
                return True
            current = current.parent
        return False

    # --- Layout Pass: Measure ---
    def measure(
        self,
        available_width: float | AUTO = AUTO,
        available_height: float | AUTO = AUTO,
    ) -> Size:
        """Measure desired geometry using available bounds.

        Use this low-level pass when supplying root bounds or remeasuring a
        layout. Persistent input changes should use :meth:`update_layout`.

        Args:
          available_width:
            The available width for widgets with auto width. AUTO will fall
            back to the parent's layout width.
          available_height:
            The available height for widgets with auto height. AUTO will fall
            back to the parent's layout height.

        """
        calc_x = 0.0 if self._init_x is AUTO else self._init_x
        calc_y = 0.0 if self._init_y is AUTO else self._init_y

        if self._init_w is not AUTO:
            calc_w = self._init_w
        elif available_width is not AUTO:
            calc_w = available_width
        elif self.parent is not None:
            calc_w = self.parent.layout_size.width
        else:
            msg = f"Widgets with no parent must define a width: {self}"
            raise ValueError(msg)

        if self._init_h is not AUTO:
            calc_h = self._init_h
        elif available_height is not AUTO:
            calc_h = available_height
        elif self.parent is not None:
            calc_h = self.parent.layout_size.height
        else:
            msg = f"Widgets with no parent must define a height: {self}"
            raise ValueError(msg)

        # Delegate child measurement to subclasses by overriding _on_measure
        self._desired_pos = Vector2D(calc_x, calc_y)
        self._desired_size = self._on_measure(calc_w, calc_h)
        return self._desired_size

    def _on_measure(
        self, available_width: float, available_height: float
    ) -> Size:
        """Take up as much space available."""
        for child in self._children:
            child.measure(available_width, available_height)

        return Size(available_width, available_height)

    # --- Layout Pass: Arrange ---
    def arrange(
        self,
        final_x: float | AUTO = AUTO,
        final_y: float | AUTO = AUTO,
        final_w: float | AUTO = AUTO,
        final_h: float | AUTO = AUTO,
    ) -> None:
        """Apply measured geometry, optionally overriding this layout pass.

        Use for low-level layout or one-pass overrides. These overrides do not
        change persistent inputs. Use :meth:`update_layout` for persistent
        changes.

        Args:
          final_x:
            The overridden x position. AUTO will use the desired x.
          final_y:
            The overridden y position. AUTO will use the desired y.
          final_w:
            The overridden width. AUTO will use the desired width.
          final_h:
            The overridden height. AUTO will use the desired height.

        """
        final_x = self._desired_pos.x if final_x is AUTO else final_x
        final_y = self._desired_pos.y if final_y is AUTO else final_y
        final_w = self._desired_size.width if final_w is AUTO else final_w
        final_h = self._desired_size.height if final_h is AUTO else final_h

        # Invalidate cache on position change
        new_pos = Vector2D(final_x, final_y)
        if self._layout_pos != new_pos:
            self.invalidate_transform_cache()

        self._layout_pos = new_pos
        self._layout_size = Size(final_w, final_h)

        # Delegate child positioning to subclasses by overriding _on_arrange
        self._on_arrange(final_w, final_h)

    def _on_arrange(self, final_w: float, final_h: float) -> None:  # noqa: ARG002
        """Arrange by desired positions and sizes."""
        for child in self._children:
            child.arrange()

    def update_layout(
        self,
        *,
        x: float | AUTO | _UNSET = _UNSET,
        y: float | AUTO | _UNSET = _UNSET,
        width: float | AUTO | _UNSET = _UNSET,
        height: float | AUTO | _UNSET = _UNSET,
    ) -> None:
        """Update persistent layout inputs and re-layout from the root.

        Omitted values remain unchanged. Set a value to `AUTO` to return that
        dimension or position to automatic layout.
        """
        changed = False
        if x is not _UNSET and x != self._init_x:
            self._init_x = x
            changed = True
        if y is not _UNSET and y != self._init_y:
            self._init_y = y
            changed = True
        if width is not _UNSET and width != self._init_w:
            self._init_w = width
            changed = True
        if height is not _UNSET and height != self._init_h:
            self._init_h = height
            changed = True

        if changed:
            root = self
            while root.parent is not None:
                root = root.parent
            root.measure()
            root.arrange()

    # --- Paint Pass Methods ---
    def get_z_order(self) -> list[Widget]:
        """Return child widgets ordered by their z-index."""
        # Return cached z-order if not stale
        if self._z_order is not None:
            return self._z_order

        order = sorted(self._render_order, key=lambda child: child.z_index)
        self._z_order = order
        return order

    def render_local(self) -> paint.Screen | None:
        """Render this widget's style and layout onto an image."""
        width = int(self._layout_size.width)
        height = int(self._layout_size.height)

        if width <= 0 or height <= 0:
            return None
        if self._style is None and self._layout is None:
            return None

        return paint.get_widget_image(
            (width, height), self._style, self._layout
        )

    def render_global(
        self, screen: paint.Screen, *, reset_screen: bool = False
    ) -> None:
        """Render this widget and its descendants onto the screen."""
        if reset_screen is True:
            paint.reset_screen(screen)

        widget_image = self.render_local()
        if widget_image is not None:
            inv_mat = self.get_global_inverse_transform()
            paint.draw_screen(inv_mat, widget_image, screen)

        for child in self.get_z_order():
            child.render_global(screen)

    def bring_to_front(self) -> None:
        """Bring this widget to the front of its parent's render order."""
        if self.parent is None:
            return

        render_order = self.parent._render_order  # noqa: SLF001
        if render_order and render_order[-1] is not self:
            render_order.remove(self)
            render_order.append(self)
            self.parent.invalidate_render_cache()

    def send_to_back(self) -> None:
        """Send this widget to the back of its parent's render order."""
        if self.parent is None:
            return

        render_order = self.parent._render_order  # noqa: SLF001
        if render_order and render_order[0] is not self:
            render_order.remove(self)
            render_order.insert(0, self)
            self.parent.invalidate_render_cache()

    # --- Composite Pass Methods ---
    def get_local_transform(self) -> AffineMatrix:
        """Get the local transformation matrix."""
        # Return cached matrix if not stale
        if self._local_matrix is not None:
            return self._local_matrix

        x, y = self._layout_pos
        ox, oy = self._offset
        mat = AffineMatrix.translation(x + ox, y + oy)

        # Scaling factors being zero makes the matrix non-invertible
        scale_x, scale_y = self._scale
        if math.isclose(scale_x, 0.0, abs_tol=1e-9):
            scale_x = 1e-5
        if math.isclose(scale_y, 0.0, abs_tol=1e-9):
            scale_y = 1e-5

        # Apply transformations if needed
        if (
            not math.isclose(self._rotation, 0.0, abs_tol=1e-9)
            or not math.isclose(scale_x, 1.0, abs_tol=1e-9)
            or not math.isclose(scale_y, 1.0, abs_tol=1e-9)
        ):
            px, py = self._pivot

            pivot = AffineMatrix.translation(px, py)
            inv_pivot = AffineMatrix.translation(-px, -py)
            rot = AffineMatrix.rotation(-self._rotation)
            sc = AffineMatrix.scaling(scale_x, scale_y)

            local_transform = rot.multiply(sc).multiply(inv_pivot)
            mat = mat.multiply(pivot).multiply(local_transform)

        self._local_matrix = mat
        return mat

    def get_global_transform(self) -> AffineMatrix:
        """Get the global transformation matrix."""
        # Return cached matrix if not stale
        if self._global_matrix is not None:
            return self._global_matrix

        mat = self.get_local_transform()
        if self.parent is not None:
            mat = self.parent.get_global_transform().multiply(mat)
        self._global_matrix = mat
        return mat

    def get_global_inverse_transform(self) -> AffineMatrix:
        """Get the inverse of the global transformation matrix."""
        if self._global_inv_matrix is None:
            self._global_inv_matrix = self.get_global_transform().inverse()
        return self._global_inv_matrix

    # --- Gesture Dispatch Methods ---
    def _connect_no_op_callback(self) -> None:
        """Register a callback that consumes NO OP gestures for hit-testing."""
        states = (enums.SingleTouchState.NO_OP, enums.MultiTouchState.NO_OP)

        @gestures.on_gesture(*states)
        def no_op_callback() -> bool:
            return True

        self.connect(no_op_callback)

    def _register_decorated_methods(self) -> None:
        """Auto-register all methods on this widget marked with @on_gesture."""
        self._connect_no_op_callback()
        for attr_name in dir(type(self)):
            attr = getattr(type(self), attr_name, None)
            if attr is not None and getattr(attr, "_is__wrapper__", False):
                handler = gestures.normalize_callback(attr, self)
                if handler.handler_key not in self._handlers:
                    self._handlers[handler.handler_key] = handler

    def connect(self, *callbacks: Callback) -> list[Callback]:
        """Register gesture callbacks to this widget.

        Returns:
          A list of successfully registered callbacks.

        """
        registered: list[Callback] = []
        for callback in callbacks:
            handler = gestures.normalize_callback(callback, self)
            if handler.handler_key not in self._handlers:
                self._handlers[handler.handler_key] = handler
                registered.append(callback)
        return registered

    def is_connected(self, callback: Callback) -> bool:
        """Check if a gesture callback is registered to this widget."""
        handler_raw_funcs = {h.raw_func for h in self._handlers.values()}
        raw_func = getattr(callback, "raw_func", callback)
        return raw_func in handler_raw_funcs

    def disconnect(self, *callbacks: Callback) -> list[Callback]:
        """Unregister gesture callbacks from this widget.

        Returns:
          A list of successfully unregistered callbacks.

        """
        disconnected: list[Callback] = []
        raw_func_map = {h.raw_func: k for k, h in self._handlers.items()}
        for callback in callbacks:
            raw_func = getattr(callback, "raw_func", callback)
            key = raw_func_map.get(raw_func)
            if key is not None:
                del self._handlers[key]
                disconnected.append(callback)
        return disconnected

    def clear_handlers(self, *, keep_methods: bool = False) -> None:
        """Unregister all gesture handlers from this widget.

        Args:
          keep_methods:
            If True, retain methods decorated with @on_gesture and remove only
            dynamically added callbacks.

        """
        self._handlers.clear()
        if keep_methods:
            self._register_decorated_methods()
        else:
            self._connect_no_op_callback()

    def dispatch_gesture(self, gesture: models.Gesture) -> bool:
        """Run this widget's handlers until one returns True."""
        if not self._handlers:
            return False

        for key, handler in tuple(self._handlers.items()):
            if key in self._handlers and handler(gesture):
                return True

        return False

    def propagate_gesture(self, gesture: models.Gesture) -> Widget | None:
        """Route a gesture through hit children and bubble up.

        Returns:
          The specific widget that consumed the gesture, or None.

        """
        if isinstance(gesture, models.SingleTouchGesture):
            screen_x, screen_y = gesture.start.vector
        elif isinstance(gesture, models.MultiTouchGesture):
            first_touch = gesture.first.start
            second_touch = gesture.second.start
            screen_x, screen_y = first_touch.midpoint_to(second_touch)
        else:
            msg = (
                "Expected a single-touch or multi-touch gesture, got "
                f"{gesture.__class__.__name__}"
            )
            raise TypeError(msg)

        # Ignore gestures outside this widget's bounds
        if not self.hit_test(screen_x, screen_y):
            return None

        # Check children in reverse draw order (front to back)
        for child in reversed(self.get_z_order()):
            consumed_by = child.propagate_gesture(gesture)
            if consumed_by is not None:
                return consumed_by

        # No child consumed it, so dispatch to this widget's own handlers
        if self.dispatch_gesture(gesture):
            return self

        return None

    # --- Cache Invalidation ---
    def invalidate_render_cache(self) -> None:
        """Invalidate this widget's cached render state."""
        self._z_order = None

    def invalidate_transform_cache(self) -> None:
        """Invalidate this widget's local and subtree global matrices."""
        self._local_matrix = None
        self.invalidate_global_transform_cache()

    def invalidate_global_transform_cache(self) -> None:
        """Invalidate global matrices and inverses for this subtree."""
        self._global_matrix = None
        self._global_inv_matrix = None
        for child in self._children:
            child.invalidate_global_transform_cache()

    # --- Miscellaneous ---
    def local_to_screen(self, local_x: float, local_y: float) -> Vector2D:
        """Convert local coordinates to screen coordinates."""
        global_mat = self.get_global_transform()
        return global_mat.transform_point(local_x, local_y)

    def screen_to_local(self, screen_x: float, screen_y: float) -> Vector2D:
        """Convert screen coordinates to local coordinates."""
        inv_global_mat = self.get_global_inverse_transform()
        return inv_global_mat.transform_point(screen_x, screen_y)

    def hit_test(self, screen_x: float, screen_y: float) -> bool:
        """Determine if the screen coordinates are within widget bounds."""
        local_x, local_y = self.screen_to_local(screen_x, screen_y)
        layout_w, layout_h = self._layout_size
        return 0.0 <= local_x < layout_w and 0.0 <= local_y < layout_h
