# snapdesk 🫰

**Snap your fingers and your screen clears. Snap again and everything comes back.**

[O'zbekcha qo'llanma](README.uz.md)

## Install on Windows

1. On this page press the green **Code** button, then **Download ZIP**.
2. Right-click the downloaded file and choose **Extract All**.
3. Open the folder and double-click **install.bat**.
4. Answer the questions (`Y` = yes, `N` = no).

If Windows says "Windows protected your PC", press **More info**, then
**Run anyway**. It appears because the file is not signed. You can open
`install.bat` in Notepad first to see what it does.

To remove it, double-click **uninstall.bat**.

## Install on Linux (GNOME 50)

    pipx install .
    cp -r gnome/snapdesk@snapdesk ~/.local/share/gnome-shell/extensions/
    glib-compile-schemas ~/.local/share/gnome-shell/extensions/snapdesk@snapdesk/schemas

Log out and in, then:

    gnome-extensions enable snapdesk@snapdesk
    snapdesk calibrate
    snapdesk install

## What happens on a snap

| System | Result |
|---|---|
| Windows | all windows minimise (the same as Win+D) |
| Linux with GNOME | windows crumble to dust one by one; Super+D does the same |

## Sound

A short whoosh of dust plays on every snap. To switch it off or on again,
double-click **sound.bat** (Windows) or type `snapsound off` / `snapsound on`
(`snapsound` alone switches). It takes effect at once. To use your own sound, save it as `custom.wav` (under 2 seconds)
in `%APPDATA%\snapdesk` or `~/.local/share/snapdesk`.

## Teaching it your snap

Every hand and microphone is different. During setup you snap, clap and make
ordinary noise, and snapdesk learns the difference. It takes about 5 minutes.
You can skip it, but then some claps will count as snaps.

## Problems

| Problem | What to try |
|---|---|
| It does not hear my snap | Check the microphone is allowed (Windows: Settings → Privacy → Microphone), then teach it again |
| It reacts to other sounds | Choose "two quick snaps" during setup, or teach it again |
| Nothing happens at all | Run `snapdesk test` and see whether it prints anything when you snap |

On Windows, run `install.bat` again to change your answers or teach it again.

## Privacy

Sound is processed on your computer and is **never recorded or sent anywhere**.
Only numbers describing your practice sounds are saved.

## For advanced users

    snapdesk test                        # show what it hears, do nothing
    snapdesk listen --double             # act on two quick snaps
    snapdesk listen --threshold 0.7      # stricter (default 0.6)
    snapdesk listen --command "notepad"  # run your own command
    snapdesk calibrate --add             # keep earlier samples, add more
    python -m unittest                   # tests

Stop a running listener before calibrating, or your snaps will trigger it
(Linux: `systemctl --user stop snapdesk`; Windows: `install.bat` does this).

On Windows the program is in `%LOCALAPPDATA%\snapdesk\venv\Scripts\snapdesk.exe`.

## License

MIT
