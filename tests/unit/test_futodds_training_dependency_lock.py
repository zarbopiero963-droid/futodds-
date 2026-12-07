"""Verify the worker refuses version drift and extra or ambiguous distributions."""
import pytest

from scripts.futodds_training_dependency_lock import compare, parse_lock


@pytest.mark.fast
def test_exact_pins_support_standard_normalization():
    expected = parse_lock(b"NumPy==2.3.5\ntyping_extensions==4.16.0\n")
    compare(expected, [("numpy","2.3.5"),("Typing.Extensions","4.16.0"),
                       ("pip","25.3"),("FUTODDS","0.1.0")],"0.1.0")


@pytest.mark.hard
@pytest.mark.parametrize("lock", [b"Numpy>=2\n", b"a==1\nA==2\n", b"pip==25.3\n", b""])
def test_dependency_lock_refuses_non_exact_or_ambiguous_pin(lock):
    with pytest.raises(ValueError):
        parse_lock(lock)


@pytest.mark.hard
@pytest.mark.parametrize("extra", [
    [("numpy","2.3.4")], [("numpy","2.3.5"),("pandas","2.3.3")],
    [("numpy","2.3.5"),("NumPy","2.3.5")], [],
])
def test_dependency_lock_refuses_installed_drift(extra):
    with pytest.raises(ValueError):
        compare({"numpy":"2.3.5"}, [("futodds","0.1.0"),*extra], "0.1.0")


@pytest.mark.fast
@pytest.mark.parametrize("platform, expect_colorama", [("linux",False),("darwin",False),("win32",True)])
def test_windows_transitive_dependency_is_exact_and_only_on_windows(platform, expect_colorama):
    from pathlib import Path

    lock = (Path(__file__).resolve().parents[2]/"requirements.lock").read_bytes()
    expected = parse_lock(lock,platform=platform)
    assert ("colorama" in expected) is expect_colorama
    assert len(expected) == (26 if expect_colorama else 25)
    if expect_colorama:
        assert expected["colorama"] == "0.4.6"
        with pytest.raises(ValueError,match="differ"):
            compare(expected,[("futodds","0.1.0"),*((n,v) for n,v in expected.items() if n!="colorama")],"0.1.0")


@pytest.mark.hard
@pytest.mark.parametrize("line", [
    b'colorama==0.4.6; sys_platform != "win32"\n',
    b'colorama==0.4.6; sys_platform == "win32" or extra == "dev"\n',
    b'Colorama==0.4.6\ncolorama==0.4.6; sys_platform == "win32"\n',
])
def test_conditional_lock_never_ignores_unknown_conditions_or_duplicates(line):
    with pytest.raises(ValueError):
        parse_lock(b"pytest==8.4.2\n"+line,platform="linux")
