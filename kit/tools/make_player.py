#!/usr/bin/env python3
"""Wrap an MP4 into a self-contained HTML5 player (base64) so any browser plays it.

    python3 make_player.py video.mp4 oynat.html
"""
import base64, sys
src, out = sys.argv[1], sys.argv[2]
data = base64.b64encode(open(src, "rb").read()).decode("ascii")
html = (
    '<!doctype html><html><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1">'
    '<style>html,body{margin:0;height:100%;background:#000;display:grid;place-items:center}'
    'video{width:100%;max-width:540px;max-height:100vh}</style></head><body>'
    '<video controls autoplay playsinline src="data:video/mp4;base64,' + data + '"></video>'
    '</body></html>'
)
open(out, "w", encoding="utf-8").write(html)
print(out, len(html) // 1024, "KB")
