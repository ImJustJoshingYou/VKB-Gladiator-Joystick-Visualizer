VKB JOYSTICK OVERLAY
====================
Shows your Gladiator EVO OT L and Gladiator EVO R in a corner of the screen,
always on top, click-through, moving live with your sticks.

INSTALL (Windows 10/11)
1. Install Python 3.10+ from python.org (tick "Add Python to PATH").
2. Double-click run_overlay.bat (first run installs PySide6 + pygame).
3. A Setup window opens at every start (untick the box in it to stop that).
   Reopen it any time with Ctrl+Alt+S (works while in a game) or by clicking
   the tray icon (check the ^ arrow by the clock if you don't see it).

SETUP
- Pick each stick from its Device dropdown (all connected devices are listed).
- Use the "Live" line to see which axis number moves when you move the stick,
  then set Roll (X), Pitch (Y) and Twist to those axes. Tick invert if reversed.
- View: 3D model (default), Top-down, or Side. For 3D, the two sliders turn the
  camera left/right and raise/lower it (raise it for a near top-down 3D view).
- Choose corner, monitor, size, opacity. Everything saves automatically to
  %USERPROFILE%\.vkb_overlay.json and is restored on next launch.
- Tray icon -> "Show / hide overlay" or "Quit".

IMPORTANT
- The overlay stays above games in BORDERLESS WINDOWED / WINDOWED mode.
  It cannot draw over true exclusive-fullscreen games (a Windows limitation);
  switch the game to borderless/windowed fullscreen.
- Sticks are read in the background, so it keeps working while the game has focus.
- Button 1 lights the dot on the grip head (trigger). Turn on "button lights"
  in Setup to see a row of every button.

OPTIONAL: single .exe
  pip install pyinstaller
  pyinstaller --noconsole --onefile vkb_overlay.py   (exe appears in dist\)
