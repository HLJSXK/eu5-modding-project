"""Loopback-only threaded replay server with access logs on stderr."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
root=Path(__file__).resolve().parents[2]/'docs/design/obsession/experiments/single_wave_playback/fast'
print('Serving '+str(root)+' on 127.0.0.1:8767',flush=True)
ThreadingHTTPServer(('127.0.0.1',8767),partial(SimpleHTTPRequestHandler,directory=str(root))).serve_forever()
