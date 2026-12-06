"""Emit a build/install runtime identity for the Linux QA bundle."""

import platform
import sys


def main() -> None:
    version = sys.version_info[:2]
    if (
        sys.platform != "linux"
        or platform.machine() != "x86_64"
        or sys.implementation.name != "cpython"
        or version not in {(3, 11), (3, 12)}
    ):
        raise SystemExit("QA_RUNTIME_UNSUPPORTED")
    print(f"linux-x86_64-cpython-{version[0]}.{version[1]}")


if __name__ == "__main__":
    main()
