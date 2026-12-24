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
import qtpyvcp
from pathlib import Path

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


def main(opts=None):

    if opts is None:
        from qtpyvcp.utilities.opt_parser import parse_opts

        opts = parse_opts(vcp_cmd="tnc", vcp_name="TurBoNC", vcp_version=__version__)

    qtpyvcp.run_vcp(opts, VCP_CONFIG_FILE)


if __name__ == "__main__":
    main()

