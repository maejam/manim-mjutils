from __future__ import annotations

from typing import Any

import manim as m


class AddToMobject(m.Animation):
    """Add Mobjects as submobjects to another Mobject.

    This is similar to the ``Add`` animation except it adds the provided Mobjects to
    another Mobject and not to the Scene.

    Parameters
    ----------
    *mobjects
        The mobjects to add as submobjects.
    container
        The target mobject to add the mobjects to.
    to_back
        Whether to add the mobjects to the back of the other, already present,
        submobjects.
    run_time
        The duration of the animation after adding the ``mobjects``. Defaults to 0,
        which means this is an instant animation without extra wait time after adding
        them.
    **kwargs
        Additional arguments to pass to the parent :class:`Animation` class.
    """

    def __init__(
        self,
        *mobjects: m.Mobject,
        container: m.Mobject,
        to_back: bool = False,
        run_time: float = 0.0,
        **kwargs: Any,
    ) -> None:
        super().__init__(None, run_time=run_time, **kwargs)
        self._mobjects = mobjects
        self._container = container
        self._to_back = to_back
        self._scene: m.Scene | None = None

    def _setup_scene(self, scene: m.Scene) -> None:
        super()._setup_scene(scene)
        self._scene = scene

    def begin(self) -> None:
        mobs = list(self._mobjects)
        self._container.remove(*mobs)
        if self._to_back:
            self._container.add_to_back(*mobs)
        else:
            self._container.add(*mobs)

        # NOTE: Cairo classifies static/moving mobjects once per play call, so anything
        # added mid-play needs the classification refreshed to render correctly.
        # eg: an AnimationGroup including an AddToMobject would not be repainted
        # properly.
        scene = self._scene
        if scene is None:
            return
        assert scene.animations is not None
        scene.moving_mobjects, scene.static_mobjects = (
            scene.get_moving_and_static_mobjects(scene.animations)
        )


class RemoveFromMobject(m.Animation):
    """Remove Mobjects from the submobjects of another Mobject.

    The mirror Animation of ``AddToMobject``.

    Parameters
    ----------
    *mobjects
        The mobjects to remove.
    container
        The mobject to remove the mobjects from.
    to_back
        Unused. Kept for symmetry with :class:`AddToMobject` so the two classes are
        interchangeable when replaying a recorded timeline in reverse.
    run_time
        The duration of the animation after removing the ``mobjects``. Defaults to 0,
        which means this is an instant animation without extra wait time after removing
        them.
    **kwargs
        Additional arguments to pass to the parent :class:`Animation` class.
    """

    def __init__(
        self,
        *mobjects: m.Mobject,
        container: m.Mobject,
        to_back: bool = False,
        run_time: float = 0.0,
        **kwargs: Any,
    ) -> None:
        super().__init__(None, run_time=run_time, **kwargs)
        self._mobjects = mobjects
        self._container = container
        self._scene: m.Scene | None = None

    def _setup_scene(self, scene: m.Scene) -> None:
        super()._setup_scene(scene)
        self._scene = scene

    def begin(self) -> None:
        for mob in self._mobjects:
            for submob in mob.get_family():
                submob.clear_updaters()
        self._container.remove(*self._mobjects)

        # NOTE: Cairo classifies static/moving mobjects once per play call, so anything
        # removed mid-play needs the classification refreshed to render correctly.
        # eg: an AnimationGroup including a RemoveFromMobject would not be repainted
        # properly.
        scene = self._scene
        if scene is None:
            return
        assert scene.animations is not None
        scene.moving_mobjects, scene.static_mobjects = (
            scene.get_moving_and_static_mobjects(scene.animations)
        )
