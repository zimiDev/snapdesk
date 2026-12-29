"""Run on real Windows (CI): list, photograph, minimise and restore a real window."""
import sys
import tkinter

from snapdesk.winapi import System

system = System()
system.make_dpi_aware()
root = tkinter.Tk()
root.title('snapdesk smoke')
root.configure(bg='#ff0000')
root.geometry('400x300+100+100')
for _ in range(50):
    root.update()
    root.after(20)

mine = [w for w in system.windows() if system.capture(w) and w == int(root.wm_frame(), 16)]
assert mine, 'test window not listed'
window = mine[0]
x, y, width, height, pixels = system.capture(window)
assert len(pixels) == width * height * 4
middle = (height // 2 * width + width // 2) * 4
blue, green, red = pixels[middle:middle + 3]
assert red > 200 and green < 60 and blue < 60, (red, green, blue)

assert system.minimise(window), 'not minimised'
root.update()
assert window not in system.windows()
system.restore(window)
root.update()
assert not system.minimised(window)
print('windows smoke test passed', width, height)
sys.exit(0)
