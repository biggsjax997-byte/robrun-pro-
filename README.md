# RobRun Pro — Standalone UI Recreation

A dark black-and-purple Windows desktop interface prototype with interactive tabs,
toggles, sliders, a synthetic radar/scene preview, keyboard shortcuts, and JSON
configuration profiles.

## Run it

1. Install Python 3.9 or newer from https://www.python.org/downloads/
2. During setup, enable **Add Python to PATH** and make sure **tcl/tk** is included.
3. Extract this ZIP.
4. Double-click `run_windows.bat`, or open Command Prompt in this folder and run:

   `python robrun_pro_standalone.py`

No third-party Python packages are required. Tkinter is included with most standard
Windows Python installations.

## Included

- Dashboard with status cards and a synthetic preview scene
- Visuals: box/name/distance/health/skeleton preview toggles, range, style, accent color
- Radar: generated sample markers, range and zoom controls
- World: illustrative item, vehicle, and objective marker settings
- Profiles: save/load/import/export JSON settings
- Settings: shortcut reference and safety information

## Shortcuts

- F1: Dashboard
- F2: Visuals
- F3: Radar
- F4: World
- Ctrl+S: Save profile

## Important scope

This is an independent standalone UI demo. It does **not** attach to RobRun, read or
write game memory, inject into a game, automate gameplay, provide live ESP/aimbot
functionality, or bypass anti-cheat. All entities and radar points are generated
locally as sample data.


## Build a Windows EXE without Python on your PC

See [BUILD_EXE_WITHOUT_LOCAL_PYTHON.md](BUILD_EXE_WITHOUT_LOCAL_PYTHON.md). The included GitHub Actions workflow packages the app on a hosted Windows runner.
