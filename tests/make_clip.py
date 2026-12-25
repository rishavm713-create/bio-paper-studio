"""A 9-second test video with a spoken track and a board that changes once. Usage: make_clip.py say.wav out.mp4"""
import sys
import av
from PIL import Image, ImageDraw

with av.open(sys.argv[2], "w") as out, av.open(sys.argv[1]) as wav:
    v = out.add_stream("mpeg4", rate=5)
    v.width, v.height, v.pix_fmt = 640, 360, "yuv420p"
    a = out.add_stream("aac", rate=22050)
    for i in range(45):
        im = Image.new("RGB", (640, 360), "white" if i < 25 else "gray")
        ImageDraw.Draw(im).rectangle((50, 50, 300, 120), fill="black")
        for p in v.encode(av.VideoFrame.from_image(im)):
            out.mux(p)
    for p in v.encode():
        out.mux(p)
    for f in wav.decode(audio=0):
        f.pts = None
        for p in a.encode(f):
            out.mux(p)
    for p in a.encode():
        out.mux(p)
