import argparse
import os
import sys
import time

from . import __version__, actions, audio, autostart, calibrate, model, sound
from .detector import THRESHOLD, Trigger, floats
from .paths import data_dir


def listen(args, action):
    def log(msg):
        if args.verbose or msg.startswith('SNAP'):
            print(msg, flush=True)

    trigger = Trigger(double=args.double, threshold=args.threshold,
                      log=log, trained=model.load())
    for data in audio.blocks():
        if trigger.feed(floats(data)) and action:
            perform(action)


def perform(action):
    """Run the action, then the sound that fits what it did."""
    done = None
    try:
        done = action()
    except Exception as error:     # a failed action must not end listening
        print(f'action failed: {error}', flush=True)
        return
    if done == '':                 # nothing happened, so stay quiet
        return
    try:
        sound.play('restore' if done == 'restore' else 'snap')
    except Exception as error:
        print(f'sound failed: {error}', flush=True)


def parse(argv=None):
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument('--double', action='store_true', help='require two quick snaps')
    shared.add_argument('--threshold', type=float, default=THRESHOLD,
                        help='0..1, higher = stricter (needs calibration; default %(default)s)')
    shared.add_argument('--command', help='shell command to run instead of the default action')

    parser = argparse.ArgumentParser(prog='snapdesk', description='Snap to clear your desktop.')
    parser.add_argument('--version', action='version', version=__version__)
    sub = parser.add_subparsers(dest='mode', required=True)
    for name, text in (('listen', 'listen and act'), ('test', 'listen and only report'),
                       ('install', 'start at login'), ):
        sub.add_parser(name, parents=[shared], help=text)
    cal = sub.add_parser('calibrate', help='teach it your snap')
    cal.add_argument('--lang', choices=sorted(calibrate.TEXT), default='en')
    cal.add_argument('--add', action='store_true', help='keep earlier samples')
    snd = sub.add_parser('sound', help='switch the snap sound')
    snd.add_argument('state', choices=['on', 'off', 'toggle', 'test'])
    sub.add_parser('uninstall', help='stop starting at login')
    sub.add_parser('demo', help='Windows: show the dust effect without snapping')
    return parser.parse_args(argv)


def snapsound(argv=None):
    """Short command: snapsound [on|off|toggle|test]."""
    argv = sys.argv[1:] if argv is None else argv
    main(['sound', *(argv or ['toggle'])])


def main(argv=None):
    if sys.stdout is None:      # pythonw on Windows has no console
        data_dir().mkdir(parents=True, exist_ok=True)
        sys.stdout = sys.stderr = open(data_dir() / 'snapdesk.log', 'w', encoding='utf-8')
    args = parse(argv)
    try:
        if args.mode == 'calibrate':
            calibrate.run(args.lang, args.add)
        elif args.mode == 'sound':
            if args.state == 'test':
                sound.play()
                time.sleep(sound.SECONDS + 0.3)   # let it finish before exiting
            else:
                sound.set_enabled(args.state == 'on' or
                                  args.state == 'toggle' and not sound.enabled())
            print('sound is ' + ('on' if sound.enabled() else 'off'))
        elif args.mode == 'demo':
            if sys.platform != 'win32':
                raise SystemExit('demo is for Windows; on Linux snap your fingers')
            from . import dust
            dust.demo()
        elif args.mode == 'uninstall':
            autostart.uninstall()
        elif args.mode == 'install':
            options = ['--threshold', str(args.threshold)]
            if args.double:
                options.append('--double')
            if args.command:
                options += ['--command', args.command]
            autostart.install(options)
        else:
            args.verbose = True
            listen(args, None if args.mode == 'test' else actions.choose(args.command))
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
