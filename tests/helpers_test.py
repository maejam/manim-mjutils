import manim as m

from manim_mjutils.helpers import get_parent


# --------------------------------------------------------------------
# get_parent
# --------------------------------------------------------------------
def make_tree():
    """
    root
      parent
        child
      sibling
    """
    root = m.Mobject()
    parent = m.Mobject()
    sibling = m.Mobject()
    child = m.Mobject()
    parent.add(child)
    root.add(parent, sibling)
    return root, parent, sibling, child


def test_direct_child_of_mobject_root():
    root, _, sibling, _ = make_tree()
    assert get_parent(sibling, root) is root


def test_child_finds_intermediate_parent():
    root, parent, _, child = make_tree()
    assert get_parent(child, root) is parent


def test_deeply_nested_mobject():
    root = m.Mobject()
    node = root
    for _ in range(10):
        child = m.Mobject()
        node.add(child)
        node = child
    leaf = m.Mobject()
    node.add(leaf)
    assert get_parent(leaf, root) is node


def test_mobject_absent_from_root_returns_none():
    root, _, _, _ = make_tree()
    stranger = m.Mobject()
    assert get_parent(stranger, root) is None


def test_mobject_equal_to_root_returns_none():
    root, _, _, _ = make_tree()
    assert get_parent(root, root) is None


def test_scene_direct_member_returns_scene():
    scene = m.Scene()
    mob = m.Mobject()
    scene.add(mob)
    assert get_parent(mob, scene) is scene


def test_scene_nested_mobject_returns_parent_mobject():
    scene = m.Scene()
    parent = m.Mobject()
    child = m.Mobject()
    parent.add(child)
    scene.add(parent)
    assert get_parent(child, scene) is parent


def test_scene_mobject_absent_returns_none():
    scene = m.Scene()
    parent = m.Mobject()
    scene.add(parent)
    stranger = m.Mobject()
    assert get_parent(stranger, scene) is None


def test_scene_only_child_subtree_searched():
    scene = m.Scene()
    outer = m.Mobject()
    inner = m.Mobject()
    leaf = m.Mobject()
    inner.add(leaf)
    outer.add(inner)
    scene.add(outer)
    assert get_parent(leaf, scene) is inner
    assert get_parent(inner, scene) is outer


def test_traversal_does_not_mutate_scene_mobjects():
    scene = m.Scene()
    mob = m.Mobject()
    scene.add(mob)
    before = list(scene.mobjects)
    get_parent(m.Mobject(), scene)
    assert scene.mobjects == before


def test_traversal_does_not_mutate_root_submobjects():
    root, _, _, _ = make_tree()
    before = list(root.submobjects)
    get_parent(m.Mobject(), root)
    assert root.submobjects == before
