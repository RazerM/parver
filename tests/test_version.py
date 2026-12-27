import pickle

import pytest
from hypothesis import HealthCheck, given, settings

from parver import Version
from parver._helpers import IMPLICIT_ZERO

from .strategies import version_strategy


def v(*args, **kwargs):
    return args, kwargs


@pytest.mark.parametrize(
    "vargs, s",
    [
        (v(release=1), "1"),
        (v(release=(1,)), "1"),
        (v(release=(1, 2)), "1.2"),
        # v
        (v(release=1, v=True), "v1"),
        (v(release=1, v=False), "1"),
        # epoch
        (v(release=1, epoch=IMPLICIT_ZERO), "1"),
        (v(release=1, epoch=0), "0!1"),
        (v(release=1, epoch=1), "1!1"),
        (v(release=1, pre_tag=None), "1"),
        # pre_tag with implicit pre
        (v(release=1, pre="", pre_tag="c"), "1c"),
        (v(release=1, pre="", pre_tag="rc"), "1rc"),
        (v(release=1, pre="", pre_tag="alpha"), "1alpha"),
        (v(release=1, pre="", pre_tag="a"), "1a"),
        (v(release=1, pre="", pre_tag="beta"), "1beta"),
        (v(release=1, pre="", pre_tag="b"), "1b"),
        (v(release=1, pre="", pre_tag="preview"), "1preview"),
        (v(release=1, pre="", pre_tag="pre"), "1pre"),
        # pre_tag with pre
        (v(release=1, pre=0, pre_tag="c"), "1c0"),
        (v(release=1, pre=1, pre_tag="rc"), "1rc1"),
        (v(release=1, pre=2, pre_tag="alpha"), "1alpha2"),
        (v(release=1, pre=3, pre_tag="a"), "1a3"),
        (v(release=1, pre=0, pre_tag="b"), "1b0"),
        (v(release=1, pre=0, pre_tag="preview"), "1preview0"),
        (v(release=1, pre=0, pre_tag="pre"), "1pre0"),
        # pre_tag with pre_sep1
        (v(release=1, pre="", pre_sep1=None, pre_tag="b"), "1b"),
        (v(release=1, pre="", pre_sep1=".", pre_tag="b"), "1.b"),
        (v(release=1, pre="", pre_sep1="-", pre_tag="b"), "1-b"),
        (v(release=1, pre="", pre_sep1="_", pre_tag="b"), "1_b"),
        # pre_tag with pre_sep2
        (v(release=2, pre=1, pre_sep2=None, pre_tag="b"), "2b1"),
        (v(release=2, pre=1, pre_sep2=".", pre_tag="b"), "2b.1"),
        (v(release=2, pre=1, pre_sep2="-", pre_tag="b"), "2b-1"),
        (v(release=2, pre=1, pre_sep2="_", pre_tag="b"), "2b_1"),
        # pre_tag with pre_sep1 and pre_sep2
        (v(release=2, pre=1, pre_sep1=".", pre_sep2=None, pre_tag="b"), "2.b1"),
        (v(release=2, pre=1, pre_sep1=".", pre_sep2=".", pre_tag="b"), "2.b.1"),
        (v(release=2, pre=1, pre_sep1=".", pre_sep2="-", pre_tag="b"), "2.b-1"),
        (v(release=2, pre=1, pre_sep1=".", pre_sep2="_", pre_tag="b"), "2.b_1"),
        # post
        (v(release=1, post=""), "1.post"),
        (v(release=1, post=0), "1.post0"),
        (v(release=1, post=1), "1.post1"),
        # post_tag
        (v(release=1, post=0, post_tag=None), "1-0"),
        (v(release=1, post="", post_tag="post"), "1.post"),
        (v(release=1, post="", post_tag="r"), "1.r"),
        (v(release=1, post="", post_tag="rev"), "1.rev"),
        # post with post_sep1
        (v(release=1, post="", post_sep1=None), "1post"),
        (v(release=1, post="", post_sep1="."), "1.post"),
        (v(release=1, post="", post_sep1="-"), "1-post"),
        (v(release=1, post="", post_sep1="_"), "1_post"),
        # post with post_sep2
        (v(release=2, post=1, post_sep2=None), "2.post1"),
        (v(release=2, post=1, post_sep2="."), "2.post.1"),
        (v(release=2, post=1, post_sep2="-"), "2.post-1"),
        (v(release=2, post=1, post_sep2="_"), "2.post_1"),
        # post with post_sep1 and post_sep2
        (v(release=2, post=1, post_sep1=".", post_sep2=None), "2.post1"),
        (v(release=2, post=1, post_sep1=".", post_sep2="."), "2.post.1"),
        (v(release=2, post=1, post_sep1=".", post_sep2="-"), "2.post-1"),
        (v(release=2, post=1, post_sep1=".", post_sep2="_"), "2.post_1"),
        # dev
        (v(release=1, dev=""), "1.dev"),
        (v(release=1, dev=0), "1.dev0"),
        (v(release=1, dev=1), "1.dev1"),
        # local
        (v(release=1, local=None), "1"),
        (v(release=1, local="a"), "1+a"),
        (v(release=1, local="0"), "1+0"),
        (v(release=1, local="a0"), "1+a0"),
        (v(release=1, local="a.0"), "1+a.0"),
        (v(release=1, local="0-0"), "1+0-0"),
        (v(release=1, local="0_a"), "1+0_a"),
    ],
)
def test_init(vargs, s):
    args, kwargs = vargs
    assert str(Version(*args, **kwargs)) == s


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pre": 1},
        {"pre_sep1": "."},
        {"pre_sep2": "."},
        {"pre_sep1": ".", "pre_sep2": "."},
        {"post_tag": None},
        {"post_tag": None, "post": ""},
        {"post_tag": None, "post_sep1": "."},
        {"post_tag": None, "post_sep2": "."},
        {"post_tag": None, "post_sep1": ".", "post_sep2": "."},
        {"pre_tag": "a"},
        {"dev": None, "dev_sep1": "."},
        {"dev": None, "dev_sep2": "."},
        {"dev_tag": "dev"},
        {"dev": None, "post_sep1": "."},
        {"dev": None, "post_sep2": "."},
    ],
)
def test_invalid(kwargs):
    """Test bad keyword combinations."""
    with pytest.raises(ValueError):
        Version(release=1, **kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"release": "1"},
        {"v": 3},
        {"post": True},
        {"post": 1, "post_tag": 1},
        {"epoch": "1"},
        {"pre_tag": "b", "pre": "2"},
        {"post": "3"},
        {"dev": "3"},
        {"dev": 1, "dev_tag": 1},
        {"local": [1, "abc"]},
        {"local": 1},
    ],
)
def test_validation_type(kwargs):
    if "release" not in kwargs:
        kwargs["release"] = 1

    with pytest.raises(TypeError):
        # print so we can see output when test fails
        print(Version(**kwargs))


@pytest.mark.parametrize(
    "release, exc, match",
    [
        ([], ValueError, "'release' cannot be empty"),
        (-1, ValueError, r"'release' must be non-negative \(got -1\)"),
        ([4, -1], ValueError, r"'release' must be non-negative \(got -1\)"),
        ([4, "a"], TypeError, r"'release' must be.*int"),
        ([4, True], TypeError, r"'release' must not be a bool"),
    ],
)
def test_release_validation(release, exc, match):
    with pytest.raises(exc, match=match):
        Version(release=release)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pre_tag": "alph"},
        {"pre_tag": "a", "pre_sep1": "x"},
        {"pre_tag": "a", "pre_sep2": "x"},
        {"post": 1, "post_tag": "foo"},
        {"post": 1, "post_sep1": "x"},
        {"post": 1, "post_sep2": "x"},
        {"dev": 4, "dev_tag": "foo"},
        {"dev": 4, "dev_sep1": "y"},
        {"dev": 4, "dev_sep2": "y"},
        {"post_tag": None, "post": 1, "post_sep1": "."},
        {"post_tag": None, "post": 1, "post_sep2": "."},
        {"epoch": -1},
        {"pre_tag": "a", "pre": -1},
        {"post": -1},
        {"dev": -1},
    ],
)
def test_validation_value(kwargs):
    kwargs.setdefault("release", 1)

    with pytest.raises(ValueError):
        # print so we can see output when test fails
        print(Version(**kwargs))


@pytest.mark.parametrize(
    "kwargs, values, version",
    [
        (
            {"release": 1},
            {
                "release": (1,),
                "v": None,
                "epoch": 0,
                "epoch_implicit": True,
                "pre_tag": None,
                "pre": None,
                "pre_implicit": False,
                "pre_sep1": None,
                "pre_sep2": None,
                "post": None,
                "post_tag": None,
                "post_implicit": False,
                "post_sep1": None,
                "post_sep2": None,
                "dev": None,
                "dev_implicit": False,
                "dev_sep1": None,
                "dev_sep2": None,
                "local": None,
            },
            "1",
        ),
        (
            {"epoch": 0},
            {"epoch": 0, "epoch_implicit": False},
            "0!1",
        ),
        (
            {"pre": "", "pre_tag": "b"},
            {
                "pre": 0,
                "pre_tag": "b",
                "pre_implicit": True,
                "pre_sep1": None,
                "pre_sep2": None,
            },
            "1b",
        ),
        (
            {"pre": 0, "pre_tag": "a"},
            {
                "pre": 0,
                "pre_tag": "a",
                "pre_implicit": False,
                "pre_sep1": None,
                "pre_sep2": None,
            },
            "1a0",
        ),
        (
            {"pre": 2, "pre_tag": "pre", "pre_sep1": "-", "pre_sep2": "."},
            {
                "pre": 2,
                "pre_tag": "pre",
                "pre_implicit": False,
                "pre_sep1": "-",
                "pre_sep2": ".",
            },
            "1-pre.2",
        ),
        (
            {"post": ""},
            {
                "post": 0,
                "post_tag": "post",
                "post_implicit": True,
                "post_sep1": ".",
                "post_sep2": None,
            },
            "1.post",
        ),
        (
            {"post": "", "post_sep2": "."},
            {
                "post": 0,
                "post_tag": "post",
                "post_implicit": True,
                "post_sep1": ".",
                "post_sep2": ".",
            },
            "1.post.",
        ),
        (
            {"post": 0},
            {
                "post": 0,
                "post_tag": "post",
                "post_implicit": False,
                "post_sep1": ".",
                "post_sep2": None,
            },
            "1.post0",
        ),
        (
            {"post": 0, "post_tag": None},
            {
                "post": 0,
                "post_tag": None,
                "post_implicit": False,
                "post_sep1": "-",
                "post_sep2": None,
            },
            "1-0",
        ),
        (
            {"post": 3, "post_tag": "rev", "post_sep1": "-", "post_sep2": "_"},
            {
                "post": 3,
                "post_tag": "rev",
                "post_implicit": False,
                "post_sep1": "-",
                "post_sep2": "_",
            },
            "1-rev_3",
        ),
        (
            {"dev": ""},
            {"dev": 0, "dev_tag": "dev", "dev_implicit": True, "dev_sep1": "."},
            "1.dev",
        ),
        (
            {"dev": 2},
            {"dev": 2, "dev_tag": "dev", "dev_implicit": False, "dev_sep1": "."},
            "1.dev2",
        ),
        (
            {"dev": 0, "dev_sep1": "-"},
            {"dev": 0, "dev_tag": "dev", "dev_implicit": False, "dev_sep1": "-"},
            "1-dev0",
        ),
        (
            {"dev": 0, "dev_sep2": "-"},
            {
                "dev": 0,
                "dev_tag": "dev",
                "dev_implicit": False,
                "dev_sep1": ".",
                "dev_sep2": "-",
            },
            "1.dev-0",
        ),
        (
            {"local": "a.b"},
            {"local": "a.b"},
            "1+a.b",
        ),
    ],
)
def test_attributes(kwargs, values, version):
    # save us repeating ourselves in test data above
    kwargs.setdefault("release", 1)

    v = Version(**kwargs)
    assert str(v) == version
    for key, value in values.items():
        assert getattr(v, key) == value, key


def test_version_is_immutable():
    version = Version.parse("1")

    with pytest.raises(AttributeError, match="immutable"):
        version.release = (2,)

    with pytest.raises(AttributeError, match="immutable"):
        version._key = ()

    with pytest.raises(AttributeError, match="immutable"):
        version.extra = 1

    with pytest.raises(AttributeError, match="immutable"):
        del version.release


def test_version_roundtrips_with_pickle():
    version = Version.parse("v1.02.DEV3+LOCAL")

    reloaded = pickle.loads(pickle.dumps(version))

    assert reloaded == version
    assert str(reloaded) == str(version)
    with pytest.raises(AttributeError, match="immutable"):
        reloaded.release = (2,)


@given(version_strategy())
@settings(suppress_health_check=[HealthCheck.too_slow])
def test_replace_roundtrip(version):
    """All the logic inside replace() is in converting the attributes to the
    form expected by __init__, so this function tests most of that.
    """
    assert version.replace() == version


@pytest.mark.parametrize(
    "before, kwargs, after",
    [
        (
            "v0!1.2.alpha-3_rev.4_dev5+l.6",
            {
                "release": (2, 1),
                "epoch": IMPLICIT_ZERO,
                "v": None,
                "pre_tag": "a",
                "pre_sep1": None,
                "pre_sep2": None,
                "post_tag": "post",
                "post_sep1": ".",
                "post_sep2": None,
                "dev_sep1": ".",
                "dev_sep2": ".",
                "local": None,
            },
            "2.1a3.post4.dev.5",
        ),
        (
            "2.1a3.post4.dev5",
            {
                "release": (1, 2),
                "epoch": 0,
                "v": "v",
                "pre_tag": "alpha",
                "pre_sep1": ".",
                "pre_sep2": "-",
                "post_tag": "rev",
                "post_sep1": "_",
                "post_sep2": ".",
                "dev_sep1": "_",
                "dev_sep2": "-",
                "local": "l.6",
            },
            "v0!1.2.alpha-3_rev.4_dev-5+l.6",
        ),
        (
            "2.post4",
            {"post_tag": None},
            "2-4",
        ),
        (
            "1.2.alpha-3_rev.4_dev5",
            {"pre": None, "post": None, "dev": None},
            "1.2",
        ),
        (
            "1.2",
            {"pre": None, "post": None, "dev": None},
            "1.2",
        ),
        # Verify that the dot between post and dev is parsed as dev_sep1 and
        # not post_sep2
        (
            "1.post.dev",
            {"post": None},
            "1.dev",
        ),
        # Verify that the dot between pre and dev is parsed as dev_sep1 and
        # not pre_sep2
        (
            "1.pre.dev",
            {"pre": None},
            "1.dev",
        ),
        # Verify that the dot between pre and post is parsed as post_sep1 and
        # not pre_sep2
        (
            "1.pre.post",
            {"pre": None},
            "1.post",
        ),
    ],
)
def test_replace(before, kwargs, after):
    """Make sure the keys we expect are passed through."""
    assert str(Version.parse(before).replace(**kwargs)) == after


@pytest.mark.parametrize(
    "before, index, after",
    [
        ("1", 0, "2"),
        ("1", 1, "1.1"),
        ("1", 2, "1.0.1"),
        ("1.1", 0, "2.0"),
        ("1.1", 1, "1.2"),
        ("1.1", 2, "1.1.1"),
        ("1.1", 3, "1.1.0.1"),
        ("0.1.dev1", 0, "1.0"),
        ("1.2rc2", 1, "1.3"),
        ("1.0.pre.dev", 0, "2.0"),
        ("1!02.03a4.post5.dev6+local", 0, "1!03.00.post5+local"),
        ("4.3.2.1", 2, "4.3.3.0"),
        ("2026.04.09", 0, "2027.00.00"),
        ("2026.04.09", 1, "2026.05.00"),
    ],
)
def test_bump_release(before, index, after):
    assert str(Version.parse(before).bump_release(index=index)) == after


def test_bump_release_resets_plain_int_tail_to_plain_zero():
    version = Version(release=(1, 2)).bump_release(index=0)

    assert str(version) == "2.0"
    assert version.release == (2, 0)
    assert type(version.release[1]) is int


@pytest.mark.parametrize(
    ("before", "expected"),
    [
        ("1.09", "2.00"),
        ("1.10", "2.0"),
        ("1.9", "2.0"),
    ],
)
def test_bump_release_preserves_padded_width_preference_across_operations(
    before, expected
):
    version = Version.parse(before).bump_release(index=1).bump_release(index=0)
    assert str(version) == expected


def test_parse_release_width_only_preserved_for_leading_zeros():
    padded_version = Version.parse("1.09").bump_release(index=0)
    plain_version = Version.parse("1.10").bump_release(index=0)

    assert str(padded_version) == "2.00"
    assert str(plain_version) == "2.0"
    assert type(plain_version.release[1]) is int


@pytest.mark.parametrize(
    ("before", "index", "width", "after"),
    [
        ("1.4", 1, 2, "1.05"),
        ("1", 1, 2, "1.01"),
    ],
)
def test_bump_release_width(before, index, width, after):
    version = Version.parse(before).bump_release(index=index, width=width)
    assert str(version) == after


@pytest.mark.parametrize(
    "before, index, value, after",
    [
        ("2", 0, 1, "1"),
        ("2", 0, 2, "2"),
        ("2", 0, 3, "3"),
        ("2", 1, 3, "2.3"),
        ("2", 2, 3, "2.0.3"),
        ("2.4", 0, 4, "4.0"),
        ("2.4", 1, 6, "2.6"),
        ("2.4", 2, 6, "2.4.6"),
        ("2.4", 3, 6, "2.4.0.6"),
        ("2.4b1.dev3", 1, 6, "2.6"),
        ("4.3.2.1", 1, 5, "4.5.0.0"),
        # e.g. CalVer
        ("2017.4", 0, 2018, "2018.0"),
        ("17.5.1", 0, 18, "18.0.0"),
        ("18.0.0", 1, 2, "18.2.0"),
        ("2026.04.09", 0, 2027, "2027.00.00"),
        ("2026.04.09", 1, 5, "2026.05.00"),
    ],
)
def test_bump_release_to(before, index, value, after):
    v = Version.parse(before).bump_release_to(index=index, value=value)
    assert str(v) == after


@pytest.mark.parametrize(
    ("before", "index", "value", "width", "after"),
    [
        ("2025.04", 1, 5, 2, "2025.05"),
        ("2025", 1, 5, 2, "2025.05"),
    ],
)
def test_bump_release_to_width(before, index, value, width, after):
    v = Version.parse(before).bump_release_to(index=index, value=value, width=width)
    assert str(v) == after


@pytest.mark.parametrize(
    "before, index, value, after",
    [
        ("2", 0, 1, "1"),
        ("2", 0, 2, "2"),
        ("2", 0, 3, "3"),
        ("2", 1, 3, "2.3"),
        ("2", 2, 3, "2.0.3"),
        ("2.4", 0, 4, "4.4"),
        ("2.4", 1, 6, "2.6"),
        ("2.4", 2, 6, "2.4.6"),
        ("2.4", 3, 6, "2.4.0.6"),
        ("2.0.4", 1, 3, "2.3.4"),
        ("2.4b1.dev3", 1, 6, "2.6b1.dev3"),
        ("4.3.2.1", 1, 5, "4.5.2.1"),
    ],
)
def test_set_release(before, index, value, after):
    v = Version.parse(before).set_release(index=index, value=value)
    assert str(v) == after


@pytest.mark.parametrize(
    ("before", "index", "value", "width", "after"),
    [
        ("2026.05", 1, 6, None, "2026.06"),
        ("2026.5", 1, 6, 2, "2026.06"),
    ],
)
def test_set_release_width(before, index, value, width, after):
    v = Version.parse(before).set_release(index=index, value=value, width=width)
    assert str(v) == after


@pytest.mark.parametrize(
    "index, exc",
    [
        ("1", TypeError),
        (1.1, TypeError),
        (-1, ValueError),
    ],
)
def test_bump_release_error(index, exc):
    with pytest.raises(exc):
        print(Version(release=1).bump_release(index=index))


@pytest.mark.parametrize(
    "by",
    [
        "1",
        1.1,
        None,
    ],
)
def test_bump_by_error(by):
    v = Version(release=1)

    with pytest.raises(TypeError):
        v.bump_epoch(by=by)

    with pytest.raises(TypeError):
        v.bump_dev(by=by)

    with pytest.raises(TypeError):
        v.bump_pre("a", by=by)

    with pytest.raises(TypeError):
        v.bump_post(by=by)


def test_bump_by_value_error():
    v = Version(release=1)

    with pytest.raises(ValueError, match="negative"):
        v.bump_epoch(by=-1)

    with pytest.raises(ValueError, match="negative"):
        v.bump_dev(by=-1)

    with pytest.raises(ValueError, match="negative"):
        v.bump_pre(by=-1)

    with pytest.raises(ValueError, match="negative"):
        v.bump_post(by=-1)


@pytest.mark.parametrize(
    "before, tag, kwargs, after",
    [
        ("1", "a", {}, "1a0"),
        ("1", "a", {"by": 2}, "1a1"),
        ("1a0", None, {}, "1a1"),
        ("1a", None, {}, "1a1"),
        ("1a", "a", {}, "1a1"),
        ("1.b-0", None, {}, "1.b-1"),
        ("1a1", None, {"by": -1}, "1a0"),
    ],
)
def test_bump_pre(before, tag, kwargs, after):
    assert str(Version.parse(before).bump_pre(tag, **kwargs)) == after


@pytest.mark.parametrize(
    ("before", "tag", "kwargs", "after"),
    [
        ("1", "a", {"width": 2}, "1a00"),
        ("1a04", None, {"width": 1}, "1a5"),
    ],
)
def test_bump_pre_width(before, tag, kwargs, after):
    assert str(Version.parse(before).bump_pre(tag, **kwargs)) == after


@pytest.mark.parametrize(
    "version, tag",
    [
        ("1.2", None),
        ("1.2a", "b"),
    ],
)
def test_bump_pre_error(version, tag):
    with pytest.raises(ValueError):
        print(Version.parse(version).bump_pre(tag))


@pytest.mark.parametrize(
    "before, kwargs, after",
    [
        ("1", {}, "1.post0"),
        ("1", {"by": 2}, "1.post1"),
        ("1.post0", {}, "1.post1"),
        ("1rev", {}, "1rev1"),
        ("1-0", {}, "1-1"),
        ("1-0", {"tag": "post"}, "1.post1"),
        ("1-post_0", {"tag": None}, "1-1"),
        ("1.post1", {"by": -1}, "1.post0"),
    ],
)
def test_bump_post(before, kwargs, after):
    assert str(Version.parse(before).bump_post(**kwargs)) == after


@pytest.mark.parametrize(
    ("before", "kwargs", "after"),
    [
        ("1", {"width": 2}, "1.post00"),
        ("1.post04", {"width": 1}, "1.post5"),
    ],
)
def test_bump_post_width(before, kwargs, after):
    assert str(Version.parse(before).bump_post(**kwargs)) == after


@pytest.mark.parametrize(
    "before, kwargs, after",
    [
        ("1", {}, "1.dev0"),
        ("1", {"by": 2}, "1.dev1"),
        ("1.dev0", {}, "1.dev1"),
        ("1-dev1", {}, "1-dev2"),
        ("1-dev1", {"by": -1}, "1-dev0"),
        ("1-DEV1", {}, "1-DEV2"),
        ("1-DEV1", {"tag": "dev"}, "1-dev2"),
    ],
)
def test_bump_dev(before, kwargs, after):
    assert str(Version.parse(before).bump_dev(**kwargs)) == after


@pytest.mark.parametrize(
    ("before", "kwargs", "after"),
    [
        ("1", {"width": 2}, "1.dev00"),
        ("1.dev04", {"width": 1}, "1.dev5"),
    ],
)
def test_bump_dev_width(before, kwargs, after):
    assert str(Version.parse(before).bump_dev(**kwargs)) == after


@pytest.mark.parametrize(
    "before, kwargs, after",
    [
        ("2", {}, "1!2"),
        ("2", {"by": 2}, "2!2"),
        ("0!3", {}, "1!3"),
        ("1!4", {}, "2!4"),
        ("1!4", {"by": -1}, "0!4"),
        ("1!4", {"by": 2}, "3!4"),
    ],
)
def test_bump_epoch(before, kwargs, after):
    assert str(Version.parse(before).bump_epoch(**kwargs)) == after


@pytest.mark.parametrize(
    ("before", "kwargs", "after"),
    [
        ("2", {"width": 2}, "01!2"),
        ("04!2", {"width": 1}, "5!2"),
    ],
)
def test_bump_epoch_width(before, kwargs, after):
    assert str(Version.parse(before).bump_epoch(**kwargs)) == after


@pytest.mark.parametrize(
    "arg, expected",
    [
        (1, (1,)),
        ([1], (1,)),
        ((1, 2), (1, 2)),
        ([1, 2], (1, 2)),
        # range is a Sequence
        (range(1, 3), (1, 2)),
        # An iterable that is not also a sequence
        ((x for x in range(1, 3)), (1, 2)),
    ],
)
def test_release_tuple(arg, expected):
    v = Version(release=arg)
    assert isinstance(v.release, tuple)
    assert v.release == expected


@pytest.mark.parametrize(
    "version",
    [
        "1a",
        "1alpha",
        "1a1",
    ],
)
def test_is_alpha(version):
    v = Version.parse(version)
    assert v.is_alpha
    assert not v.is_beta
    assert not v.is_release_candidate


@pytest.mark.parametrize(
    "version",
    [
        "1b",
        "1beta",
        "1b1",
    ],
)
def test_is_beta(version):
    v = Version.parse(version)
    assert not v.is_alpha
    assert v.is_beta
    assert not v.is_release_candidate


@pytest.mark.parametrize(
    "version",
    [
        "1rc",
        "1c",
        "1pre",
        "1preview",
        "1rc1",
    ],
)
def test_is_release_candidate(version):
    v = Version.parse(version)
    assert not v.is_alpha
    assert not v.is_beta
    assert v.is_release_candidate


def test_ambiguous():
    with pytest.raises(ValueError, match=r"post_tag.*pre"):
        Version(release=1, pre="", pre_tag="rc", post=2, post_tag=None)

    v = Version(release=1, pre="", pre_tag="rc", pre_sep2=".", post=2, post_tag=None)
    assert str(v) == "1rc.-2"
    assert str(v.normalize()) == "1rc0.post2"


@pytest.mark.parametrize(
    "before, after, kwargs",
    [
        ("1.0", "1", {}),
        ("1.0.0", "1", {}),
        ("1.0.0", "1.0", {"min_length": 2}),
        ("1", "1.0", {"min_length": 2}),
        ("0.0", "0", {}),
        ("1.0.2", "1.0.2", {}),
        ("1.0.2", "1.0.2", {"min_length": 1}),
        ("1.0.2.0", "1.0.2", {}),
        ("1.2.0", "1.2", {}),
    ],
)
def test_truncate(before, after, kwargs):
    v = Version.parse(before).truncate(**kwargs)
    assert str(v) == after


def test_truncate_error():
    with pytest.raises(TypeError, match="min_length"):
        Version.parse("1").truncate(min_length="banana")

    with pytest.raises(ValueError, match="min_length"):
        Version.parse("1").truncate(min_length=0)


def test_public_module():
    assert Version.__module__ == "parver"
