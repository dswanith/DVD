# move the ViVA window fully on screen before capturing it (Python 2.6 + pygtk)
import re, subprocess, os, time, gtk
env = dict(os.environ, LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
tree = subprocess.Popen(["xwininfo", "-root", "-tree"], stdout=subprocess.PIPE, env=env).communicate()[0]
best = None
for line in tree.splitlines():
    m = re.search(r'(0x[0-9a-f]+) "([^"]*)".*?(\d+)x(\d+)', line)
    if m and 'visualization' in m.group(2).lower():
        a = int(m.group(3)) * int(m.group(4))
        if best is None or a > best[0]:
            best = (a, int(m.group(1), 16))
if best:
    w = gtk.gdk.window_foreign_new(best[1])
    w.move_resize(8, 30, 1262, 690)
    gtk.gdk.flush()
    time.sleep(4)
