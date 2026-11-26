import manim as m


def get_parent(
    mobject: m.Mobject, root: m.Mobject | m.Scene
) -> m.Mobject | m.Scene | None:
    """Return the direct parent of ``mobject`` within ``root``'s family.

    Parameters
    ----------
    mobject
        The mobject whose parent is to be found.
    root
        The mobject tree to search in. If a Mobject is passed, the search for
        ``mobject`` will be confined to that root submobjects. If a Scene is
        passed, the whole scene tree will be considered.

    Returns
    -------
    The direct parent of the mobject. Can be another mobject, the scene itself
    or ``None`` if ``mobject`` has no parent in ``root``.
    """
    stack = (
        list(root.submobjects) if isinstance(root, m.Mobject) else list(root.mobjects)
    )
    if any(submob is mobject for submob in stack):
        return root

    while stack:
        current = stack.pop()
        if any(submob is mobject for submob in current.submobjects):
            return current
        stack.extend(current.submobjects)
    return None
