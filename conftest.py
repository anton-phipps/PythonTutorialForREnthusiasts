"""Pytest configuration and local environment compatibility shims.

Some older statsmodels releases (0.14.x) import a private SciPy helper that was
removed in SciPy 1.18. The shim below restores the helper when it is missing so
the tutorial examples can run in this environment. It is a no-op on compatible
version pairs.

Pin compatible versions in a clean environment instead of relying on this:

    scipy<1.18
    statsmodels>=0.14.4
"""

from __future__ import annotations

import os
import sys

import numpy as np

os.environ.setdefault("MPLBACKEND", "Agg")

# PyTensor's C compiler probe can fail on some macOS/LLVM combinations
# (for example, a linker flag rendered as "-ld64"). Falling back to its Python
# backend keeps the PyMC lesson runnable. Linux users keep the C backend.
if sys.platform == "darwin":
    os.environ.setdefault("PYTENSOR_FLAGS", "cxx=")


def _install_scipy_compat() -> None:
    try:
        import scipy._lib._util as scipy_util
    except Exception:  # pragma: no cover - SciPy is a core dependency
        return

    if hasattr(scipy_util, "_lazywhere"):
        return

    def _lazywhere(cond, arrays, f, fillvalue=None, f2=None):
        """Minimal compatible implementation of SciPy's removed helper."""
        condition = np.asarray(cond)
        if f2 is None:
            return np.where(condition, f(*arrays), fillvalue)
        return np.where(condition, f(*arrays), f2(*arrays))

    scipy_util._lazywhere = _lazywhere


_install_scipy_compat()
