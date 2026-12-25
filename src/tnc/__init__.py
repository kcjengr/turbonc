#!/usr/bin/env python

"""Main entry point for TurboNC.

This module contains the code necessary to be able to launch TurboNC
directly from the command line, without using qtpyvcp. It handles
parsing command line args and starting the main application.

Example:
    Assuming the dir this file is located in is on the PATH, you can
    launch TurboNC by saying::

        $ tnc --ini=/path/to/config.ini [options ...]

    Run with the --help option to print a full list of options.

"""

import os
import subprocess
import sys
from pathlib import Path

import qtpyvcp

# Version detection - use installed package version if available, otherwise fall back to git
try:
    from importlib.metadata import version, PackageNotFoundError
    try:
        __version__ = version("turbonc")
        # Check for placeholder version from editable installs
        if __version__ in ("0.0", "0.0.0"):
            raise PackageNotFoundError
    except PackageNotFoundError:
        # Development mode - use dunamai to extract version from git
        from dunamai import Version
        # Use module's parent directory (repo root) for git operations.
        # No custom pattern: the default accepts both v1.2.3 and 1.2.3 tags.
        module_dir = Path(__file__).parent.parent.parent
        __version__ = Version.from_git(path=module_dir).serialize()
except Exception:  # noqa: BLE001 - never fail import because version lookup failed
    __version__ = "0+unknown"

VCP_DIR = os.path.realpath(os.path.dirname(__file__))
VCP_CONFIG_FILE = os.path.join(VCP_DIR, "config.yml")

# QtPyVCP refuses to launch unless /tmp/linuxcnc.lock exists (it is created
# by the linuxcnc startup script). tnc is a standalone entry point, so when
# LinuxCNC is not already running it delegates to the ``linuxcnc`` launcher
# script, which boots LinuxCNC (server + realtime + HAL + task), creates the
# lock file, and then launches the VCP display (per [DISPLAY]DISPLAY in the
# INI file). Delegating avoids double-registering the "qtpyvcp" HAL
# component, which would raise hal.error: File exists.
LOCK_FILE = "/tmp/linuxcnc.lock"

# Preferred location of the in-place linuxcnc launcher script. Falls back to
# a ``linuxcnc`` binary on PATH if the in-place copy is missing.
_LINUXCNC_LAUNCHER = "/home/turboss/Dev/CNC/linuxcnc/scripts/linuxcnc"


def _find_linuxcnc_launcher():
    """Return an executable path to the linuxcnc launcher, or None."""
    if os.path.isfile(_LINUXCNC_LAUNCHER) and os.access(_LINUXCNC_LAUNCHER, os.X_OK):
        return _LINUXCNC_LAUNCHER
    import shutil
    return shutil.which("linuxcnc")


def main(opts=None):

    if opts is None:
        from qtpyvcp.utilities.opt_parser import parse_opts

        opts = parse_opts(vcp_cmd="tnc", vcp_name="TurBoNC", vcp_version=__version__)

    ini_file = getattr(opts, "ini", None)

    # If LinuxCNC is not already running, delegate to its launcher so it can
    # boot the full machine (and launch the VCP display) before QtPyVCP runs.
    if ini_file and not os.path.exists(LOCK_FILE):
        launcher = _find_linuxcnc_launcher()
        if launcher is None:
            print("ERROR: LinuxCNC is not running and the 'linuxcnc' launcher "
                  "could not be found.")
            sys.exit(1)
        # The launcher cd's into the INI directory itself; pass an absolute path.
        os.execvp(launcher, [launcher, ini_file])

    # LinuxCNC is already running (lock file exists): launch the VCP directly.
    qtpyvcp.run_vcp(opts, VCP_CONFIG_FILE)


if __name__ == "__main__":
    main()

