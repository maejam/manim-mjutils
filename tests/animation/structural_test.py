import manim as m

from manim_mjutils import AddToMobject
from manim_mjutils.animation.structural import RemoveFromMobject


# --------------------------------------------------------------------
# AddToMobject
# --------------------------------------------------------------------
def test_add_new_mobjects_as_submobjects():
    container = m.Mobject()
    sq, circ = m.Square(), m.Circle()
    AddToMobject(sq, circ, container=container).begin()
    assert container.submobjects == [sq, circ]


def test_default_adds_to_front():
    container = m.Mobject()
    existing = m.Dot()
    container.add(existing)
    new = m.Square()
    AddToMobject(new, container=container).begin()
    assert container.submobjects == [existing, new]


def test_to_back_adds_before_existing():
    container = m.Mobject()
    existing = m.Dot()
    container.add(existing)
    new = m.Square()
    AddToMobject(new, container=container, to_back=True).begin()
    assert container.submobjects == [new, existing]


def test_reorder_existing_to_front_without_duplication():
    container = m.Mobject()
    a, b, c = m.Square(), m.Circle(), m.Dot()
    container.add(a, b, c)
    AddToMobject(a, container=container).begin()
    assert container.submobjects == [b, c, a]


def test_reorder_existing_to_back():
    container = m.Mobject()
    a, b, c = m.Square(), m.Circle(), m.Dot()
    container.add(a, b, c)
    AddToMobject(c, container=container, to_back=True).begin()
    assert container.submobjects == [c, a, b]


def test_mixed_new_and_existing_in_one_call():
    container = m.Mobject()
    a, b = m.Square(), m.Circle()
    container.add(a, b)
    newcomer = m.Dot()
    AddToMobject(newcomer, a, container=container).begin()
    assert container.submobjects == [b, newcomer, a]


def test_begin_is_idempotent_when_adding():
    container = m.Mobject()
    a, b = m.Square(), m.Circle()
    container.add(a, b)

    anim = AddToMobject(b, container=container)
    anim.begin()
    state_after_first = list(container.submobjects)
    anim.begin()
    assert container.submobjects == state_after_first == [a, b]


def test_empty_call_is_a_no_op_when_adding():
    container = m.Mobject()
    container.add(sq := m.Square())
    AddToMobject(container=container).begin()
    assert container.submobjects == [sq]


def test_run_time_is_forwarded_when_adding():
    assert AddToMobject(m.Square(), container=m.Mobject(), run_time=1.5).run_time == 1.5


# --------------------------------------------------------------------
# RemoveFromMobject
# --------------------------------------------------------------------
def test_remove_mobjects_as_submobjects():
    container = m.Mobject()
    sq, circ = m.Square(), m.Circle()
    container.add(sq, circ)
    assert container.submobjects == [sq, circ]
    RemoveFromMobject(sq, container=container).begin()
    assert container.submobjects == [circ]


def test_begin_is_idempotent_when_removing():
    container = m.Mobject()
    a, b = m.Square(), m.Circle()
    container.add(a, b)

    anim = RemoveFromMobject(b, container=container)
    anim.begin()
    state_after_first = list(container.submobjects)
    anim.begin()
    assert container.submobjects == state_after_first == [a]


def test_empty_call_is_a_no_op_when_removing():
    container = m.Mobject()
    container.add(sq := m.Square())
    RemoveFromMobject(container=container).begin()
    assert container.submobjects == [sq]


def test_run_time_is_forwarded_when_removing():
    assert (
        RemoveFromMobject(m.Square(), container=m.Mobject(), run_time=1.5).run_time
        == 1.5
    )
