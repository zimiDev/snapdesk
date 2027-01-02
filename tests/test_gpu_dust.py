"""Exercise the Windows renderer with a real off-screen OpenGL framebuffer.

Set SNAPDESK_REQUIRE_GPU_TEST=1 in the Linux Mesa CI job to make a missing GL
context a failure, rather than skipping it on machines without test extras.
"""
import os
import unittest

from snapdesk.dust import Painter


class GPUDustTest(unittest.TestCase):
    def setUp(self):
        try:
            import moderngl
            self.ctx = moderngl.create_standalone_context(backend='egl', require=330)
        except Exception as error:
            if os.environ.get('SNAPDESK_REQUIRE_GPU_TEST') == '1':
                raise
            self.skipTest(str(error))
        self.addCleanup(self.ctx.release)
        self.w, self.h = 640, 480
        self.buffer = self.ctx.simple_framebuffer((self.w, self.h), components=4)
        self.addCleanup(self.buffer.release)
        self.buffer.use()
        self.painter = Painter(self.ctx, (self.w, self.h))
        self.addCleanup(self.painter.release)
        self.x, self.y, self.width, self.height = 160, 180, 240, 150
        self.painter.load([(self.x, self.y, self.width, self.height,
                            bytes([30, 200, 230, 255]) * self.width * self.height)], (0, 0))

    def render(self, progress):
        self.painter.draw([progress])
        return self.buffer.read(components=4)

    def test_real_frames_have_intact_start_detached_grains_and_clear_end(self):
        start = self.render(0)
        self.assertEqual(sum(value > 0 for value in start[3::4]), self.width * self.height)
        mid = self.render(0.5)
        alpha = mid[3::4]
        outside = sum(alpha[(self.h - 1 - y) * self.w + x] > 0
                      for y in range(self.h) for x in range(self.w)
                      if not (self.x <= x < self.x + self.width and
                              self.y <= y < self.y + self.height))
        self.assertGreater(outside, 100, 'dust needs to leave the actual window')
        self.assertLess(sum(value > 0 for value in alpha), self.width * self.height)
        self.assertFalse(any(self.render(1)))
        self.assertEqual(self.render(0.5), mid, 'reverse animation must revisit the same state')
        self.assertEqual(self.render(0), start)
