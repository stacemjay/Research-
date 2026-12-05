#!/usr/bin/env python3
"""
photo2reel - turn still photos into a vertical, beat-cut "AI reel".

Pipeline (all local, no paid APIs):
  1. Monocular depth (Depth Anything V2, ONNX) per photo.
  2. 2.5D camera move per photo (push-in, truck, orbit, crane...) by depth-aware
     reprojection: near things move more than far things, which is the
     "AI motion" look.
  3. Optional: swap any shot for a real image-to-video clip (Kling/Veo/Runway/
     Higgsfield...) via "clip" in the plan.
  4. Reel transitions: whip-pan, zoom blur, light flash, spin, lens warp, fade.
  5. Cuts snapped to the music's beat grid (or a given BPM).
  6. Title overlay, optional "Your Photos vs AI Reel" compare intro, end card.
  7. Grade + vignette + grain, H.264 1080x1920 encode with music.

Usage:
  photo2reel.py --plan plan.json
  photo2reel.py --photos DIR -o reel.mp4 [--title "..."] [--music song.mp3]
  photo2reel.py --photos DIR --write-plan plan.json      # auto plan to edit
"""
import argparse
import glob
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONT_DIR = os.path.join(SKILL, "assets", "fonts")
DEFAULT_MODEL = os.path.join(SKILL, "models", "depth_anything_v2_vits.onnx")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp", ".tif", ".tiff")

cv2.setNumThreads(max(1, os.cpu_count() or 1))


def log(*a):
    print("[photo2reel]", *a, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------
# easing helpers
# --------------------------------------------------------------------------
def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ease_cam(t):
    """Camera easing: mostly linear (keeps energy at cut points) with soft ends."""
    t = min(1.0, max(0.0, t))
    return 0.65 * t + 0.35 * (0.5 - 0.5 * math.cos(math.pi * t))


def bump(p):
    return math.sin(math.pi * min(1.0, max(0.0, p)))


# --------------------------------------------------------------------------
# colour grade
# --------------------------------------------------------------------------
GRADES = {
    #          exposure contrast warmth  saturation lift
    "natural": (1.00, 0.00, 0.00, 1.00, 0.0),
    "bright":  (1.06, 0.10, 0.01, 1.06, 4.0),   # airy real-estate look
    "warm":    (1.02, 0.16, 0.035, 1.08, 2.0),  # luxury / travel golden
    "moody":   (0.94, 0.24, -0.01, 0.92, 6.0),
    "punchy":  (1.03, 0.22, 0.015, 1.15, 0.0),
}


class Grade:
    def __init__(self, name):
        exp, con, warm, sat, lift = GRADES.get(name, GRADES["natural"])
        self.sat = sat
        x = np.arange(256, dtype=np.float32) / 255.0
        x = np.clip(x * exp, 0, 1)
        s = x * x * (3 - 2 * x)  # S-curve
        x = x * (1 - con) + s * con
        x = lift / 255.0 + x * (1 - lift / 255.0)
        r = np.clip(x * (1 + warm), 0, 1)
        b = np.clip(x * (1 - warm), 0, 1)
        self.lut = np.stack([r, x, b], 1)[None].reshape(1, 256, 3)
        self.lut = (self.lut * 255).astype(np.uint8)
        self.identity = name == "natural"

    def __call__(self, rgb):
        if self.identity:
            return rgb
        out = cv2.LUT(rgb, self.lut)
        if abs(self.sat - 1) > 1e-3:
            g = cv2.cvtColor(cv2.cvtColor(out, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
            out = cv2.addWeighted(out, self.sat, g, 1 - self.sat, 0)
        return out


# --------------------------------------------------------------------------
# depth
# --------------------------------------------------------------------------
class DepthEstimator:
    MEAN = np.array([0.485, 0.456, 0.406], np.float32)
    STD = np.array([0.229, 0.224, 0.225], np.float32)

    def __init__(self, model_path):
        self.sess = None
        if model_path and os.path.exists(model_path):
            import onnxruntime as ort
            self.sess = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
            self.inp = self.sess.get_inputs()[0]
            shp = self.inp.shape
            self.size = shp[2] if isinstance(shp[2], int) else 518
            log("depth model:", os.path.basename(model_path))
        else:
            log("WARNING: no depth model found (%s) - using a flat ground-plane "
                "guess. Run scripts/get_models.sh for real parallax." % model_path)

    def __call__(self, rgb):
        h, w = rgb.shape[:2]
        if self.sess is None:
            # bottom of frame = near, top = far: a fair prior for room/landscape shots
            d = np.linspace(0.15, 1.0, h, dtype=np.float32)[:, None].repeat(w, 1)
            return d
        x = cv2.resize(rgb, (self.size, self.size), interpolation=cv2.INTER_CUBIC)
        x = (x.astype(np.float32) / 255.0 - self.MEAN) / self.STD
        x = x.transpose(2, 0, 1)[None].astype(np.float32)
        d = self.sess.run(None, {self.inp.name: x})[0]
        d = np.squeeze(d).astype(np.float32)
        d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
        lo, hi = np.percentile(d, 2), np.percentile(d, 98)
        d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)  # 1 = near
        return d


def condition_depth(d):
    """Dilate near regions so stretching happens in the background, not on edges."""
    h, w = d.shape
    k = max(3, int(0.012 * max(h, w)) | 1)
    d = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    d = cv2.GaussianBlur(d, (0, 0), k * 0.35)
    return d


# --------------------------------------------------------------------------
# camera moves
# --------------------------------------------------------------------------
# Every move is a set of (start, end) keyframes:
#   Z  zoom (1 = photo just covers the frame)     cx/cy pan across spare image (-1..1)
#   px/py parallax translation (fraction of width, scaled by depth-focus)
#   pz dolly parallax (near grows faster)          roll degrees
#   focus: which depth stays put (far / mid / subject)
MOTIONS = {
    "push_in":     dict(Z=(1.06, 1.24), pz=(0.0, 0.11), focus="mid"),
    "pull_out":    dict(Z=(1.24, 1.06), pz=(0.11, 0.0), focus="mid"),
    "truck_right": dict(Z=(1.14, 1.16), cx=(-0.55, 0.55), px=(0.035, -0.035), focus="far"),
    "truck_left":  dict(Z=(1.14, 1.16), cx=(0.55, -0.55), px=(-0.035, 0.035), focus="far"),
    "orbit_right": dict(Z=(1.16, 1.2), px=(0.045, -0.045), focus="subject"),
    "orbit_left":  dict(Z=(1.16, 1.2), px=(-0.045, 0.045), focus="subject"),
    "crane_up":    dict(Z=(1.14, 1.16), cy=(0.6, -0.6), py=(-0.03, 0.03), focus="far"),
    "crane_down":  dict(Z=(1.14, 1.16), cy=(-0.6, 0.6), py=(0.03, -0.03), focus="far"),
    "pan_right":   dict(Z=(1.04, 1.06), cx=(-0.9, 0.9), px=(0.012, -0.012), focus="far"),
    "pan_left":    dict(Z=(1.04, 1.06), cx=(0.9, -0.9), px=(-0.012, 0.012), focus="far"),
    "reveal":      dict(Z=(1.30, 1.08), pz=(0.12, 0.0), cy=(0.3, 0.0), focus="mid"),
    "spin_in":     dict(Z=(1.12, 1.26), pz=(0.0, 0.08), roll=(-3.5, 0.0), focus="mid"),
    "drift":       dict(Z=(1.08, 1.13), px=(0.012, -0.012), pz=(0.0, 0.04), focus="mid"),
    "static":      dict(Z=(1.04, 1.04), focus="mid"),
}


class Canvas:
    """Precomputed output pixel grids shared by all clips."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        xs = np.arange(W, dtype=np.float32) - (W - 1) / 2
        ys = np.arange(H, dtype=np.float32) - (H - 1) / 2
        self.U, self.V = np.meshgrid(xs, ys)


class PhotoClip:
    """Renders a 2.5D camera move over one photo."""

    def __init__(self, shot, canvas, depth_est, grade, nframes):
        self.cv = canvas
        self.n = max(1, nframes)
        W, H = canvas.W, canvas.H
        img = ImageOps.exif_transpose(Image.open(shot["image"])).convert("RGB")
        self.original = np.asarray(img)
        # source resolution: 1.35x output on the covering axis (headroom for zoom)
        iw, ih = img.size
        cover = max(W / iw, H / ih) * 1.35
        sw, sh = max(W, int(round(iw * cover))), max(H, int(round(ih * cover)))
        src = np.asarray(img.resize((sw, sh), Image.LANCZOS))
        self.src = grade(src)
        self.sw, self.sh = sw, sh
        self.s0 = min(sw / W, sh / H)  # src px per out px at Z=1
        d = depth_est(np.asarray(img.resize((min(sw, 1024), int(min(sw, 1024) * sh / sw)))))
        d = cv2.resize(d, (sw, sh), interpolation=cv2.INTER_LINEAR)
        self.depth = condition_depth(d)
        motion = shot.get("motion", "push_in")
        if motion not in MOTIONS:
            log("unknown motion %r -> push_in" % motion)
            motion = "push_in"
        self.m = MOTIONS[motion]
        self.strength = float(shot.get("strength", 1.0))
        foc = shot.get("focus") or self.m.get("focus", "mid")
        if isinstance(foc, (int, float)):
            self.f = float(foc)
        else:
            q = {"far": 0.0, "mid": 50, "subject": 80}.get(foc, 50)
            self.f = 0.0 if q == 0.0 else float(np.percentile(self.depth, q))

    def _param(self, key, t, default):
        a, b = self.m.get(key, (default, default))
        if key == "Z":  # strength scales the zoom delta around the start
            b = a + (b - a) * self.strength
        else:
            a, b = a * self.strength, b * self.strength
        return a + (b - a) * t

    def get(self, i):
        t = ease_cam(i / max(1, self.n - 1))
        cv = self.cv
        Z = max(1.0, self._param("Z", t, 1.08))
        cxo, cyo = self._param("cx", t, 0.0), self._param("cy", t, 0.0)
        px = self._param("px", t, 0.0) * cv.W
        py = self._param("py", t, 0.0) * cv.W
        pz = self._param("pz", t, 0.0)
        roll = math.radians(self._param("roll", t, 0.0))
        s = self.s0 / Z
        U, V = cv.U, cv.V
        if abs(roll) > 1e-5:
            c, sn = math.cos(roll), math.sin(roll)
            U, V = U * c - V * sn, U * sn + V * c
        Cx = self.sw / 2 + cxo * max(0.0, (self.sw - cv.W * s) / 2)
        Cy = self.sh / 2 + cyo * max(0.0, (self.sh - cv.H * s) / 2)
        us, vs = U * s, V * s
        mx, my = Cx + us, Cy + vs
        if px or py or pz:
            for _ in range(2):  # fixed-point: depth at the *output* pixel
                dd = cv2.remap(self.depth, mx, my, cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_REPLICATE) - self.f
                k = 1.0 - pz * dd
                mx = Cx + us * k - px * dd * s
                my = Cy + vs * k - py * dd * s
        return cv2.remap(self.src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


class VideoClip:
    """A pre-generated AI video (image-to-video) used in place of a photo move."""

    def __init__(self, shot, canvas, grade, nframes, fps):
        self.n, self.W, self.H, self.grade = max(1, nframes), canvas.W, canvas.H, grade
        speed = float(shot.get("speed", 1.0))
        start = float(shot.get("clip_start", 0.0))
        vf = ("setpts=PTS/{sp},fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,"
              "crop={W}:{H}").format(sp=speed, fps=fps, W=self.W, H=self.H)
        cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", shot["clip"], "-vf", vf,
               "-frames:v", str(self.n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        self.pos, self.last = -1, np.zeros((self.H, self.W, 3), np.uint8)
        self.original = None
        if shot.get("image"):
            self.original = np.asarray(ImageOps.exif_transpose(Image.open(shot["image"])).convert("RGB"))

    def get(self, i):
        while self.pos < i:
            buf = self.p.stdout.read(self.W * self.H * 3) if self.p else b""
            if len(buf) < self.W * self.H * 3:
                self.p = None  # clip shorter than slot: hold last frame
                self.pos = i
                break
            self.last = self.grade(np.frombuffer(buf, np.uint8).reshape(self.H, self.W, 3))
            self.pos += 1
        if self.original is None and i == 0:
            self.original = self.last
        return self.last


# --------------------------------------------------------------------------
# transitions  f(A, B, p) -> frame
# --------------------------------------------------------------------------
TRANSITION_FRAMES = {"cut": 0, "whip_left": 8, "whip_right": 8, "whip_up": 8, "whip_down": 8,
                     "zoom": 9, "flash": 10, "spin": 10, "warp": 12, "fade": 12}


def _shift(img, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), borderMode=cv2.BORDER_REFLECT101)


def tr_whip(A, B, p, direction):
    H, W = A.shape[:2]
    e = smooth(p)
    horiz = direction in ("left", "right")
    sign = -1 if direction in ("left", "up") else 1
    span = W if horiz else H
    # A exits, B enters, both travelling the same way
    if p < 0.5:
        img, off = A, sign * e * span * 0.6
    else:
        img, off = B, -sign * (1 - e) * span * 0.6
    img = _shift(img, off if horiz else 0, 0 if horiz else off)
    k = int(span * 0.22 * bump(p)) | 1
    if k > 2:
        img = cv2.blur(img, (k, 1) if horiz else (1, k))
    return img


def _scale(img, s, angle=0.0):
    H, W = img.shape[:2]
    M = cv2.getRotationMatrix2D((W / 2, H / 2), angle, s)
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT101)


def _radial_blur(img, base, amount, angle=0.0, spread=0.0, n=6):
    acc = np.zeros(img.shape, np.float32)
    for i in range(n):
        f = i / (n - 1) if n > 1 else 0
        acc += _scale(img, base * (1 + amount * f), angle + spread * (f - 0.5))
    return (acc / n).astype(np.uint8)


def tr_zoom(A, B, p):
    if p < 0.5:
        q = p / 0.5
        return _radial_blur(A, 1 + 0.6 * q * q, 0.25 * q)
    q = (1 - p) / 0.5
    return _radial_blur(B, 1 + 0.45 * q * q, 0.25 * q)


def tr_spin(A, B, p):
    if p < 0.5:
        q = smooth(p / 0.5)
        return _radial_blur(A, 1 + 0.35 * q, 0.05 * q, angle=-60 * q, spread=25 * q, n=5)
    q = smooth((1 - p) / 0.5)
    return _radial_blur(B, 1 + 0.35 * q, 0.05 * q, angle=60 * q, spread=25 * q, n=5)


def tr_flash(A, B, p):
    w = smooth((p - 0.3) / 0.4)
    img = cv2.addWeighted(A, 1 - w, B, w, 0)
    b = bump(p) ** 1.5
    if b > 0.05:
        k = int(40 * b) | 1
        img = cv2.GaussianBlur(img, (k, k), 0)
    warm = np.array([255, 244, 228], np.float32)
    out = img.astype(np.float32) * (1 - 0.85 * b) + warm * 0.95 * b
    return np.clip(out, 0, 255).astype(np.uint8)


def _bulge(img, k):
    H, W = img.shape[:2]
    a = max(W, H)
    x = (np.arange(W, dtype=np.float32) - W / 2) / (a / 2)
    y = (np.arange(H, dtype=np.float32) - H / 2) / (a / 2)
    X, Y = np.meshgrid(x, y)
    r2 = X * X + Y * Y
    f = (1 - k) + k * np.minimum(r2, 4.0) * 0.6
    mx = X * f * (a / 2) + W / 2
    my = Y * f * (a / 2) + H / 2
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


def tr_warp(A, B, p):
    if p < 0.5:
        img = _bulge(A, 0.75 * smooth(p / 0.5))
    else:
        img = _bulge(B, 0.75 * smooth((1 - p) / 0.5))
    k = int(25 * bump(p)) | 1
    return cv2.GaussianBlur(img, (k, k), 0) if k > 2 else img


def tr_fade(A, B, p):
    w = smooth(p)
    return cv2.addWeighted(A, 1 - w, B, w, 0)


def apply_transition(name, A, B, p):
    if name.startswith("whip_"):
        return tr_whip(A, B, p, name.split("_", 1)[1])
    return {"zoom": tr_zoom, "spin": tr_spin, "flash": tr_flash,
            "warp": tr_warp, "fade": tr_fade}.get(name, tr_fade)(A, B, p)


# --------------------------------------------------------------------------
# typography
# --------------------------------------------------------------------------
def font(name, size, weight=None):
    path = os.path.join(FONT_DIR, name) if not os.path.isabs(name) else name
    try:
        f = ImageFont.truetype(path, size)
        if weight is not None:
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
        return f
    except Exception:
        for fb in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
            if os.path.exists(fb):
                return ImageFont.truetype(fb, size)
        return ImageFont.load_default()


def text_width(fnt, txt, track):
    return sum(fnt.getlength(c) for c in txt) + track * max(0, len(txt) - 1)


def draw_tracked(draw, xy_center, txt, fnt, fill, track=0.0):
    x0 = xy_center[0] - text_width(fnt, txt, track) / 2
    x = x0
    for c in txt:
        draw.text((x, xy_center[1]), c, font=fnt, fill=fill, anchor="ls")
        x += fnt.getlength(c) + track


def render_title_layer(W, H, title, style):
    """RGBA layer: top gradient + kicker / big serif title / tracked subtitle."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pos = title.get("position", "top")
    # legibility gradient
    grad = np.zeros((H, W, 4), np.uint8)
    gh = int(H * 0.38)
    a = (np.linspace(1, 0, gh) ** 1.6 * 120).astype(np.uint8)
    if pos == "bottom":
        grad[H - gh:, :, 3] = a[::-1, None]
    elif pos == "top":
        grad[:gh, :, 3] = a[:, None]
    layer = Image.alpha_composite(layer, Image.fromarray(grad, "RGBA"))

    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    color = title.get("color", "#ffffff")
    serif = style.get("font_title", "InstrumentSerif-Regular.ttf")
    sans = style.get("font_body", "Montserrat-Variable.ttf")
    main = (title.get("text") or "").upper() if title.get("uppercase", True) else title.get("text", "")
    lines = [l for l in main.split("\n") if l.strip()]
    # auto-fit big title to 86% width
    size = int(W * 0.15)
    fnt = font(serif, size)
    widest = max([text_width(fnt, l, 0) for l in lines] or [1])
    if widest > W * 0.86:
        size = int(size * W * 0.86 / widest)
        fnt = font(serif, size)
    ksz, ssz = int(W * 0.022), int(W * 0.04)
    kf, sf = font(sans, ksz, 500), font(sans, ssz, 500)
    y = {"top": int(H * 0.115), "center": int(H * 0.42), "bottom": int(H * 0.70)}.get(pos, int(H * 0.115))
    cx = W / 2
    if title.get("kicker"):
        y += ksz
        draw_tracked(d, (cx, y), title["kicker"].upper(), kf, color, track=ksz * 0.25)
        y += int(ksz * 0.6)
    for l in lines:
        y += int(size * 0.86)
        draw_tracked(d, (cx, y), l, fnt, color, track=0)
        y += int(size * 0.04)
    if title.get("subtitle"):
        y += int(ssz * 1.25)
        draw_tracked(d, (cx, y), title["subtitle"].upper(), sf, color, track=ssz * 0.12)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(txt.getchannel("A").point(lambda v: int(v * 0.5)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(W * 0.008))
    layer = Image.alpha_composite(layer, shadow)
    layer = Image.alpha_composite(layer, txt)
    return np.asarray(layer)


class Overlay:
    def __init__(self, rgba, start_f, end_f, fps):
        self.fps = fps
        a = rgba[..., 3]
        ys = np.where(a.max(1) > 0)[0]
        self.y0, self.y1 = (int(ys.min()), int(ys.max()) + 1) if len(ys) else (0, 0)
        self.rgb = rgba[self.y0:self.y1, :, :3].astype(np.float32)
        self.a = rgba[self.y0:self.y1, :, 3:4].astype(np.float32) / 255
        self.s, self.e = start_f, end_f

    def apply(self, frame, i):
        if i < self.s or i >= self.e or self.y1 <= self.y0:
            return frame
        fin = smooth((i - self.s) / (0.4 * self.fps))
        fout = smooth((self.e - i) / (0.25 * self.fps))
        k = min(fin, fout)
        dy = int((1 - fin) * 24)
        y0, y1 = self.y0 + dy, min(frame.shape[0], self.y1 + dy)
        n = y1 - y0
        region = frame[y0:y1].astype(np.float32)
        a = self.a[:n] * k
        frame = frame.copy()
        frame[y0:y1] = (region * (1 - a) + self.rgb[:n] * a).astype(np.uint8)
        return frame


# --------------------------------------------------------------------------
# end card + compare intro
# --------------------------------------------------------------------------
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class EndCard:
    def __init__(self, card, W, H, fps, nframes, style):
        self.n, self.fps = max(1, nframes), fps
        bg = hex_rgb(card.get("bg", "#1b1a1d"))
        fg = card.get("color", "#ffffff")
        accent = card.get("accent", "#d4af7a")
        serif = style.get("font_title", "InstrumentSerif-Regular.ttf")
        sans = style.get("font_body", "Montserrat-Variable.ttf")
        self.bg = np.zeros((H, W, 3), np.uint8)
        self.bg[:] = bg
        self.layers = []  # (rgba, delay seconds)
        y = int(H * 0.40)
        if card.get("logo") and os.path.exists(card["logo"]):
            lg = Image.open(card["logo"]).convert("RGBA")
            lw = int(W * 0.30)
            lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            L.paste(lg, ((W - lw) // 2, y - lg.height), lg)
            self.layers.append((np.asarray(L), 0.0))
            y += int(H * 0.03)
        if card.get("headline"):
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(L)
            sz = int(W * 0.11)
            f = font(serif, sz)
            lines = card["headline"].split("\n")
            wmax = max(text_width(f, l, 0) for l in lines)
            if wmax > W * 0.86:
                sz = int(sz * W * 0.86 / wmax)
                f = font(serif, sz)
            for l in lines:
                y += int(sz * 0.95)
                draw_tracked(d, (W / 2, y), l, f, fg)
            self.layers.append((np.asarray(L), 0.15))
        if card.get("sub"):
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(L)
            sz = int(W * 0.032)
            y += int(sz * 2.2)
            draw_tracked(d, (W / 2, y), card["sub"].upper(), font(sans, sz, 500), fg, track=sz * 0.18)
            self.layers.append((np.asarray(L), 0.3))
        if card.get("cta"):
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(L)
            sz = int(W * 0.036)
            f = font(sans, sz, 600)
            tw = text_width(f, card["cta"], sz * 0.06)
            y += int(H * 0.06)
            pw, ph = tw + sz * 2.4, sz * 2.6
            d.rounded_rectangle([W / 2 - pw / 2, y, W / 2 + pw / 2, y + ph], radius=ph / 2,
                                outline=accent, width=max(2, W // 360))
            draw_tracked(d, (W / 2, y + ph / 2 + sz * 0.36), card["cta"], f, fg, track=sz * 0.06)
            self.layers.append((np.asarray(L), 0.45))
        self.ovs = [Overlay(rgba, int(dl * fps), 10 ** 9, fps) for rgba, dl in self.layers]

    def get(self, i):
        f = self.bg
        for ov in self.ovs:
            f = ov.apply(f, i)
        return f


def cover(img, w, h):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    nw, nh = max(w, int(round(iw * s))), max(h, int(round(ih * s)))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
    x, y = (nw - w) // 2, (nh - h) // 2
    return r[y:y + h, x:x + w]


class CompareClip:
    """'Your Photos' (static) vs 'AI Reel' (moving) split screen, like app ads."""

    def __init__(self, sub_timeline, intro, W, H, style):
        self.tl, self.W, self.H = sub_timeline, W, H
        self.n = sub_timeline.total
        self.gen = sub_timeline.frames()
        self.pos = -1
        self.cur = None
        self.pw = W // 2 - 2
        self.py0, self.ph = int(H * 0.247), int(H * 0.54)
        base = np.zeros((H, W, 3), np.uint8)
        L = Image.fromarray(base)
        d = ImageDraw.Draw(L)
        sz = int(W * 0.026)
        f = font(style.get("font_body", "Montserrat-Variable.ttf"), sz, 700)
        for k, lab in enumerate([intro.get("left_label", "Your Photos"),
                                 intro.get("right_label", "AI Reel in one tap")]):
            cx = W / 4 + k * W / 2
            tw = f.getlength(lab)
            y = self.py0 - sz * 1.9
            d.rounded_rectangle([cx - tw / 2 - sz * 0.6, y, cx + tw / 2 + sz * 0.6, y + sz * 1.5],
                                radius=sz * 0.35, fill=(255, 255, 255))
            d.text((cx, y + sz * 0.75), lab, font=f, fill=(0, 0, 0), anchor="mm")
        self.base = np.asarray(L).copy()
        self.left_cache = {}

    def get(self, i):
        while self.pos < i:
            try:
                self.cur = next(self.gen)
            except StopIteration:
                pass
            self.pos += 1
        frame, active = self.cur
        out = self.base.copy()
        clip = self.tl.clips[active]
        if active not in self.left_cache:
            orig = clip.original if clip.original is not None else frame
            self.left_cache[active] = cover(orig, self.pw, self.ph)
        out[self.py0:self.py0 + self.ph, 0:self.pw] = self.left_cache[active]
        out[self.py0:self.py0 + self.ph, self.W - self.pw:] = cover(frame, self.pw, self.ph)
        return out


# --------------------------------------------------------------------------
# timeline
# --------------------------------------------------------------------------
class Timeline:
    """clips[i] owns [cut[i-1], cut[i]); transitions straddle each cut."""

    def __init__(self, cuts, trans, total):
        self.cuts, self.trans, self.total = cuts, trans, total  # cuts: len n-1
        self.clips = []

    def spans(self, n):
        out = []
        for i in range(n):
            a = 0 if i == 0 else self.cuts[i - 1] - TRANSITION_FRAMES[self.trans[i - 1]] // 2
            b = self.total if i == n - 1 else self.cuts[i] + (TRANSITION_FRAMES[self.trans[i]] + 1) // 2
            out.append((max(0, a), b))
        return out

    def frames(self):
        n = len(self.clips)
        spans = self.spans(n)
        for g in range(self.total):
            i = 0
            while i < n - 1 and g >= self.cuts[i]:
                i += 1
            frame, active = None, i
            # inside a transition window?
            for j in (i - 1, i):
                if 0 <= j < n - 1:
                    T = TRANSITION_FRAMES[self.trans[j]]
                    a = self.cuts[j] - T // 2
                    if T and a <= g < a + T:
                        p = (g - a + 0.5) / T
                        A = self.clips[j].get(g - spans[j][0])
                        B = self.clips[j + 1].get(g - spans[j + 1][0])
                        frame = apply_transition(self.trans[j], A, B, p)
                        active = j if p < 0.5 else j + 1
                        break
            if frame is None:
                frame = self.clips[i].get(g - spans[i][0])
            yield frame, active


# --------------------------------------------------------------------------
# music / beats
# --------------------------------------------------------------------------
def media_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    try:
        return float(out.strip())
    except ValueError:
        return 0.0


def detect_beats(path, start=0.0, dur=60.0, sr=22050):
    """Return (bpm, beat_times) using spectral-flux onsets + autocorrelation tempo."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", path,
                          "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if len(x) < sr * 2:
        return None, []
    hop, nfft = 512, 2048
    frames = np.lib.stride_tricks.sliding_window_view(x, nfft)[::hop] * np.hanning(nfft)
    mag = np.log1p(100 * np.abs(np.fft.rfft(frames, axis=1)))
    flux = np.maximum(0, np.diff(mag, axis=0)).sum(1)
    flux = np.convolve(flux, np.hanning(5) / 2.5, "same")
    flux -= np.convolve(flux, np.ones(16) / 16, "same")  # local mean removal
    env = np.maximum(flux, 0)
    env /= env.max() + 1e-9
    rate = sr / hop
    ac = np.fft.irfft(np.abs(np.fft.rfft(env, 2 * len(env))) ** 2)[:len(env)]
    lags = np.arange(len(ac))
    bpm_of = 60 * rate / np.maximum(lags, 1)
    ok = (bpm_of >= 70) & (bpm_of <= 180)
    weight = np.exp(-0.5 * (np.log2(bpm_of / 120) / 0.9) ** 2)
    score = np.where(ok, ac * weight, -np.inf)
    L = int(np.argmax(score))
    # parabolic refine of the lag
    if 1 <= L < len(ac) - 1:
        y0, y1, y2 = ac[L - 1], ac[L], ac[L + 1]
        L = L + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-9)
    bpm = 60 * rate / L
    # choose phase with max onset energy on the grid
    best, best_ph = -1, 0.0
    for ph in np.linspace(0, L, 48, endpoint=False):
        idx = np.arange(ph, len(env) - 1, L)
        v = np.interp(idx, np.arange(len(env)), env).sum()
        if v > best:
            best, best_ph = v, ph
    lag = (nfft + hop) / sr  # flux peaks this late relative to the true onset
    beats = [float(b) for b in np.arange(best_ph, len(env), L) / rate + lag]
    if beats and beats[0] - L / rate >= 0:
        beats.insert(0, beats[0] - L / rate)
    return bpm, beats


def plan_cuts(durations, beats, fps, min_gap=0.33):
    """Cut times (s) after each shot. Snap to beats when available."""
    cuts, t = [], 0.0
    for d in durations:
        target = t + d
        if beats:
            cands = [b for b in beats if b >= t + min_gap]
            if cands:
                target = min(cands, key=lambda b: abs(b - target))
        cuts.append(target)
        t = target
    return [int(round(c * fps)) for c in cuts]


# --------------------------------------------------------------------------
# plan
# --------------------------------------------------------------------------
AUTO_MOTIONS = ["push_in", "truck_right", "orbit_left", "crane_up", "pull_out",
                "truck_left", "orbit_right", "spin_in"]
AUTO_TRANS = ["whip_left", "zoom", "whip_right", "flash", "spin", "whip_up", "zoom", "whip_left"]


def auto_plan(photos, title=None, music=None):
    shots = []
    for k, p in enumerate(photos):
        try:
            w, h = ImageOps.exif_transpose(Image.open(p)).size
        except Exception:
            continue
        mot = AUTO_MOTIONS[k % len(AUTO_MOTIONS)]
        if w / h > 1.25 and k % 2 == 0:
            mot = "pan_right" if (k // 2) % 2 == 0 else "pan_left"
        shots.append({"image": p, "motion": mot, "duration": 1.0,
                      "transition": AUTO_TRANS[k % len(AUTO_TRANS)]})
    if shots:
        shots[0]["motion"], shots[0]["duration"] = "reveal", 1.4
    plan = {"output": "reel.mp4", "size": [1080, 1920], "fps": 30, "grade": "warm",
            "music": music, "music_start": 0.0, "shots": shots,
            "end_card": None}
    if title:
        plan["title"] = {"kicker": "", "text": title, "subtitle": "", "start": 0.3}
    return plan


def render(plan, args):
    W, H = plan.get("size", [1080, 1920])
    if args.preview:
        W, H = W // 2, H // 2
    W, H = int(W) // 2 * 2, int(H) // 2 * 2  # x264 needs even dimensions
    fps = int(plan.get("fps", 30))
    style = plan.get("style", {})
    grade = Grade(plan.get("grade", "warm"))
    canvas = Canvas(W, H)
    depth = DepthEstimator(plan.get("depth_model") or args.model)
    shots = plan["shots"]
    if not shots:
        sys.exit("no shots in plan")

    # ---- beat grid
    music, beats, bpm = plan.get("music"), [], plan.get("bpm")
    mstart = float(plan.get("music_start", 0.0))
    if music and os.path.exists(music) and not bpm:
        bpm, beats = detect_beats(music, mstart, 90)
        if bpm:
            log("music tempo ~%.1f BPM, %d beats" % (bpm, len(beats)))
    elif bpm:
        offset = float(plan.get("beat_offset", 0.0))
        beats = [offset + k * 60.0 / bpm for k in range(400)]
    if beats and plan.get("beats_per_cut"):
        # force a fixed cadence: every N beats
        n = int(plan["beats_per_cut"])
        beats = beats[::n]

    intro = plan.get("intro") or {}
    n_intro = int(intro.get("shots", 0)) if intro.get("type") == "compare" else 0
    n_intro = min(n_intro, len(shots) - 1)
    durs = [float(s.get("duration", 1.0)) for s in shots]
    cuts = plan_cuts(durs, beats, fps)  # cut after each shot
    card = plan.get("end_card")
    card_frames = int(float(card.get("duration", 2.0)) * fps) if card else 0
    total = cuts[-1] + card_frames
    trans = [s.get("transition", "whip_left") for s in shots]
    trans = [t if t in TRANSITION_FRAMES else "fade" for t in trans]

    def clip_for(k, nframes):
        s = shots[k]
        if s.get("clip"):
            return VideoClip(s, canvas, grade, nframes, fps)
        return PhotoClip(s, canvas, depth, grade, nframes)

    # ---- main timeline
    if n_intro:
        sub_cuts = cuts[:n_intro - 1]
        main_shots = list(range(n_intro, len(shots)))
        main_cuts = [cuts[n_intro - 1]] + [cuts[k] for k in main_shots[:-1]]
        main_trans = [intro.get("transition", "warp")] + [trans[k] for k in main_shots[:-1]]
    else:
        main_shots = list(range(len(shots)))
        main_cuts = cuts[:-1]
        main_trans = trans[:-1]
    if card:
        main_cuts = main_cuts + [cuts[-1]]
        main_trans = main_trans + [card.get("transition", trans[-1] if trans[-1] != "cut" else "fade")]
    tl = Timeline(main_cuts, main_trans, total)
    n_main = (1 if n_intro else 0) + len(main_shots) + (1 if card else 0)
    spans = tl.spans(n_main)
    log("rendering %d shots, %.1fs @ %dx%d" % (len(shots), total / fps, W, H))

    k = 0
    if n_intro:
        a, b = spans[0]
        sub = Timeline(sub_cuts, trans[:n_intro - 1], b - a)
        sspans = sub.spans(n_intro)
        sub.clips = [clip_for(j, sspans[j][1] - sspans[j][0]) for j in range(n_intro)]
        tl.clips.append(CompareClip(sub, intro, W, H, style))
        k = 1
    for j in main_shots:
        a, b = spans[k]
        tl.clips.append(clip_for(j, b - a))
        k += 1
    if card:
        a, b = spans[k]
        tl.clips.append(EndCard(card, W, H, fps, b - a, style))

    # ---- title overlay
    overlays = []
    title = plan.get("title")
    if title and (title.get("text") or title.get("kicker")):
        t0 = float(title.get("start", 0.3))
        if n_intro and "start" not in title:
            t0 = cuts[n_intro - 1] / fps + 0.15
        if n_intro:
            t0 = max(t0, cuts[n_intro - 1] / fps)
        t1 = title.get("end")
        if t1:
            e = int(float(t1) * fps)
        else:
            e = cuts[-1] - TRANSITION_FRAMES[main_trans[-1]] // 2 if card else total
        overlays.append(Overlay(render_title_layer(W, H, title, style), int(t0 * fps), e, fps))

    # ---- encode
    out = args.output or plan.get("output", "reel.mp4")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    dur = total / fps
    vf = ["format=yuv420p"]
    if style.get("vignette", True):
        vf.append("vignette=angle=PI/5")
    if style.get("grain", True):
        vf.append("noise=c0s=5:c0f=t+u")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "%dx%d" % (W, H), "-r", str(fps), "-i", "-"]
    if music and os.path.exists(music):
        cmd += ["-ss", str(mstart), "-i", music, "-map", "0:v", "-map", "1:a",
                "-af", "afade=t=out:st=%.2f:d=1.2" % max(0, dur - 1.2),
                "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-vf", ",".join(vf), "-c:v", "libx264", "-preset", "medium" if not args.preview else "veryfast",
            "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-t", "%.3f" % dur, out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for g, (frame, _) in enumerate(tl.frames()):
            for ov in overlays:
                frame = ov.apply(frame, g)
            enc.stdin.write(np.ascontiguousarray(frame, np.uint8).tobytes())
            if g % fps == 0:
                log("  %5.1fs / %.1fs" % (g / fps, dur))
    finally:
        enc.stdin.close()
        enc.wait()
    if enc.returncode != 0:
        sys.exit("ffmpeg failed")
    log("wrote", out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", help="plan JSON (see references/plan-schema.md)")
    ap.add_argument("--photos", help="folder of photos (auto plan)")
    ap.add_argument("-o", "--output")
    ap.add_argument("--title")
    ap.add_argument("--music")
    ap.add_argument("--write-plan", help="write the auto plan to this path and exit")
    ap.add_argument("--model", default=DEFAULT_MODEL, help="depth ONNX model path")
    ap.add_argument("--preview", action="store_true", help="half resolution, fast encode")
    args = ap.parse_args()
    if args.plan:
        with open(args.plan) as f:
            plan = json.load(f)
        base = os.path.dirname(os.path.abspath(args.plan))
        for s in plan.get("shots", []):  # plan-relative paths
            for key in ("image", "clip"):
                if s.get(key) and not os.path.isabs(s[key]):
                    s[key] = os.path.join(base, s[key])
        for key in ("music",):
            if plan.get(key) and not os.path.isabs(plan[key]):
                plan[key] = os.path.join(base, plan[key])
        ec = plan.get("end_card") or {}
        if ec.get("logo") and not os.path.isabs(ec["logo"]):
            ec["logo"] = os.path.join(base, ec["logo"])
    elif args.photos:
        photos = sorted(p for p in glob.glob(os.path.join(args.photos, "*"))
                        if p.lower().endswith(IMG_EXT))
        plan = auto_plan(photos, args.title, args.music)
        if args.write_plan:
            with open(args.write_plan, "w") as f:
                json.dump(plan, f, indent=2)
            log("wrote plan", args.write_plan)
            return
    else:
        ap.error("give --plan or --photos")
    render(plan, args)


if __name__ == "__main__":
    main()
