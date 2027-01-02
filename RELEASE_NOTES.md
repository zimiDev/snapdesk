# SnapDesk v0.1.0 — release candidate

SnapDesk listens locally for finger snaps and clears/restores the current desktop.
Calibrate the detector for your microphone, or choose the two-snap mode to reduce
accidental triggers.

## What is new in this candidate

- On Windows, independent GPU grains detach from each window and drift away,
  rather than stretching the original image. The same state is reversed on restore.
- Original synthesized, non-musical sound effects distinguish vanish and restore;
  the Windows worker starts the appropriate effect once per animation and remains
  quiet when busy or when no windows can be restored. Custom WAV files are retained.
- Portable Windows ZIP and GNOME 50 Linux archive with a Python wheel, checksums,
  safer installer/uninstaller behavior and automated installation smoke tests.

## Platforms and installation

- Windows: Python 3.9+, microphone, and OpenGL 3.3 for the dust renderer.
  Extract the Windows ZIP and run `install.bat`. If rendering is unavailable,
  SnapDesk uses an ordinary desktop shortcut.
- Linux: GNOME Shell 50, Python 3.9+, PipeWire and GLib command-line tools.
  Extract the Linux archive; install its wheel with pipx and copy the bundled
  extension as documented in the README. Log out/in before enabling it.
- Both bundles require internet access for installation of missing prerequisites
  and dependencies. These are unsigned install bundles, not standalone EXEs.
- macOS and other Linux desktop environments are not supported.

## Validation

The candidate passed the local Python test suite, including a real Mesa EGL
OpenGL framebuffer test for intact, dispersed, transparent, and reversed frames.
The CI workflow is configured to verify Python unit tests and the CLI on Windows/Linux,
build both release archives, verify their checksums, and smoke-test
installation of the bundled wheel. Windows CI is also configured to check native
window capture, minimisation and restoration using a test window.

The maintainer previously reported a successful Windows test. Before
publishing this candidate, retest microphone calibration, audible playback,
dust rendering, restoration, OpenGL fallback and login startup on actual
Windows hardware and a GNOME 50 desktop. Unit tests and CI do not establish
that those interactive features work on every system.

## Distribution

Verify the SHA-256 digest before extracting the archive. The MIT license is
included with each bundle. No publication is performed by the build workflow.
