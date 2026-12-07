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
