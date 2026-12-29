import Clutter from 'gi://Clutter';
import Cogl from 'gi://Cogl';
import Gio from 'gi://Gio';
import GObject from 'gi://GObject';
import Meta from 'gi://Meta';
import Shell from 'gi://Shell';

import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const DURATION = 1600; // ms for one window
const STAGGER = 350;   // ms between one window and the next: they overlap
const SPREAD = 2100;   // ms at most between the first and the last
const PAD = 180;       // px of room around a window for the flying dust

// snapdesk calls this when it hears a finger snap
const IFACE = `
<node>
  <interface name="io.github.snapdesk.SnapDesk">
    <method name="Toggle"/>
  </interface>
</node>`;

const DECLARATIONS = `
uniform sampler2D tex;
uniform float progress;
uniform float width;
uniform float height;

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x),
               mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}`;

// Crumbling starts in the top right corner and spreads across; grains drift up and to the right.
const CODE = `
vec2 size = vec2(width, height);
vec2 uv = cogl_tex_coord_in[0].st;
vec2 px = uv * size;
float corner = length(vec2(1.0 - uv.x, uv.y)) / 1.414; // 0 at top right
float order = corner * 0.7 + noise(px / 45.0) * 0.3;
float t = clamp((progress * 1.55 - order) / 0.55, 0.0, 1.0);
vec2 wind = vec2(150.0, -90.0)
          + (vec2(noise(px / 14.0), noise(px / 14.0 + 31.0)) - 0.5) * 170.0;
vec2 src = px - wind * t * t;
vec4 c = texture2D(tex, src / size);
float grain = hash(floor(src / 2.5));
float alive = t <= 0.0 ? 1.0 : step(t, grain * 0.9 + 0.08);
vec3 ash = vec3(0.36, 0.29, 0.23) * (0.6 + 0.8 * grain) * c.a;
c.rgb = mix(c.rgb, ash, smoothstep(0.0, 0.45, t));
cogl_color_out = c * alive * (1.0 - smoothstep(0.75, 1.0, t)) * cogl_color_in.a;`;

const DustEffect = GObject.registerClass(
class SnapDeskDustEffect extends Shell.GLSLEffect {
    vfunc_build_pipeline() {
        this.add_glsl_snippet(Cogl.SnippetHook.FRAGMENT, DECLARATIONS, CODE, true);
    }

    set(name, value) {
        this.set_uniform_float(this.get_uniform_location(name), 1, [value]);
        this.queue_repaint();
    }
});

export default class SnapDeskExtension extends Extension {
    enable() {
        this._snapped = []; // {window, content, x, y, width, height}
        this._running = null;
        this._wm = new Gio.Settings({schema_id: 'org.gnome.desktop.wm.keybindings'});
        this._wm.set_strv('show-desktop',
            this._wm.get_strv('show-desktop').filter(k => k.toLowerCase() !== '<super>d'));
        Main.wm.addKeybinding('snap-key', this.getSettings(),
            Meta.KeyBindingFlags.IGNORE_AUTOREPEAT, Shell.ActionMode.NORMAL,
            () => this._toggle());
        this._dbus = Gio.DBusExportedObject.wrapJSObject(IFACE, {
            Toggle: () => {
                if (Main.actionMode === Shell.ActionMode.NORMAL)
                    this._toggle();
            },
        });
        this._dbus.export(Gio.DBus.session, '/io/github/snapdesk');
    }

    disable() {
        Main.wm.removeKeybinding('snap-key');
        this._dbus.unexport();
        this._dbus = null;
        this._finish();
        // don't leave windows stranded if the extension goes away
        this._wm.set_strv('show-desktop', [...this._wm.get_strv('show-desktop'), '<Super>d']);
        this._wm = null;
        this._snapped = null;
    }

    _visible() {
        const workspace = global.workspace_manager.get_active_workspace();
        return global.get_window_actors().filter(actor => {
            const w = actor.meta_window;
            return w && w.located_on_workspace(workspace) && !w.minimized &&
                [Meta.WindowType.NORMAL, Meta.WindowType.DIALOG,
                    Meta.WindowType.MODAL_DIALOG, Meta.WindowType.UTILITY]
                    .includes(w.window_type) &&
                (w.can_minimize() || w.get_transient_for());
        });
    }

    _toggle() {
        if (this._running)
            return;
        const actors = this._visible();
        if (actors.some(a => a.meta_window.can_minimize()))
            this._snap(actors);
        else
            this._unsnap();
    }

    _snap(actors) {
        const items = [];
        for (const actor of actors) {
            const content = actor.paint_to_content(null);
            if (!content)
                continue;
            items.push({window: actor.meta_window, content,
                x: actor.x, y: actor.y, width: actor.width, height: actor.height});
        }
        if (!items.length)
            return;

        const known = new Set(items.map(i => i.window));
        this._snapped = this._snapped.filter(i => i.window.minimized && !known.has(i.window))
            .concat(items);
        this._animate(items, 0, 1);

        for (const {window} of items) {
            const actor = window.get_compositor_private();
            actor.opacity = 0;
            this._running.hidden.push(actor);
            if (window.can_minimize()) {
                Main.wm.skipNextEffect(actor);
                window.minimize();
            }
        }
    }

    _unsnap() {
        const alive = new Set(global.get_window_actors().map(a => a.meta_window));
        const workspace = global.workspace_manager.get_active_workspace();
        const items = this._snapped.filter(i =>
            alive.has(i.window) && i.window.located_on_workspace(workspace));
        if (!items.length)
            return;
        this._snapped = this._snapped.filter(i => !items.includes(i));
        this._animate(items, 1, 0);

        for (const {window} of items) {
            const actor = window.get_compositor_private();
            actor.opacity = 0;
            this._running.hidden.push(actor);
            if (window.minimized) {
                Main.wm.skipNextEffect(actor);
                window.unminimize();
            }
        }
        items[items.length - 1].window.activate(global.get_current_time());
    }

    _animate(items, from, to) {
        const layer = new Clutter.Actor();
        Main.uiGroup.insert_child_above(layer, global.window_group);

        const effects = items.map(item => {
            const width = item.width + 2 * PAD;
            const height = item.height + 2 * PAD;
            const box = new Clutter.Actor({x: item.x - PAD, y: item.y - PAD, width, height});
            box.add_child(new Clutter.Actor({content: item.content,
                x: PAD, y: PAD, width: item.width, height: item.height}));
            const effect = new DustEffect();
            box.add_effect(effect);
            layer.add_child(box);
            effect.set('width', width);
            effect.set('height', height);
            effect.set('progress', from);
            return effect;
        });

        // one by one: the top window goes first, and the last to go returns first
        const last = effects.length - 1;
        const gap = last ? Math.min(STAGGER, SPREAD / last) : 0;
        const delays = effects.map((_, i) => gap * (from < to ? last - i : i));

        const timeline = new Clutter.Timeline({actor: layer, duration: DURATION + gap * last});
        this._running = {layer, timeline, hidden: []};
        timeline.connect('new-frame', () => {
            const elapsed = timeline.get_elapsed_time();
            effects.forEach((e, i) => {
                const t = Math.min(Math.max((elapsed - delays[i]) / DURATION, 0), 1);
                e.set('progress', from + (to - from) * t);
            });
        });
        timeline.connect('completed', () => this._finish());
        timeline.start();
    }

    _finish() {
        if (!this._running)
            return;
        const {layer, timeline, hidden} = this._running;
        this._running = null;
        timeline.stop();
        const alive = new Set(global.get_window_actors());
        hidden.filter(a => alive.has(a)).forEach(a => (a.opacity = 255));
        layer.destroy();
    }
}
