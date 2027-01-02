"""The dust effect on Windows: the same crumbling as the GNOME extension, drawn on
a see-through window that covers the screen and lets the mouse through."""
import queue
import struct
import threading
import time

DURATION = 1.6   # seconds for one window
STAGGER = 0.35   # between one window and the next: they overlap
SPREAD = 2.1     # at most between the first and the last
PAD = 180        # pixels of room around a window for the flying dust
SETTLE = 0.25    # let Windows redraw the real windows before hiding ours

VERTEX = '''
#version 330
uniform vec2 screen;
uniform vec4 box;      // x, y, width, height in screen pixels
in vec2 corner;
out vec2 uv;
void main() {
    uv = corner;
    vec2 p = (box.xy + corner * box.zw) / screen * 2.0 - 1.0;
    gl_Position = vec4(p.x, -p.y, 0.0, 1.0);
}
'''

# The intact fragments stay anchored to the source; a separate GPU point pass
# lets individual grains travel outside the window instead of stretching pixels.
GRAIN = 5
SHARED = """
float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}
float birth(vec2 cell, vec2 size) {
    vec2 uv = clamp((cell + 0.5) * GRAIN / size, 0.0, 1.0);
    float corner = length(vec2(1.0 - uv.x, uv.y)) / 1.414;
    return 0.65 * corner + 0.10 * hash(cell);
}
""".replace('GRAIN', f'{GRAIN}.0')

FRAGMENT = """
#version 330
uniform sampler2D tex;
uniform float progress;
uniform vec4 box;
in vec2 uv;
out vec4 color;
""" + SHARED + """
void main() {
    vec2 size = box.zw - 2.0 * PAD;
    vec2 px = uv * box.zw - PAD;
    vec2 at = px / size;
    float inside = step(0.0, at.x) * step(at.x, 1.0)
                 * step(0.0, at.y) * step(at.y, 1.0);
    vec2 cell = floor(px / GRAIN);
    float start = birth(cell, size);
    float gone = smoothstep(start, start + 0.11, progress);
    float alpha = inside * (1.0 - gone);
    color = vec4(texture(tex, at).bgr * alpha, alpha);
}
""".replace('PAD', f'{PAD}.0').replace('GRAIN', f'{GRAIN}.0')

PARTICLE_VERTEX = """
#version 330
uniform sampler2D tex;
uniform vec2 screen;
uniform vec4 box;
uniform float progress;
out vec4 tint;
""" + SHARED + """
void main() {
    vec2 size = box.zw - 2.0 * PAD;
    int columns = int(ceil(size.x / GRAIN));
    vec2 cell = vec2(gl_VertexID % columns, gl_VertexID / columns);
    vec2 src = min((cell + 0.5) * GRAIN, size - 0.5);
    float seed = hash(cell);
    float start = birth(cell, size);
    float t = clamp((progress - start) / (1.0 - start), 0.0, 1.0);
    float alpha = smoothstep(0.0, 0.16, t) * (1.0 - smoothstep(0.52, 1.0, t));
    vec2 velocity = vec2(45.0 + seed * 100.0, -35.0 - hash(cell + 19.0) * 100.0);
    vec2 drift = velocity * t + vec2(sin(seed * 20.0 + t * 9.0) * 16.0,
                                     cos(seed * 13.0 + t * 7.0) * 10.0) * t;
    vec3 original = texture(tex, src / size).bgr;
    vec3 ash = vec3(0.42, 0.38, 0.34) * (0.7 + 0.75 * seed);
    vec3 rgb = mix(original, ash, smoothstep(0.05, 0.65, t));
    tint = vec4(rgb * alpha, alpha);
    vec2 pos = (box.xy + PAD + src + drift) / screen * 2.0 - 1.0;
    gl_Position = vec4(pos.x, -pos.y, 0.0, 1.0);
    gl_PointSize = mix(4.3, 1.0 + seed, t);
}
""".replace('PAD', f'{PAD}.0').replace('GRAIN', f'{GRAIN}.0')

PARTICLE_FRAGMENT = """
#version 330
in vec4 tint;
out vec4 color;
void main() {
    float mask = 1.0 - smoothstep(0.22, 0.5, length(gl_PointCoord - 0.5));
    color = tint * mask;
}
"""


def delays(count, backwards=False):
    """When each window (top one first) starts: the top one crumbles first and returns last."""
    gap = min(STAGGER, SPREAD / (count - 1)) if count > 1 else 0.0
    return [gap * (count - 1 - i if backwards else i) for i in range(count)]


class Painter:
    """Draws captured windows, bottom one first, into the current framebuffer."""

    def __init__(self, ctx, screen):
        import moderngl
        self.ctx, self.gl = ctx, moderngl
        self.program = ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        self.program['screen'] = screen
        self.particles = ctx.program(vertex_shader=PARTICLE_VERTEX,
                                     fragment_shader=PARTICLE_FRAGMENT)
        self.particles['screen'] = screen
        self.points = ctx.vertex_array(self.particles, [])
        self.quad = ctx.buffer(struct.pack('8f', 0, 0, 1, 0, 0, 1, 1, 1))
        self.array = ctx.vertex_array(self.program, self.quad, 'corner')
        self.layers = []

    def load(self, shots, origin):
        """shots: (x, y, width, height, BGRA) as captured, top window first."""
        self.release()
        for x, y, width, height, pixels in shots:
            texture = self.ctx.texture((width, height), 4, pixels)
            texture.repeat_x = texture.repeat_y = False
            box = (x - origin[0] - PAD, y - origin[1] - PAD, width + 2 * PAD, height + 2 * PAD)
            self.layers.append((texture, box, ((width + GRAIN - 1) // GRAIN) * ((height + GRAIN - 1) // GRAIN)))

    def draw(self, progress):
        """progress: one value per layer, 0 = whole, 1 = gone."""
        self.ctx.clear(0.0, 0.0, 0.0, 0.0)
        self.ctx.enable(self.gl.BLEND)
        self.ctx.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        for (texture, box, count), value in reversed(list(zip(self.layers, progress))):
            texture.use()
            self.program['box'] = box
            self.program['progress'] = value
            self.array.render(self.gl.TRIANGLE_STRIP)
            if 0.0 < value < 1.0:
                self.ctx.enable(self.gl.PROGRAM_POINT_SIZE)
                self.particles['box'] = box
                self.particles['progress'] = value
                self.points.render(self.gl.POINTS, vertices=count)

    def release(self):
        for texture, _, _ in self.layers:
            texture.release()
        self.layers = []


class Overlay:
    """A borderless, see-through, always-on-top window over all screens."""

    def __init__(self, system):
        import glfw
        import moderngl
        self.glfw = glfw
        if not glfw.init():
            raise RuntimeError('cannot start the graphics window')
        for hint, value in ((glfw.VISIBLE, False), (glfw.DECORATED, False),
                            (glfw.FLOATING, True), (glfw.FOCUSED, False),
                            (glfw.FOCUS_ON_SHOW, False), (glfw.RESIZABLE, False),
                            (glfw.MOUSE_PASSTHROUGH, True),
                            (glfw.TRANSPARENT_FRAMEBUFFER, True),
                            (glfw.CONTEXT_VERSION_MAJOR, 3), (glfw.CONTEXT_VERSION_MINOR, 3),
                            (glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)):
            glfw.window_hint(hint, value)

        areas = []
        for monitor in glfw.get_monitors():
            mode = glfw.get_video_mode(monitor)
            x, y = glfw.get_monitor_pos(monitor)
            areas.append((x, y, x + mode.size.width, y + mode.size.height))
        left, top = min(a[0] for a in areas), min(a[1] for a in areas)
        width = max(a[2] for a in areas) - left
        # one pixel more: a window exactly the size of the screen loses transparency
        height = max(a[3] for a in areas) - top + 1

        self.window = glfw.create_window(width, height, 'snapdesk dust', None, None)
        if not self.window:
            raise RuntimeError('OpenGL 3.3 is not available')
        if not glfw.get_window_attrib(self.window, glfw.TRANSPARENT_FRAMEBUFFER):
            raise RuntimeError('the screen cannot show a see-through window')
        glfw.set_window_pos(self.window, left, top)
        system.hide_from_taskbar(glfw.get_win32_window(self.window))
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)
        self.origin = left, top
        self.painter = Painter(moderngl.create_context(), (width, height))

    def frame(self, progress):
        self.painter.draw(progress)
        self.glfw.swap_buffers(self.window)
        self.glfw.poll_events()

    def show(self, shots, progress):
        self.painter.load(shots, self.origin)
        self.frame(progress)            # drawn before it appears: no flash
        self.glfw.show_window(self.window)
        self.frame(progress)

    def animate(self, count, start, end):
        wait = delays(count, backwards=end < start)
        total = DURATION + max(wait)
        began = time.monotonic()
        while True:
            elapsed = time.monotonic() - began
            self.frame([start + (end - start) * min(max((elapsed - d) / DURATION, 0.0), 1.0)
                        for d in wait])
            if elapsed >= total:
                return
            time.sleep(0.001)

    def hide(self):
        self.glfw.hide_window(self.window)
        self.glfw.poll_events()
        self.painter.release()

    def rest(self):
        self.glfw.poll_events()


class Desktop:
    """What a snap does: crumble every window, or bring the crumbled ones back."""

    def __init__(self, system, overlay, play=None):
        self.system, self.overlay = system, overlay
        self.play = play or (lambda kind: None)
        self.snapped = []       # (window, shot), top window first

    def toggle(self):
        visible = self.system.windows()
        if visible:
            self._snap(visible)
        else:
            self._unsnap()

    def _snap(self, visible):
        items = []
        for window in visible:
            shot = self.system.capture(window)
            if shot:
                items.append((window, shot))
        if not items:
            return
        known = {window for window, _ in items}
        self.snapped = items + [(w, s) for w, s in self.snapped
                                if w not in known and self.system.alive(w)
                                and self.system.minimised(w)]
        try:
            self.overlay.show([shot for _, shot in items], [0.0] * len(items))
            for window, _ in items:
                self.system.minimise(window)
            self.play('snap')
            self.overlay.animate(len(items), 0.0, 1.0)
        finally:
            self.overlay.hide()

    def _unsnap(self):
        items = [(w, s) for w, s in self.snapped
                 if self.system.alive(w) and self.system.minimised(w)]
        if not items:
            return
        try:
            self.overlay.show([shot for _, shot in items], [1.0] * len(items))
            self.play('restore')
            self.overlay.animate(len(items), 1.0, 0.0)
        finally:
            # the windows must come back even if drawing failed
            for window, _ in reversed(items):
                self.system.restore(window)
            self.snapped = []
            time.sleep(SETTLE)
            self.overlay.hide()


def _play_sound(kind):
    # Audio failure must never interrupt restoration.
    from . import sound
    try:
        sound.play(kind)
    except Exception as error:
        print(f'sound failed: {error}', flush=True)


def _desktop():
    from .winapi import System
    system = System()
    system.make_dpi_aware()
    return Desktop(system, Overlay(system), play=_play_sound)


class Worker:
    """Runs the effect on its own thread, so listening never pauses.
    Graphics calls must all come from one thread. If the effect cannot work on
    this computer, the fallback action is used instead."""

    def __init__(self, fallback, create=_desktop, play=None):
        self.fallback, self.create = fallback, create
        self.play = play or _play_sound
        self.snaps = queue.Queue(maxsize=1)
        self.busy = threading.Event()
        self.thread = None

    def __call__(self):
        if self.busy.is_set():
            return ''
        self.busy.set()
        if not self.thread:
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
        self.snaps.put(None)
        # The worker plays the correct sound at animation start, not on enqueue.
        return ''

    def _run(self):
        desktop = None
        try:
            desktop = self.create()
        except Exception as error:
            print(f'dust effect unavailable, minimising instead: {error}', flush=True)
        while True:
            try:
                self.snaps.get(timeout=0.2)
            except queue.Empty:
                if desktop:
                    desktop.overlay.rest()      # keep Windows from calling us hung
                continue
            try:
                if desktop:
                    desktop.toggle()
                else:
                    result = self.fallback()
                    if result != '':
                        self.play('restore' if result == 'restore' else 'snap')
            except Exception as error:
                print(f'dust effect failed: {error}', flush=True)
            finally:
                self.busy.clear()


def demo(pause=2.0):
    """Crumble the windows, wait, bring them back. Errors are not hidden."""
    desktop = _desktop()
    desktop.toggle()
    time.sleep(pause)
    desktop.toggle()
    print('dust effect works')
