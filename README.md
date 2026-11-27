# Manim mjutils – A collection of lightweight manim utilities.

> [!NOTE]
> This is just an overview of each utility. For a more complete description see the in-code documentation.


## Table of Contents

- [Installation](#installation)
- [Utilities](#utilities)
  - [Mobject](#mobject)
      - [Stencil](#stencil)
      - [GroupDict](#groupdict)
      - [IconText](#icontext)
      - [VIconText](#vicontext)
      - [Geometry](#geometry)
      - [Text](#text)
  - [Code](#code)
  - [Animations](#animations)
      - [LazyAnimation](#lazyanimation)
      - [TrackedAnimationMixin](#trackedanimationmixin)
      - [CallBackAnimation](#callbackanimation)
      - [VariableParametersAnimationMixin](#VariableParametersAnimationMixin)
      - [Destruction](#Destruction)
      - [Structural](#Structural)
  - [UI](#ui)
    - [Buttons](#Buttons)
    - [Cursor](#Cursor)
  - [3D](#3D)
    - [CartesianCameraMixin](#CartesianCameraMixin)
  - [Typing](#typing)
    - [V](#V)
  - [Helpers](#helpers)

---

## Installation

For now there is no Pypi package. Install by adding to your `manim` project:  
- create the project if necessary:  
```bash
uv init myproject
cd myproject
```
- add the plugin to your newly created or existing project:  
```bash
uv add git+https://github.com/maejam/manim-mjutils.git
```
Requires `Python >= 3.10, < 3.15` and `manim >= 0.19`  

---

## Utilities

### Mobject  

#### Stencil  

Build a new `VMobject` by applying a Boolean operation (Difference, Exclusion, Intersection, Union, or a custom callable) to a *shape* and a *clip* object. It also supports an optional *wrapped* object to automatically update the stencil outer geometry to the wrapped Mobject shape and position.

```python

from manim import *

from manim_mjutils import Stencil


class StencilDemo(Scene):
    def construct(self):
        dots = VGroup(
            *[
                Dot(point=(x, y, 0.0), radius=0.07, color=BLUE)
                for x in np.arange(-6.0, 6.5, 0.5)
                for y in np.arange(-4.0, 4.5, 0.5)
            ]
        )

        stencil = Stencil(
            # shape=Circle(), # The outer stencil shape. Rectangle by default.
            wrapped=dots,  # The optional wrapped content. The stencil will adapt to its shape and position.
            clip=Star(),  # The clip path.
            bool_op=Difference,  # Type of boolean operation to apply to the shape and the clip.
            fill_opacity=0.8,  # 1 by default.
            fill_color=RED,  # config.background_color by default.
            stroke_width=1,  # Any other kwargs will be applied to the computed stencil.
        )
        self.add(dots, stencil)

        # Animating the shape or the clip will update the stencil.
        # If wrapped is not None, animating it (here the dots) will also update the
        # stencil to fully cover the wrapped content.
        self.play(
            stencil.clip.animate.become(Circle()).shift(RIGHT * 3 + UP * 1).scale(1.5),
            run_time=4,
            rate_func=there_and_back,
        )
        self.wait(1)
```  

See the docstrings in `manim_mjutils.stencil` for more details.  


#### GroupDict  

Similar to `VDict` for Mobjects. Does not handle displaying keys.

#### IconText  
 
A simple Group combining an icon and a text. Handles svg and raster files to overcome the limitations of manim about svg files. Also, it resizes the raster images using Pillow directly because downsampling with manim `scale` method does not always give good results.

```python

from manim import *
from manim_mjutils import IconText


class IconTextDemo(Scene):
    def construct(self):
        hello = IconText(Circle(fill_color=RED, fill_opacity=0.2), "Hello")
        self.add(icon_text)

        world = IconText(
            Star(), # SVG/JPG/PNG files also accepted
            "World",
            font_size=36,
            icon_height=0.8,
            text_color=YELLOW,
        )
        self.add(world.next_to(hello, DOWN))

```

#### VIconText  

Similar to `IconText`, but does not accept raster images as icons. Can be used in a vectorized context though, which makes it suitable as a [Button](#Buttons) content for instance.  


#### Geometry  

* `get_bounds`: a function that returns the bounding box of a (group of) mobject(s). It can include the stroke in the bounding box or not, and has 2 return values conventions based on the `as_len` parameter:
    - if False (default), it returns 3 3D-points (lower-left, center, upper-right), ideal to perform bounding box computations.
    - if True, it returns the length of each side of the bounding box + the center point, ideal to build a surrounding rectangle (and much faster than `manim.SurroundingRectangle`).

 ```python

from manim import *
from manim_mjutils import get_bounds


class GetBoundsDemo(Scene):
    def construct(self):
        square = Square(side_length=2)
        d = Dot().shift(LEFT * 2)
        min_pt, center_pt, max_pt = get_bounds(square)
        is_left_of_bbox = d.get_x() < min_pt[0]
        width, height, depth, center = get_bounds(
            square, as_len=True, include_stroke=True
        )
        surrounding = Rectangle(width=width, height=height, color=RED).move_to(center)

        self.add(square, d, surrounding)
        print(is_left_of_bbox) # True

```  

* `is_inside_bounds`: a function built on top of `get_bounds` to ease checking if a Mobject is inside the bounding box of another/others. The `strict` parameter controls whether the object should be fully inside the bounds or not for the function to return True, and the `include_stroke` parameter controls whether the stroke is part of the target bounding box or not.  

* `clip_vmobject`: a function built on top of the 2 previous functions making it possible to clip a subject vmobject with another. It is mainly meant to be used with composite objects and VGroup. It is a bit slower than `manim.Intersection` for simple shapes but scales much better for composite shapes such as `Text` for instance. Unlike Intersection, it also preserves the style of the subject.

```python

import time

from manim import *

from manim_mjutils import clip_vmobject


class ClipVMobjectDemo(Scene):
    def construct(self) -> None:
        square = Square()
        circle = Circle().scale(1.2)

        t1 = time.perf_counter()
        intersect = Intersection(circle, square)
        t2 = time.perf_counter()
        self.add(intersect.shift(LEFT))

        t3 = time.perf_counter()
        # unlike Intersection, order matters and the style is preserved
        clip = clip_vmobject(circle, square)
        t4 = time.perf_counter()
        self.add(clip.shift(RIGHT))

        txt = Text("abcdefghijklmnopqrstuvwxyx")
        txt[11].set_fill(BLUE)
        txt[12].set_fill(RED)
        txt[13].set_fill(GREEN)
        txt[14].set_fill(YELLOW)
        txt[15].set_fill(ORANGE)

        t5 = time.perf_counter()
        intersect2 = VGroup()
        intersect2.add(Intersection(letter, square) for letter in txt)
        t6 = time.perf_counter()
        self.add(intersect2.shift(UP * 2))

        t7 = time.perf_counter()
        clip2 = clip_vmobject(txt, square)
        t8 = time.perf_counter()
        self.add(clip2.shift(DOWN * 2))

        print(f"Intersection on simple shapes: {t2 - t1:.5f}s")
        print(f"Clipping on simple shapes: {t4 - t3:.5f}s")
        print(f"Intersection on text: {t6 - t5:.5f}s")
        print(f"Clipping on text: {t8 - t7:.5f}s")

```

* `Anchor`: an invisible mobject recording every transformation applied to it.

The `get_affine_map` method allows to recover the (linear transformation matrix, translation vector) tuple describing the transformation from the reference pose to the current one.
The `apply_current_pose_to` method allows to directly apply that transfromation to any mobject.

One limitation is that the Anchor cannot be directly added to a VMobject: wrap it into a Group (see example below).

```python

from manim import *
from manim_mjutils import Anchor


class AnchorDemo(Scene):
    def construct(self):
        t1 = Triangle()
        t2 = t1.copy().next_to(t1)
        self.add(t1, t2)
        anchor = Anchor()
        g = Group(t1, anchor)
        self.play(g.animate.scale(0.5).shift(LEFT).rotate(PI / 2))
        anchor.apply_current_pose_to(t2)
        self.wait()
```

#### Text  

Utilities for Text-like mobjects.

* `SearchableText`: A Text subclass with regex and semantic querying.
* `SearchableMarkup`: A MarkupText subclass with regex and semantic querying.
* `SearchableParagraph`: A Paragraph subclass with regex and semantic querying.
* `SearchableVGroup`: A VGroup subclass delegating search operations to its member searchable mobjects. It can contain any VMobject, non-searchable ones will simply be ignored.

See the doctrings in `manim_mjutils.mobject.text` for more details.
See the example for [highlight_code](#code) below.

---

### Code  

A set of utilities to manipulate code in your manim scenes. This is designed to be more flexible and lightweight than the manim `Code` Mobject.

It provides 2 functions:
* `highlight_code`: returns an object with 2 attributes, the highlighted lines of code and the background color. The lines can be retuned as one [SearchableMarkup](#text) object or as a [SearchableVGroup](#text) of SearchableMarkup objects (one per line).

```python
import re
from manim import *
from manim_mjutils import highlight_code

class CodeHighlightingDemo(Scene):
    def construct(self):
        code_str = '''
        class HighlightedClass: # line filtered out
            def highlight_method(self) -> None: ...

        # Highlight comment - token excluded
        def highlighted_func():
            """Multiline docstring.

            With HIGHLIGHTING.
            """
        '''
        code = highlight_code(
            code_string=code_str,
            language="python",
            style="gruvbox-dark",
            split_lines=False,
        )
        self.add(
            SurroundingRectangle(code.lines).set_fill(code.bgcolor, opacity=1),
            code.lines,
        )
        matches = code.lines.search(
            r"highlight\w+",  # regex pattern
            exclude_tokens=[
                "Comment*"
            ],  # tokens to include/exclude - support '*' wildcard
            lines=slice(1, None, None),  # line filter - int | list | slice
            regex_flags=[re.IGNORECASE],
        )
        self.play(Indicate(matches))
        print(matches)
        # VDict({'Name.Function': VGroup(VGroup of 16 submobjects, VGroup of 16 submobjects), 'Literal.String.Doc': VGroup(VGroup of 12 submobjects)})
        # VDict: {token_name: VGroup(match1 glyphs, match2 glyphs), ...}

```

* `get_styles_list`: returns the list of available `pygments` styles.  

See the docstrings in `manim_mjutils.code` for more details.  

---

### Animations  

Utilities related to animations.  

#### LazyAnimation

An Animation wrapper that builds the animation only when it is played. Useful when the set of mobjects to animate or the animation parameters may change dynamically between the moment the animation is built and the moment it is played.

```python

from manim import *
from manim_mjutils import LazyAnimation


class LazyAnimationDemo(Scene):
    def construct(self) -> None:
        grp = VGroup(Circle(color=RED), Dot(color=GREEN), Rectangle(color=BLUE))
        self.add(grp.arrange(RIGHT))

        def mob_factory():
            return VGroup([mob for mob in grp if mob.color == RED])

        anim = LazyAnimation(
            mobject_factory=mob_factory,
            animation_factory=lambda mob: ApplyMethod(mob.shift, RIGHT * 3),
        )

        # even mobjects that are changed after the animation is built will be
        # included
        grp[2].set_color(RED)
        self.play(anim, run_time=2)

```  

#### TrackedAnimationMixin

A Mixin class for `Animation` that tracks the status of the animation: "not played", "playing" and "played".
Make sure the Mixin comes before the Animation class in the inheritance tree.


```python

from manim import *
from manim_mjutils import TrackedAnimationMixin


class TrackedAnimationDemo(Scene):
    def construct(self) -> None:
        c = Circle()

        # Animation classes can be used directly
        class TrackedTransform(TrackedAnimationMixin, Transform): ...

        anim = TrackedTransform(c, Rectangle(), run_time=2)

        status_text = Text("").to_edge(DOWN)
        self.add(status_text)

        def update_status(mob, dt):
            if hasattr(anim, "_status"):
                mob.become(Text(anim._status).to_edge(DOWN))

        status_text.add_updater(update_status)

        self.wait()
        self.play(anim)

        # .animate methods can be wrapped in ApplyMethod
        class TrackedApplyMethod(TrackedAnimationMixin, ApplyMethod): ...

        anim2 = TrackedApplyMethod(c.shift, RIGHT * 3)
        print(anim2._status)

        self.play(anim2)
        print(anim2._status)

```  

#### CallBackAnimation

A wrapper allowing a function call to be performed during an animation.
Shamelessly stolen (and adapted) from @nikolaj on manim's discord server.

```  

#### VariableParametersAnimationMixin

A Mixin that turns animation parameters into functions of progress.
Any keyword parameter of the parent animation that is normally stored as a constant may instead be passed as a callable of one argument. At each frame, the callable receives the animation progress (``alpha``) and the resulting value is used in place of the constant.

Difference with UpdateFromAlphaFunc: UpdateFromAlphaFunc offers a similar mechanism at a lower level: it receives alpha in a callback and hands you full responsibility for the mobject's state each frame, discarding the parent animation's own interpolation. This mixin instead keeps the parent animation's machinery and only varies the parameter values that machinery reads. Use UpdateFromAlphaFunc when the motion is bespoke; use this mixin when the motion already exists in an animation class and only its parameters need to change over time.

```python
from manim import *
from manim_mjutils import VariableParametersAnimationMixin

class VariableParameterDemo(Scene):
    def construct(self):
        square = Square()

        class VariableWiggle(VariableParametersAnimationMixin, Wiggle):
            pass

        self.play(
            VariableWiggle(
                square,
                scale_value=lambda alpha: 1 + 3 * alpha,
                rotation_angle=lambda alpha: 0.5 * alpha,
                n_wiggles=16,
                run_time=5,
            )
        )
```  

---  

#### Destruction

Concrete animations meant to make mobjects disappear.

* `Shatter`: an Animation that disperses a mobject's family members into independent pieces that fly radially outward, spin, and fade. Pieces are removed from the scene on cleanup (if remover is True).
Supports dispersion distance, rotation amplitude, fade toggle and a seed for reproducible renders.

---  

#### Structural

* `AddToMobject`: an Animation that adds mobjects as submobjects to another mobject. It is similar to the ``Add`` animation, except it adds to another mobject and not to the scene itself.

* `RemoveFromMobject`: the mirror Animation of ``AddToMobject``.

---  

### UI  

Pre-made UI elements that can be added to scenes and customized.  

#### Buttons  

All buttons have a `transition` method that changes the state of the button to the next one in the order they are defined. It is also possible to pass a string name to transition to a specific state: `transition("PUSHED")`.
It is also possible to pass a callback parameter to a Button that will be called when a transition occurs. This callback takes 3 inputs: the button instance/the state name before the transition/the state name after the transition.

* `PushButton`: a 2-states button ("PUSHED"/"UNPUSHED") with a bevel effect

```python

from manim import *
from manim.utils.rate_functions import ease_in_back, ease_out_back

from manim_mjutils.ui.buttons import PushButton


class PushButtonDemo(Scene):
    def construct(self):
        d = Dot(color=GREEN)
        self.add(d)

        # the shape for the button
        base_shape = RoundedRectangle(
            corner_radius=0.3,
            width=3.0,
            height=1.5,
            fill_color=TEAL_E,
            fill_opacity=1,
            stroke_width=0,
        )

        def callback(button, state_from, state_to):
            if state_to == "PUSHED":
                d.set_color(RED)
            else:
                d.set_color(GREEN)

        button = PushButton(
            shape=base_shape,
            callback=callback,
            contents={
                "UNPUSHED": Text("Push Me"),
                "PUSHED": Text("Pushed!", fill_opacity=0.2),
            },
        )
        # customize any state value - will be updated after a transition
        button.states["UNPUSHED"]["shadow_opacity"] = 1.0
        r = BackgroundRectangle(button, fill_color=RED, buff=0.4)
        Group(r, button).to_edge(DOWN)

        self.add(r, button)
        self.wait()
        for _ in range(3):
            rate_func = ease_in_back if button.state == "UNPUSHED" else ease_out_back
            self.play(
                button.animate(rate_func=rate_func).transition(),
                run_time=0.5,
            )
            button.swap_content()
            self.wait()

```

* `HighlightButton`: a 2-states flat button ("INACTIVE"/"ACTIVE") with an highlighting effect.

* `ButtonGroup`: a VGroup of Buttons with a group level callback function. This allows to have buttons react to transition on other buttons in the same group.

```python

from manim import *
from manim.utils.rate_functions import ease_in_back, ease_out_back

from manim_mjutils.ui.buttons import ButtonGroup, HighlightButton, PushButton


class ButtonGroupDemo(Scene):
    def construct(self):
        # the shape for the button
        base_shape = RoundedRectangle(
            corner_radius=0.3,
            width=3.0,
            height=1.5,
            fill_color=TEAL_E,
            fill_opacity=1,
            stroke_width=0,
        )

        def callback(group, button, from_state, to_state):
            if to_state == "ACTIVE":
                for btn in group:
                    if btn is not button:
                        btn.transition("INACTIVE")

        tab1 = HighlightButton(shape=base_shape, contents=Text("Tab1"))
        tab2 = HighlightButton(shape=base_shape, contents=Text("Tab2"))
        tab3 = HighlightButton(shape=base_shape, contents=Text("Tab3"))
        tabs = ButtonGroup(tab1, tab2, tab3, callback=callback, direction=RIGHT, buff=0.4)
        self.add(tabs.shift(LEFT * 3))

        self.wait()
        tab1.transition("ACTIVE")
        self.wait()
        tab2.transition("ACTIVE")
        self.wait()
        tab3.transition("ACTIVE")
        self.wait()
        tab2.transition()
        self.wait()

```

* `ButtonDict`: a group of Buttons with a group level callback function and string labels access.  


#### Cursor  

A mouse cursor with assets management and auto-fadeout functionality.

```python

from manim import *
from manim.utils.rate_functions import ease_in_out_quad

from manim_mjutils.ui import Cursor


class CursorDemo(Scene):
    def construct(self) -> None:
        cursor = (
            Cursor(
                idle_duration=1, fade_duration=1, rate_func=ease_in_out_quad, speed=2
            )
            .set_fill(BLACK)
            .set_stroke(WHITE)
        )
        button1 = Rectangle().to_corner(UL)
        button2 = Rectangle().to_corner(UR)

        self.add(button1, button2, cursor)
        self.wait()
        self.play(
            cursor.click(
                button1,  # target
                lambda: self.add_sound(cursor.click_sound),  # optional callback
                button1.animate.scale(0.5),  # optional animation triggered by the click
            )
        )
        # cursor does not move for more than `idle_duration` => Fades out in
        # `fade_duration` seconds
        self.wait(2)
        cursor.set_shape(
            "HAND2",
            reset_timer=False,  # True by default
        )
        self.play(cursor.click(button2))  # only target
        self.wait()
```  

---

### 3D  

Helpers for 3D scenes.

#### CartesianCameraMixin

A Mixin class meant to be used with `ThreeDScene` or a subclass of it. It allows the use of (x, y, z) cartesian coordinates to position the camera.

```python
from manim import *
from manim_mjutils import CartesianCameraMixin


class CartesianCameraDemo(CartesianCameraMixin, ThreeDScene):
    def construct(self) -> None:
        axes = ThreeDAxes()
        axes.get_x_axis().set_color(RED)
        axes.get_y_axis().set_color(BLUE)
        axes.get_z_axis().set_color(GREEN)
        self.add(axes)

        self.wait()

        # run_time defined => animated
        self.set_camera_position([5, 5, 5], run_time=2)
        self.wait()

        # No run_time defined (0 by default) => instant repositioning
        # No position defined => default goes back to usual 2D view
        self.set_camera_position()
        self.wait()
```  

---

### Typing  

#### V

A simple function used to narrow the type of a Mobject to its vectorized counterpart.
Useful to narrow the return type of a function returning conditionally a Group or a VGroup for instance.

| input mob         | What type checkers will see    |
|-------------------|--------------------------------|
|  GroupDict        | VDict                          |
|  VDict            | VDict                          |
|  GroupDict|VDict  | VDict                          |
|  Group            | VGroup                         |
|  VGroup           | VGroup                         |
|  Group|VGroup     | VGroup                         |
|  Mobject          | VMobject                       |
|  VMobject         | VMobject                       |
|  Mobject|VMobject | VMobject                       |
|  3                | -warning-                      |
|  "string"         | -warning-                      |
|  Group|VDict      | Mixed unions are unpredictable |

If the `raise_` boolean parameter is ``True`` (default), a runtime check will be perfomed as well and an AssertionError will be raised if the input object is not a Mobject.

---

### Helpers  

Simple general purpose functions.

* `get_parent`: 

```
def get_parent(
    mobject: m.Mobject, root: m.Mobject | m.Scene
) -> m.Mobject | m.Scene | None:
    """Return the direct parent of ``mobject`` within ``root``'s family.
```
