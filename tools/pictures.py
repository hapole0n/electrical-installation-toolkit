"""All pictures and films of the README, drawn from the calculation and from the tables of the reports.

python tools/pictures.py banner | fault [N] | lab | charts | mp4 OUT_DIR
N: only every N-th picture, for a quick look
"""
from __future__ import annotations

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/style")]
import okna as o  # noqa: E402
import scene  # noqa: E402
from okna import Box  # noqa: E402
from ostre import Ostry, kadr, zapisz  # noqa: E402

from installkit.breaker import Breaker  # noqa: E402
from installkit.cli import RCD_TIME, scenarios  # noqa: E402
from installkit.compensation import powers, read  # noqa: E402
from installkit.fault import ALLOWED, c1_limit  # noqa: E402
from installkit.house import House  # noqa: E402
from installkit.rcd import LIMITS, evaluate  # noqa: E402
from installkit.wires import OMEGA  # noqa: E402

ASSETS, PHOTOS, DATA = ROOT / "docs/assets", ROOT / "docs/photos", ROOT / "data"
HOUSE = House(ROOT / "design/house_2025.yaml")
FAULTS = scenarios(HOUSE)
MS = 110
COLORS = {"socket": (0, 110, 120), "reel": (208, 32, 32), "reel_rcd": (0, 0, 128), "cut_pe_rcd": (122, 59, 150)}
ACTS = [
    ("socket", "1. The machine is in the last socket of the house. Only the breaker protects."),
    ("reel", "2. The same machine on a 50 m reel. Only the breaker protects."),
    ("reel_rcd", "3. The same reel, now with a residual current device of 30 mA."),
    ("cut_pe_rcd", "4. The protective wire in the reel is broken. The breaker does not notice 0.2 A."),
]


def clock(t: float) -> str:
    return "before the fault" if t < 0 else f"{1000 * t:.0f} ms" if t < 0.1 else f"{t:.1f} s"


def moments(name: str) -> list[float]:
    """Seconds after the fault for every frame."""
    end, _ = FAULTS[name].opens()
    slow = [i * 0.002 for i in range(16)]
    if end < 0.1:
        return [-1] * 5 + slow + [0.032 + i * 0.006 for i in range(12)] + [0.1] * 12
    fast = list(np.geomspace(0.12, end, 20))
    return [-1] * 5 + slow + [0.032 + i * 0.006 for i in range(12)] + fast + [end + 1] * 14


def state(name: str, t: float, phase: float) -> dict:
    f = FAULTS[name]
    end, who = f.opens()
    live = 0 <= t < end
    amps = f.current if live else 0.0
    return {"reel": name != "socket", "cut": f.pe_broken, "phase": phase,
            "breaker": not (t >= end and who == "breaker"),
            "rcd": None if f.rcd_time is None else not (t >= end and who == "RCD"),
            "amps": amps, "amps_text": f"{amps:.3g} A" if amps > 1 or not live else f"{amps:.1f} A",
            "volts": f.touch_voltage if live else 0, "milliamps": f.body_current if live else 0}


def scope(name: str, t: float, w: int, h: int) -> Image.Image:
    """Current over the first 100 ms."""
    f = FAULTS[name]
    end, who = f.opens()
    p = scene.Paper(w, h, (6, 24, 32))
    top, zero, k = 230.0, h / 2, (h / 2 - 12) / 230.0
    x = lambda s: 12 + s * 1000 * (w - 24) / 100  # noqa: E731
    for ms in range(0, 101, 10):
        p.line([(x(ms / 1000), 6), (x(ms / 1000), h - 6)], (22, 66, 74), 1)
    for a in (-200, -100, 0, 100, 200):
        p.line([(12, zero - a * k), (w - 12, zero - a * k)], (22, 66, 74), 2 if a == 0 else 1)
        if a > 0:
            p.text(w - 14, zero - a * k + 3, f"{a} A", 16, (120, 170, 170), "rt", False)
    for ms in (20, 40, 60, 80):
        p.text(x(ms / 1000) + 4, h - 8, f"{ms} ms", 16, (120, 170, 170), "lb", False)
    limit = f.breaker.sure * math.sqrt(2)
    for s in (-1, 1):
        for q in range(12, w - 12, 18):
            p.line([(q, zero + s * limit * k), (q + 9, zero + s * limit * k)], (242, 178, 51), 2)
    p.text(w - 80, zero - limit * k - 5, "from here B16 opens at once", 17, (242, 178, 51), "rb")
    # the measured time of the RCD ends when the current stops, so the fault begins at a fitting angle of the voltage
    angle = 0.0 if f.rcd_time is None or f.pe_broken else math.atan2(f.loop.imag, f.loop.real) - OMEGA * f.rcd_time
    if t >= 0:
        ts = np.linspace(0, min(t, end, 0.1), 700)
        ys = np.clip(f.wave(ts, angle), -top, top)
        p.line([(x(a), zero - b * k) for a, b in zip(ts, ys, strict=True)], (46, 230, 110), 4)
        if f.current < 1:
            p.text(x(0.03), zero + 34, "0.2 A is too small for this scale", 20, (120, 170, 170), "lm", False)
        if t >= end and end < 0.1:
            p.line([(x(end), 10), (x(end), h - 10)], (255, 90, 90), 3)
            p.line([(x(end), zero), (w - 12, zero)], (46, 230, 110), 4)
            p.text(x(end) + 10, h - 54, f"{who} off after {1000 * end:.0f} ms", 24, (255, 150, 150), "lb")
        elif t > 0.1:
            msg = f"still on after {t:.1f} s" if t < end else f"breaker off after {end:.0f} s"
            p.rect(w / 2 - 190, zero - 30, w / 2 + 190, zero + 30, (6, 24, 32), (255, 90, 90), 6, 3)
            p.text(w / 2, zero, msg, 30, (255, 150, 150), "mm")
    return p.done()


def body(done: list[str], name: str | None, t: float, w: int, h: int) -> Image.Image:
    """Current through the person over time, logarithmic, with the curve c1."""
    p = scene.Paper(w, h, (255, 255, 255))
    x0, x1, y0, y1 = 62, w - 14, h - 34, 10
    X = lambda s: x0 + (math.log10(max(s, .01)) + 2) / 3.5 * (x1 - x0)  # noqa: E731
    Y = lambda m: y0 - (math.log10(m) - 1) / 2 * (y0 - y1)  # noqa: E731
    curve = [(X(a), Y(b)) for a, b in ((s, c1_limit(s)) for s in np.geomspace(.01, 31.6, 60))]
    p.poly([(x0, y1), *curve, (x1, y1)], (255, 222, 218))
    p.poly([(x0, y0), *curve, (x1, y0)], (228, 243, 228))
    for s, lab in ((.01, "10 ms"), (.1, "0.1 s"), (1, "1 s"), (10, "10 s")):
        p.line([(X(s), y1), (X(s), y0)], (200, 200, 200), 1)
        p.text(X(s), y0 + 6, lab, 17, scene.INK, "ma", False)
    for m in (10, 30, 100, 300, 1000):
        p.line([(x0, Y(m)), (x1, Y(m))], (200, 200, 200), 1)
        p.text(x0 - 6, Y(m), f"{m}", 16, scene.INK, "rm", False)
    p.line(curve, scene.RED, 4)
    p.text(x1 - 10, y1 + 24, "the heart can fibrillate", 21, scene.RED, "rm")
    p.text(x0 + 10, y0 - 14, "below c1: improbable", 19, scene.GREEN, "lm")
    p.text(x0 + 6, y1 + 12, "mA", 16, scene.INK, "lm")
    for i, (key, _) in enumerate(ACTS, 1):
        f = FAULTS[key]
        now = f.opens()[0] if key in done else t if key == name else -1
        if now < 0:
            continue
        now = min(now, f.opens()[0])
        y = Y(f.body_current) + (7 if key == "reel_rcd" else 0)
        p.line([(X(.01), y), (X(now), y)], COLORS[key], 6)
        p.circle(X(now), y, 11, COLORS[key], (255, 255, 255), 2)
        below = key in ("socket", "reel_rcd")
        p.text(X(now) + (17 if key != "socket" else 8), y + (15 if below else -14), str(i), 22, COLORS[key], "mm")
    return p.done()


def fault_frames(every: int = 1) -> tuple[list, list[int]]:
    out, ms, done, n = [], [], [], 0
    for name, words in ACTS:
        for t in moments(name)[every - 1::every]:
            n += every
            s = Ostry(840, 460)
            c = s.window(8, 6, 824 + 4, 262, "fault.sim", "lamp", status=[words, clock(min(t, FAULTS[name].opens()[0]) if t > .1 else t)])
            s.rect(Box(c.x, c.y, c.w, c.h), o.WHITE)
            s.foto(Box(c.x, c.y, 820, 216), scene.house(state(name, t, n * .23)).resize((1640, 432), Image.LANCZOS))
            c = s.window(8, 273, 410, 180, "current in the phase wire, first 100 ms", "scope")
            b = Box(c.x + 1, c.y + 1, 400, 150)
            s.foto(b, scope(name, t, 800, 300))
            c = s.window(424, 273, 412, 180, "current through the person and its time", "chart")
            b = Box(c.x + 1, c.y + 1, 402, 150)
            s.foto(b, body(done, name, t, 804, 300))
            out.append(s.gotowa())
            ms.append(MS * every)
        done.append(name)
        ms[-1] = 900
    ms[-1] = 2500
    return out, ms


def banner_frames() -> tuple[list, list[int]]:
    out, ms, n = [], [], 0
    lines = ["report 2025", "321 A", "wire back added", "170 A", "warm wires", "143 A", "B16 needs", "80 A"]
    acts = [("reel", "reel, breaker only"), ("reel_rcd", "reel, with RCD")]
    for name, words in acts:
        ts = moments(name)
        for t in ts[::2] if name == "reel" else ts:
            n += 1
            s = Ostry(840, 280)
            c = s.window(8, 6, 244, 240, "electrical-installation-toolkit", "power", status="study tool, not for real installations")
            s.lines(c.x + 10, c.y + 8, ["71.5 A is", "too little"], "h1s", o.NAVY, 31)
            s.lines(c.x + 10, c.y + 78, ["A fault to the metal case at the end", "of a long cable: the breaker may wait", "17 seconds, the residual current", "device opens after 22 milliseconds.", "",
                                         "Fault loop, touch voltage, voltage", "drop, power factor, RCD tests."], "ui", step=15)
            st = state(name, t, n * .23)
            f = FAULTS[name]
            end, who = f.opens()
            word = f"{who} off after {end * 1000:.0f} ms" if t >= end and end < .1 else f"breaker off after {end:.0f} s" if t >= end else clock(t)
            c = s.window(256, 6, 400, 240, words, "lamp", status=[f"breaker {'on' if st['breaker'] else 'OFF'}",
                         "no RCD" if st["rcd"] is None else f"RCD {'on' if st['rcd'] else 'OFF'}", word])
            s.foto(Box(c.x, c.y, 392, 194), scene.house(st).crop((848, 42, 1632, 430)))
            c = s.window(660, 6, 174, 128, "lab, 2024", "camera_photo")
            k = (n // 4) % 11 + 1
            s.foto(Box(c.x + 1, c.y + 1, 164, 100), kadr(Image.open(PHOTOS / f"meters_{k:02d}.jpg"), 164, 100, .28, .3, 1.5))
            c = s.window(660, 137, 174, 109, "the last socket", "term")
            s.sunken(Box(c.x, c.y, c.w, c.h), o.BLACK)
            for i in range(4):
                s.text(c.x + 7, c.y + 6 + i * 18, lines[2 * i], "term", o.LIGHT)
                s.text(c.r - 8, c.y + 6 + i * 18, lines[2 * i + 1], "term", (255, 100, 90) if i == 0 else o.GREEN if i < 3 else o.GOLD, anchor="ra")
            s.taskbar([("power", "toolkit"), ("lamp", "fault.sim"), ("camera_photo", "lab")], "27.12", active=1)
            out.append(s.gotowa())
            ms.append(MS)
        ms[-1] = 1200
    ms[-1] = 2500
    return out, ms


def lab_frames() -> tuple[list, list[int]]:
    rows, out = read(DATA / "compensation_automatic.csv"), []
    for k in range(len(rows)):
        s = Ostry(840, 372)
        c = s.window(8, 6, 516, 358, "compensation board, 16 October 2024", "camera_photo",
                     status=[f"photo {k + 1} of 11", "from our lab report, turned into a film"])
        s.foto(Box(c.x + 1, c.y + 1, 506, 310), kadr(Image.open(PHOTOS / f"meters_{k + 1:02d}.jpg"), 506, 310))
        c = s.window(530, 6, 302, 358, "compensation_automatic.csv", "chart", status="A1: current from the grid")
        s.sunken(Box(c.x + 2, c.y + 2, c.w - 4, c.h - 4))
        for x, h in ((16, "row"), (56, "A1, A"), (112, "cos"), (166, "0"), (264, "1")):
            s.text(c.x + x, c.y + 10, h, "uib")
        for i, q in enumerate(rows):
            y = c.y + 30 + i * 21
            if i == k:
                s.rect(Box(c.x + 8, y - 3, 280, 20), o.NAVY)
            col = o.WHITE if i == k else o.BLACK if i < k else (170, 170, 170)
            s.text(c.x + 18, y, f"{i + 1}", "ui", col)
            s.text(c.x + 56, y, f"{q['I1_A']:.2f}", "ui", col)
            s.text(c.x + 112, y, f"{q['cos_meter']:.2f}", "ui", col)
            if i <= k:
                s.sunken(Box(c.x + 164, y, 108, 14))
                s.rect(Box(c.x + 166, y + 2, round(104 * q["cos_meter"]), 10), o.TEAL if q["cos_meter"] > .7 else o.RED)
        if k >= 9:
            s.lines(c.x + 14, c.y + 268, ["Row 10: the report has the numbers of", "row 11 here. The photo has the right ones."], "ui", o.RED, 15)
        out.append(s.gotowa())
    return out, [1100] * 9 + [2600, 2200]


def charts() -> None:
    from wykres import GOLD, GRAY, NAVY, PURPLE, RED, TEAL, okno, plt

    # photos in windows
    okno(PHOTOS / "board.jpg", ASSETS / "board.webp", "compensation board, 16 October 2024", "camera_photo", szer=960,
         status=["four digital meters, the regulator, two wattmeters"])
    okno(PHOTOS / "rcd_sheet.jpg", ASSETS / "rcd_sheet.webp", "our sheet from the lab, March 2025", "notepad", szer=1340,
         status=["devices, trip currents in mA, times in s at 1, 2 and 5 times the rated residual current"])

    # trip curve
    b16 = Breaker.parse("B16")
    i = np.concatenate([np.geomspace(16.5, 47.99, 300), np.geomspace(48, 79.99, 200), np.geomspace(80, 400, 50)])
    slow = np.array([min(b16.slowest(q), 1e4) for q in i])
    fast = np.array([min(b16.fastest(q), 1e4) for q in i])
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.fill_between(i, fast, slow, color="#cfe0ef", label="allowed for a B16")
    ax.plot(i, slow, color=NAVY)
    ax.plot(i, fast, color=NAVY, lw=1)
    ax.axhline(ALLOWED, color=RED, lw=1.6)
    ax.text(395, ALLOWED * 1.12, "0.4 s, limit for a socket circuit", color=RED, ha="right", fontsize=9)
    ax.axhline(RCD_TIME, color=PURPLE, lw=1.6, ls="--")
    ax.text(395, RCD_TIME * 1.12, "22 ms, residual current device, measured", color=PURPLE, ha="right", fontsize=9)
    for name, color, words in (("reel", RED, "reel\n{:.1f} A"), ("socket", TEAL, "last socket\n{:.0f} A")):
        q, end = FAULTS[name].current, FAULTS[name].breaker_opens()
        ax.axvline(q, color=color, lw=1.6, ls=":")
        ax.plot([q], [end], "o", ms=9, color=color, zorder=5)
        ax.annotate(f"{end:.0f} s" if end > 1 else f"{1000 * end:.0f} ms", (q, end), (9, 4), textcoords="offset points",
                    color=color, fontweight="bold", fontsize=11)
        ax.text(q * 1.03, 1500, words.format(q), color=color, fontweight="bold", va="center")
    ax.set(xscale="log", yscale="log", xlim=(16, 400), ylim=(0.004, 4000), xlabel="fault current, A", ylabel="time until the breaker opens, s")
    ax.set_xticks([16, 20, 30, 48, 80, 150, 300], ["16", "20", "30", "48", "80", "150", "300"])
    ax.set_yticks([.01, .1, 1, 10, 100, 1000], ["0.01", "0.1", "1", "10", "100", "1000"])
    ax.minorticks_off()
    ax.legend(loc="lower left", fontsize=9)
    okno(fig, ASSETS / "trip_curve.png", "B16.crv", "scope", status=["between 48 and 80 A both answers are allowed", "limits of the standard from memory"])

    # circuits
    checks = HOUSE.checks()
    old = HOUSE.data["report_drop"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.2, 4.3), width_ratios=[1.15, 1], sharey=True)
    y = np.arange(len(checks))
    a.barh(y, [c["fault_A"] for c in checks], color=TEAL, height=.6)
    a.scatter([c["needed_A"] for c in checks], y, marker="|", s=260, color=RED, lw=3, zorder=3, label="needed to open the breaker at once")
    for i, c in enumerate(checks):
        a.text(c["fault_A"] - 5, i, f"{c['fault_A']:.0f}", va="center", ha="right", color="white", fontweight="bold", fontsize=9)
    a.scatter([321], [7], marker="x", s=70, color=NAVY, lw=2.5, zorder=3, label="printed in the report of 2025")
    a.set_yticks(y, [f"{c['name']}, {d['length']} m" for c, d in zip(checks, HOUSE.circuits, strict=True)])
    a.invert_yaxis()
    a.set_xlim(0, 350)
    a.set_xlabel("fault current at the end of the circuit, A")
    a.legend(loc="lower center", bbox_to_anchor=(.35, 1.0), fontsize=9)
    b.barh(y - .19, [old[c["nr"]] for c in checks], color=GOLD, height=.36, label="report of 2025, one wire")
    b.barh(y + .19, [c["drop_percent"] for c in checks], color=NAVY, height=.36, label="both wires")
    b.axvline(4, color=RED, lw=2)
    b.text(3.95, 10.2, "limit 4 %", color=RED, ha="right", fontsize=9)
    b.set_xlabel("voltage drop, %")
    b.legend(loc="lower center", bbox_to_anchor=(.5, 1.0), fontsize=9)
    okno(fig, ASSETS / "circuits.png", "circuits.csv", "house", status=["11 circuits, all of them pass", "wires at 70 degrees and 0.9 of the voltage for the fault, 20 degrees for the drop"])

    # power factor
    rows = [powers(r) | r for r in read(DATA / "compensation_constant_load.csv")]
    x = [r["I3_A"] for r in rows]
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.2, 3.7))
    a.plot(x, [r["cos_meter"] for r in rows], "o-", color=NAVY, label="display of the regulator")
    a.plot(x, [r["P_over_S"] for r in rows], "s-", color=RED, label="P / S from wattmeter and ammeter")
    a.set(xlabel="current of the capacitors, A", ylim=(0, 1.08), title="power factor")
    a.annotate("0.99", (x[5], .99), (x[5] - .25, .86), color=NAVY, fontweight="bold")
    a.annotate("0.35", (x[5], .35), (x[5] - .25, .41), color=RED, fontweight="bold")
    a.legend(loc="upper left", fontsize=9)
    b.plot(x, [r["I1_A"] for r in rows], "s-", color=RED, label="measured")
    b.plot(x, [r["I1_expected_A"] for r in rows], "o--", color=TEAL, label="expected from P and Q")
    b.set(xlabel="current of the capacitors, A", ylim=(0, 4.2), title="current from the grid, A")
    b.legend(loc="lower left", fontsize=9)
    okno(fig, ASSETS / "power_factor.png", "compensation.csv", "chart", status=["constant load, six capacitor steps", "measured 16 October 2024"])

    # residual current devices
    dev = evaluate(DATA)
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    for i, d in enumerate(dev):
        for j, m in enumerate((1, 2, 5)):
            lo, hi = LIMITS[d["delay"]][m]
            px = i + (j - 1) * .27
            t = d["times_ms"][m]
            bad = not lo <= t <= hi
            ax.bar(px, hi - max(lo, 10), .22, max(lo, 10), color="#dfeedd", edgecolor="#8fbf8a", lw=.8)
            ax.plot([px - .1, px + .1], [t, t], color=RED if bad else NAVY, lw=4)
            ax.text(px, t * 1.09, f"{t:.0f}", ha="center", fontsize=9, color=RED if bad else NAVY, fontweight="bold")
            ax.text(px, 10.6, f"{m}x", ha="center", fontsize=8, color=GRAY)
    ax.set_yscale("log")
    ax.set(ylim=(10, 700), ylabel="time until it opens, ms")
    ax.set_yticks([10, 20, 50, 100, 200, 500], ["10", "20", "50", "100", "200", "500"])
    ax.set_xticks(range(6), [f"{d['nr']}: {d['type']}\n{d['rated_mA']:.0f} mA" for d in dev])
    ax.grid(axis="x", visible=False)
    okno(fig, ASSETS / "rcd.png", "rcd_times.csv", "scope", status=["green: allowed by the standard, from memory", "1, 2 and 5 times the rated residual current, means of three measurements"])


FILMS = {"banner": (banner_frames, 84), "fault": (fault_frames, 84), "lab": (lab_frames, 84)}


def mp4(frames, ms, path: Path) -> None:
    """H.264 without sound at 20 frames per second, every picture as long as in the film."""
    h, w = frames[0].shape[:2]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "20", "-i", "-", "-an",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-threads", "2", "-movflags", "+faststart", "-map_metadata", "-1", str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f, m in zip(frames, ms, strict=True):
        for _ in range(max(1, round(m / 50))):
            p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def main(argv: list[str]) -> None:
    what = argv[0] if argv else "charts"
    if what == "charts":
        charts()
    elif what == "mp4":
        out = Path(argv[1])
        out.mkdir(parents=True, exist_ok=True)
        for name in ("fault", "lab"):
            mp4(*FILMS[name][0](), out / f"installkit_{name}.mp4")
    else:
        make, quality = FILMS[what]
        frames, ms = make(int(argv[1])) if len(argv) > 1 else make()
        size = zapisz(frames, ASSETS / f"{what}.webp", ms, quality)
        print(what, len(frames), "frames,", round(sum(ms) / 1000, 1), "s,", round(size / 1e6, 2), "MB")


if __name__ == "__main__":
    main(sys.argv[1:])
