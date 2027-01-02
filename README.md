<div align="center">

# 🫰 snapdesk

### Snap your fingers. Your desktop turns to dust.

**One snap clears the screen. Another brings everything back.** No keys, no mouse.

[![CI](https://github.com/zimiDev/snapdesk/actions/workflows/ci.yml/badge.svg)](https://github.com/zimiDev/snapdesk/actions/workflows/ci.yml)
![Windows](https://img.shields.io/badge/Windows-supported-0078D4)
![Linux GNOME 50](https://img.shields.io/badge/Linux-GNOME%2050-E8772E)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[**Install on Windows**](#install-on-windows) · [**Install on Linux**](#install-on-linux-gnome-50)

<img src="https://media1.tenor.com/m/b6kW91rBZokAAAAC/thanos-thanos-snap.gif" width="600" alt="Thanos snapping his fingers">

<sub>Thanos, <i>Avengers: Endgame</i> © Marvel · GIF via Tenor. snapdesk is a fan-inspired project, not affiliated with Marvel.</sub>

</div>

## See it in action

Boss walking by? Screen full of tabs? Just want to feel powerful? **Snap.**

<div align="center">

<img src="assets/demo.gif" width="700" alt="Windows crumbling to dust one by one, then returning">

<sub>Illustration of the dust effect.</sub>

</div>

## Why snapdesk

| | |
|---|---|
| 🫰 **Hands-free** | Your microphone hears the snap |
| ✨ **Movie-style** | Windows crumble one by one, with a dust whoosh |
| 🧠 **Learns your snap** | Teach it once, so it can tell a snap from a clap |
| 🔒 **Private** | Nothing is recorded or sent anywhere |
| 🆓 **Free** | Open source, MIT license |

## Before you start

You need a computer with a **microphone**, **internet** for the installation,
and one of these systems:

- **Windows** → [Install on Windows](#install-on-windows)
- **Linux with GNOME 50** (for example Ubuntu 26.04) → [Install on Linux](#install-on-linux-gnome-50)

macOS is not supported.

## Install on Windows

No programming needed.

**1. Download.** From [Releases](https://github.com/zimiDev/snapdesk/releases),
download `snapdesk-0.1.0-windows.zip` once a release is available.
Before a release is published, you can download the source using **Code → Download ZIP**.
The release bundle contains the Python wheel and installer, not a signed standalone executable.
Internet access is required for missing Python dependencies.

**2. Unpack.** Open your **Downloads** folder, right-click the downloaded ZIP,
choose **Extract All**, then **Extract**. Do not run files from inside the ZIP.

**3. Run.** Open the extracted folder and double-click **install.bat**.

> The installer is unsigned. Verify the downloaded archive against the release's
> checksum and inspect `install.bat` in Notepad before running it. Do not
> bypass security warnings for files from untrusted sources.

**4. Answer the questions** by pressing a key:

| Question | What to press |
|---|---|
| `Python is needed... Install it now` (only if you lack Python) | `Y`. When it finishes, close the window and double-click **install.bat** again |
| `Do it now` (teach it your snap) | `Y`, recommended, about 5 minutes |
| `Language` | `E` = English, `U` = Uzbek |
| `Require TWO quick snaps` | `Y` = safer, `N` = one snap is enough |

**5. Done.** When you see `Done! snapdesk is listening`, snap your fingers.
It now starts by itself every time you turn the computer on.

## Install on Linux (GNOME 50)

Open the **Terminal** app and run these one block at a time.

**1. Check your version.** It must say 50:

    gnome-shell --version

**2. Install the tools.**

    # Ubuntu / Debian
    sudo apt install git pipx pipewire-bin libglib2.0-bin

    # Fedora
    sudo dnf install git pipx pipewire-utils glib2

**3. Download and install.** For a published release, download
`snapdesk-0.1.0-linux-gnome50.tar.gz` from [Releases](https://github.com/zimiDev/snapdesk/releases)
and verify it with the SHA-256 manifest. Then, in the download directory:

    tar -xzf snapdesk-0.1.0-linux-gnome50.tar.gz
    cd snapdesk-0.1.0
    pipx install ./snapdesk-0.1.0-py3-none-any.whl
    pipx ensurepath
    mkdir -p ~/.local/share/gnome-shell/extensions
    cp -r gnome/snapdesk@snapdesk ~/.local/share/gnome-shell/extensions/

Alternatively, from source:

    git clone https://github.com/zimiDev/snapdesk
    cd snapdesk
    pipx install .
    pipx ensurepath
    mkdir -p ~/.local/share/gnome-shell/extensions
    cp -r gnome/snapdesk@snapdesk ~/.local/share/gnome-shell/extensions/

**4. Log out and log in again.** This is required.

**5. Switch it on.**

    gnome-extensions enable snapdesk@snapdesk
    snapdesk calibrate          # teach it your snap, about 5 minutes
    snapdesk install            # start now and at every login

For Uzbek instructions during teaching use `snapdesk calibrate --lang uz`.

## How to use it

| You do | What happens |
|---|---|
| Snap | the screen is cleared |
| Snap again | your windows come back |

The windows crumble to dust one by one. On Windows, individual grains drift beyond
the original window before fading; restoration reverses the same animation.
The Windows effect needs OpenGL 3.3
(almost any computer with its graphics driver installed); without it the windows
are simply minimised. **Win+D** (**Super+D** on Linux) stays your system's ordinary
show-desktop shortcut, with no dust. Windows of programs run as administrator are not minimised.
Wait about 3 seconds between snaps.

## Controls

### Windows

| I want to | Do this |
|---|---|
| Turn the sound off or on | double-click **sound.bat** |
| Teach it my snap again | double-click **install.bat**, answer `Y` to `Do it now` |
| Switch between one and two snaps | double-click **install.bat**, answer `N` to `Do it now`, then choose |
| Stop it for now | open **Task Manager**, **Details** tab, end `pythonw.exe` (other Python programs may use this name too) |
| Start it again | press **Win+R**, type `shell:startup`, Enter, double-click **snapdesk** |
| Remove it | double-click **uninstall.bat** |

Keep the extracted folder: you need these files later.

### Linux

| I want to | Command |
|---|---|
| See whether it is running | `systemctl --user status snapdesk` |
| Stop it | `systemctl --user stop snapdesk` |
| Start it | `systemctl --user start snapdesk` |
| Turn the sound off / on | `snapsound off` / `snapsound on` |
| Teach it my snap again | `systemctl --user stop snapdesk`, `snapdesk calibrate`, `systemctl --user start snapdesk` |
| Require two snaps | `snapdesk install --double`, then `systemctl --user restart snapdesk` |
| Go back to one snap | `snapdesk install`, then `systemctl --user restart snapdesk` |

**Update:** if you installed a release, extract the new Linux bundle,
run `pipx install --force ./snapdesk-*.whl` inside it, copy its bundled GNOME
extension as above, then log out and in.

For a source installation only (inside your cloned `snapdesk` folder), then log out and in:

    git pull
    pipx install --force .
    cp -r gnome/snapdesk@snapdesk ~/.local/share/gnome-shell/extensions/

An earlier version took over **Super+D** on Linux. If it does not show the desktop,
run this **after logging in again** (Ubuntu default; it replaces any custom keys for
showing the desktop):

    gsettings reset org.gnome.desktop.wm.keybindings show-desktop

**Remove:**

    snapdesk uninstall
    gnome-extensions disable snapdesk@snapdesk
    rm -r ~/.local/share/gnome-shell/extensions/snapdesk@snapdesk
    pipx uninstall snapdesk

## Sound

A textured dust whoosh plays when the animation starts. To use your own sound, save it as
`custom.wav` (under 2 seconds) in `%APPDATA%\snapdesk` (Windows) or
`~/.local/share/snapdesk` (Linux).

Windows and GNOME play a distinct rising effect when restoring windows with the
animated backend. Your own file for that is `custom-return.wav`, under 2.3 seconds.
Updated built-in effects are regenerated automatically; custom WAVs are preserved.
Log out and in after updating so GNOME loads the new extension.

## Teaching it your snap

Every hand and microphone is different. You snap, clap and make ordinary noise,
and snapdesk learns the difference. Do it in the room where you will use it.
You can skip it, but then some claps will count as snaps.

## Problems

| Problem | What to try |
|---|---|
| It does not hear my snap | Check that the microphone is allowed (Windows: Settings → Privacy & security → Microphone, allow desktop apps), then teach it again |
| It reacts to other sounds | Choose two snaps, or teach it again |
| Nothing happens at all | Check what it hears, see below |
| Windows: windows minimise without dust | Update the graphics driver; try `snapdesk.exe demo` (see below for its location) |
| Linux: `snapdesk: command not found` | Run `pipx ensurepath`, then open a new terminal |
| Linux: snap is heard but windows stay | Run `gnome-extensions info snapdesk@snapdesk`; log out and in |

To check what it hears, stop snapdesk first, run the command, snap, and press
**Ctrl+C** to finish. It only reports and does not touch your windows.

    # Linux
    snapdesk test

    # Windows (PowerShell)
    & "$env:LOCALAPPDATA\snapdesk\venv\Scripts\snapdesk.exe" test

Still stuck? [Open an issue](https://github.com/zimiDev/snapdesk/issues).

## Privacy

Sound is processed on your computer and is **never recorded or sent anywhere**.
Only numbers describing your practice sounds are saved.

## For advanced users

    snapdesk listen --double             # act on two quick snaps
    snapdesk listen --threshold 0.7      # stricter (default 0.6)
    snapdesk listen --command "notepad"  # run your own command
    snapdesk calibrate --add             # keep earlier samples, add more
    python -m unittest                   # tests

On Windows the program is in `%LOCALAPPDATA%\snapdesk\venv\Scripts\snapdesk.exe`.

## Verify a release bundle

Compare each downloaded archive with the matching line in `SHA256SUMS.txt`:

    # Linux (from the download directory; lists missing archives too)
    sha256sum -c SHA256SUMS.txt --ignore-missing

    # Windows PowerShell (compare the output with SHA256SUMS.txt)
    Get-FileHash .\snapdesk-0.1.0-windows.zip -Algorithm SHA256

Release packages use a Python wheel with a platform-specific installer or
GNOME extension. Automated package smoke tests do not replace physical
microphone, audio and desktop-rendering testing.

## License

MIT

---

<div align="center">

**Liked it? Give the repo a ⭐ and snap responsibly. 🫰**

</div>
