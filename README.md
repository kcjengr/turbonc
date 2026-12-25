# TurBoNC

TurBoNC is a QtPyVCP virtual control panel (VCP) for LinuxCNC. It provides a
machine-control interface built with PySide6 and integrates with LinuxCNC
through QtPyVCP's status, position, tool-table, offset-table, notification,
backplot, and action APIs.

The repository contains both the installable `TurBoNC` Python package and
example LinuxCNC configurations for testing the interface without connected
hardware.

## Requirements

TurBoNC is developed and packaged for:

- Debian 13 (Trixie)
- LinuxCNC 2.9.x or newer, with a QtPyVCP-compatible installation
- Python 3.11 or newer
- QtPyVCP with PySide6

The Python package declares PySide6 and `dunamai` (used for the git-based
version fallback in editable checkouts). QtPyVCP and LinuxCNC are intentionally
not pip dependencies: the 3D backplot uses the Qt Quick 3D widget provided by
the matching QtPyVCP build (`Qt3D0`), which the public PyPI QtPyVCP release
does not provide. Install QtPyVCP and LinuxCNC from the Debian packages. The
Debian package also declares the remaining Qt, YAML, SQLAlchemy, serial, and
related runtime dependencies. Real machines also require a working LinuxCNC
configuration, HAL setup, and appropriate hardware safety systems.

## Installation

### Debian package

The project publishes an architecture-independent (`Architecture: all`)
`python3-turbonc` package usable on both amd64 and arm64 through the KCJengr
APT repository. Configure the appropriate repository suite, then install the
package:

```bash
sudo apt update
sudo apt install python3-qtpyvcp python3-turbonc
```

Stable releases use the `trixie` suite. Development builds use
`trixie-dev`. Follow the repository's package-source instructions when adding
the KCJengr APT repository; do not mix the two suites on a production machine.



### Pip package

Altenative way install via pip in a python virtual enviroment, requires qtpyvcp from apt or git

```bash
python3 -m venv --system-site-packages venv
source venv/bin/activate
pip install -U turbonc
```

### Development checkout

Install LinuxCNC and QtPyVCP from the Debian packages first. Because those
packages are installed system-wide, create the virtual environment with
`--system-site-packages` so it can see `qtpyvcp`, `linuxcnc`, and the matching
system PySide6/Qt installation (install `python3-venv` and `python3-pip` first
if they are missing). Then install this repository in editable mode:

```bash
git clone https://github.com/kcjengr/turbonc.git
cd turbonc
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
# Build the icon resource bundle (needs pyside6-rcc):
qcompile .
```

The editable install uses the system QtPyVCP/LinuxCNC packages and installs
`dunamai` (if it is not already available system-wide) for version lookup. It
does not replace the system QtPyVCP, whose build must match the system
PySide6/Qt installation.

The package installs the `tnc` command and registers TurBoNC as a QtPyVCP VCP
named `tnc`.

To inspect the available launcher options:

```bash
tnc --help
```

For packaging work, the Debian build uses `dpkg-buildpackage` and the
`debian/rules` file. It compiles `src/tnc/resources.qrc` into the binary
`src/tnc/tnc.rcc` with `pyside6-rcc` before the Python package is installed;
`tnc.main` registers that bundle at startup. This avoids the generated
19 MB `resources_rc.py` that `qcompile` used to produce (which cost roughly
40 MB of RSS at startup), and keeps the bundled resources inside the
installed package.

## Running with LinuxCNC

In a LinuxCNC INI file, select TurBoNC as the display program:

```ini
[DISPLAY]
DISPLAY = qtpyvcp tnc
```

Then start LinuxCNC with that INI file using the normal LinuxCNC launcher. A
direct launch is also supported by the `tnc` entry point, for example:

```bash
tnc --ini=/path/to/machine.ini
```

Use `--develop` while working on the UI. In development mode, TurBoNC watches
the active theme and view-style files and reloads their stylesheets when they
change.

Machine-specific QtPyVCP settings can be layered on top of the package
configuration with a machine `tnc_config.yml`. The repository includes
examples of this in `linuxcnc/configs/sim.qtpyvcp/` and
`linuxcnc/configs/sim.robot_thor/`.

## Interface features

The main window includes the following functional areas:

- Program loading, G-code editing, syntax highlighting, run/step/pause/resume/abort controls, and a 3D backplot
- Machine power, E-stop, homing, coolant, override-limit, and jog controls
- Relative and absolute DROs with per-axis offset actions
- A dynamically populated `SET TO ZERO` panel for the machine's configured axes
- Tool-table support, tool changes, optional `G43 H<n>` tool-length compensation, and tool-related dialogs
- Work-offset and G52/G92 displays
- Probe controls, calibration workflows, probe parameters, and probe-result handling
- Cells controls for subroutine calls and kinematics mode indication
- HAL Meter, HAL Scope, HAL Show, LinuxCNC status, calibration, ClassicLadder, and simulated-probe tools
- Optional on-screen keyboard and persisted application settings

## Themes and settings

TurBoNC includes persisted UI customization through **Settings**:

- 14 dark/light accent themes: Cyan, Magenta, Green, Amber, Blue, Orange, White, and Black variants
- Seven view styles: Neon, Flat, Sharp, Rounded, Glow, Retro, and Ink
- Optional background textures, accent tint, custom tint color, and panel opacity
- DRO units and lathe radius/diameter mode
- Backplot grid, bounds, machine display, motion colors, camera gizmo, perspective, and view angle
- Confirm-before-exit and on-screen keyboard settings

## Included LinuxCNC simulations

The `linuxcnc/configs/sim.qtpyvcp/` directory contains QtPyVCP simulation
configurations, including:

- `xyz-metric.ini`: three-axis metric simulation
- `xyz.ini`: three-axis imperial simulation
- `xyz3s.ini`: three-axis, three-spindle simulation
- `xyzb.ini`: four-axis simulation
- `xyzcw.ini`: five-axis simulation
- `xyzy-gantry.ini`: three-axis gantry simulation with dual Y drives

The `linuxcnc/configs/sim.robot_thor/` directory contains a six-axis Thor
robot simulation with robot models, kinematics/HAL files, tool data, sample
G-code, and a TurBoNC-specific configuration overlay.

The arm meshes are regenerated with the scripts in
`linuxcnc/configs/sim.robot_thor/models/`; `thor_dh.py` is the single source of
truth for the DH table, joint offsets, and home pose. After touching it, run:

```sh
python3 models/fetch_thor_meshes.py     # per-material GLBs from the upstream DAE
python3 models/build_thor_spindle.py    # spindle body on the link-6 flange
blender -b -P models/build_thor_arm.py  # rebuild asm_thor.blend + export GLBs
python3 models/gen_thor_config.py       # robot_thor.yml + kinematics HAL
```

The renderer places each `type: angular` node with
`M_current(joint) @ inv(M_home(joint))`, so every mesh must be authored in the
DH-zero pose and every sub-mesh of a link must carry the same
`joint`/`mount` pair, otherwise it will not follow the arm.

Select the desired INI file from the LinuxCNC configuration chooser, or run it
using the standard LinuxCNC command-line tools. The simulation configurations
are intended for UI and integration testing; they are not machine-specific
motion-control configurations.

## Repository layout

```text
src/tnc/                         TurBoNC Python package and Qt resources
src/tnc/ui/window.ui             Main Qt Designer interface
src/tnc/config.yml               Base QtPyVCP configuration
src/tnc/menubar.yml              File, Machine, Settings, View, and Tools menus
src/tnc/themes/                  QSS themes, view styles, and backgrounds
src/tnc/dialogs/                 Settings, probing, homing, offsets, and robot dialogs
linuxcnc/configs/                LinuxCNC simulation configurations
linuxcnc/nc_files/               Example G-code and probing subroutines
debian/                          Debian package metadata and build rules
.github/workflows/               Stable and development package publishing
```

## Development notes

The main Python entry points are `tnc.main:MainWindow` and `tnc:main`. The
QtPyVCP configuration loads `src/tnc/ui/window.ui`, while theme resources are
loaded from `src/tnc/themes/`.

When changing the Qt Designer UI, keep the generated Python resource/UI files
in sync with the project workflow. When changing QSS, use `tnc --develop` for
live stylesheet reloads. Validate changes against one of the included LinuxCNC
simulation configurations before using them on a real machine.

Stable packages are built from tags matching `vMAJOR.MINOR.PATCH` (for
example `v0.5.8`); non-`v` tags are ignored by the release workflows.
Development packages are built from pushes to the `pyside6` branch and are
published to the `trixie-dev` suite. Both release workflows can also be started
manually from GitHub Actions (`workflow_dispatch`); the stable workflow takes
the release tag as an input, while the development workflow releases the
selected ref.

## Related documentation

- [LinuxCNC](https://linuxcnc.org/)
- [QtPyVCP](https://qtpyvcp.com/)
- [TurBoNC](https://github.com/kcjengr/turbonc)

## Safety disclaimer

 is machine-control software. Do not rely on software alone for
safety. Any machinery capable of harming people must have suitable emergency
stops, power-removal provisions, guarding, interlocks, and procedures that
comply with applicable local and national requirements.

The authors accept no liability for harm or loss resulting from the use of
this software. This project is released under the GNU GPL version 2 or
(at your option) any later version (GPL-2.0-or-later).
