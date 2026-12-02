"""
merge_takes.py
Combines three takes of the same dance, recorded with the 3 VIVE trackers in different places, into one CSV
that import_trackers_to_blender.py reads like a full take:
  bawah  = waist + both ankles   -> legs and hips (this take's timeline is kept)
  atas   = waist + both wrists   -> hands (written as left_controller / right_controller)
  kepala = waist + head front/back -> head (written as hmd: midpoint of the two, front tracker's rotation)

HOW IT LINES THE TAKES UP
- The waist tracker is in every take. In each take the waist shows: walk back (> 0.8 m) -> still -> dance
  -> walk forward. The dance is the movement between those two walks.
- Time: atas and kepala are stretched onto bawah's dance, then fine-tuned with dynamic time warping on the
  waist (height, speed, turning), limited to +-1 s.
- Space: hands and head are taken relative to the waist and the body's facing in their own take, and put back
  the same way relative to bawah's waist. The facing comes from the tracker pair while standing still before
  the dance (ankles or wrists: left->right line; head: back->front line), so the waist tracker turning on its
  belt between takes doesn't matter.
- Left/right check: the "right" tracker must be on the body's right (head: in front) in 95% of the still
  frames, judged against the walk-back direction (the dancer steps backwards, facing forwards).

HOW TO USE
  py merge_takes.py <bawah.csv> <atas.csv> <kepala.csv> <out_name>   -> recordings/<out_name>.csv + report
  py merge_takes.py --selftest                                         -> checks the alignment maths
Plain Python, no Blender needed.
"""

import bisect
import csv
import math
import os
import statistics as st
import sys

# ============================== SETTINGS ==============================
WAIST = "67-BH3N01032"
RIGHT = "67-BH3N00986"     # right ankle / right wrist / FRONT of the head (30 Nov 2026 takes)
LEFT = "67-BH3N00213"      # left ankle / left wrist / BACK of the head
FEATURE_HZ = 20            # samples per second used for the time warping
BAND_S = 1.0               # largest time correction allowed, seconds
PAD_S = 2.0                # seconds of still standing kept around the dance when warping
MOVE_MPS = 0.15            # waist faster than this (per 0.5 s) counts as moving
WALK_M = 0.8               # a movement with more net travel than this is a walk, not dancing
# =====================================================================

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------- small vector / quaternion helpers (positions in SteamVR axes: y up) ----------
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def ang(v): return math.atan2(v[0], v[2])                 # heading of a vector in the floor plane
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi


def rot_y(phi, v):
    """Turn v about the vertical by phi (adds phi to ang(v)); same turn as qyaw(phi)."""
    c, s = math.cos(phi), math.sin(phi)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


def qyaw(phi): return (math.cos(phi / 2), 0.0, math.sin(phi / 2), 0.0)


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz, aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw)


def qrot(q, v):
    w, x, y, z = q
    return qmul(qmul(q, (0.0, *v)), (w, -x, -y, -z))[1:]


def qslerp(a, b, u):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        q = tuple(x + u * (y - x) for x, y in zip(a, b))
    else:
        th = math.acos(d)
        s = math.sin(th)
        q = tuple((math.sin((1 - u) * th) * x + math.sin(u * th) * y) / s for x, y in zip(a, b))
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def circ_mean(angles):
    return math.atan2(sum(math.sin(a) for a in angles), sum(math.cos(a) for a in angles))


# ---------- reading ----------
def load(path):
    """Return ({serial: (times, positions, quaternions)} for usable rows, all raw rows, column names)."""
    tracks, raw = {}, []
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        header = rd.fieldnames
        for r in rd:
            if not r["serial"].startswith("67-"):
                continue                                  # drops the no-headset 'Null' HMD
            raw.append(r)
            if r["valid"] != "1" or r.get("glitch", "0") == "1":
                continue
            ts, ps, qs = tracks.setdefault(r["serial"], ([], [], []))
            t = float(r["time_s"])
            if ts and t <= ts[-1]:
                continue
            ts.append(t)
            ps.append((float(r["x_m"]), float(r["y_m"]), float(r["z_m"])))
            qs.append((float(r["qw"]), float(r["qx"]), float(r["qy"]), float(r["qz"])))
    return tracks, raw, header


def at(tr, t, clamp=False):
    """Position and rotation of a track at time t (linear / slerp); None outside the track unless clamp."""
    ts = tr[0]
    if t < ts[0] or t > ts[-1]:
        if not clamp:
            return None
        t = min(max(t, ts[0]), ts[-1])
    i = bisect.bisect_right(ts, t) - 1
    if i >= len(ts) - 1:
        return tr[1][-1], tr[2][-1]
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    p = tuple(a + u * (b - a) for a, b in zip(tr[1][i], tr[1][i + 1]))
    return p, qslerp(tr[2][i], tr[2][i + 1], u)


def frange(a, b, hz=FEATURE_HZ):
    return [a + k / hz for k in range(int((b - a) * hz) + 1)]


# ---------- one take: dance, facing, left/right ----------
def find_phases(waist):
    """Walk back -> still -> dance -> walk forward, from the waist alone."""
    bins = {}
    for t, p in zip(waist[0], waist[1]):
        bins.setdefault(int(t * 2), []).append((p[0], p[2]))
    moving = [k / 2 for k in sorted(bins)
              if sum(math.dist(a, b) for a, b in zip(bins[k], bins[k][1:])) / 0.5 > MOVE_MPS]
    runs = []
    for t in moving:
        if runs and t - runs[-1][1] <= 1.0:
            runs[-1][1] = t
        else:
            runs.append([t, t])
    runs = [(a, b + 0.5, (bins[int(b * 2)][-1][0] - bins[int(a * 2)][0][0],
                          bins[int(b * 2)][-1][1] - bins[int(a * 2)][0][1])) for a, b in runs]
    walks = [r for r in runs if math.hypot(*r[2]) > WALK_M]
    if len(walks) < 2:
        raise SystemExit(f"Expected a walk back and a walk forward in the waist, found {len(walks)} walk(s).")
    dance = [r for r in runs if walks[0][1] <= r[0] and r[1] <= walks[-1][0] and r[1] - r[0] >= 5.0]
    if not dance:
        raise SystemExit("No dancing found between the walk back and the walk forward.")
    start, end = dance[0][0], dance[-1][1]
    wait = (max(walks[0][1] + 1.0, start - 6.0), start - 0.5)
    if wait[1] - wait[0] < 2.0:
        raise SystemExit(f"Less than 2 s of standing still before the dance ({wait}).")
    return {"start": start, "end": end, "wait": wait, "walk_back": walks[0][2]}


def make_take(tracks, kind, name):
    """kind 'lr': RIGHT/LEFT are a left-right pair; 'fb': RIGHT is in front, LEFT behind (head)."""
    for s in (WAIST, RIGHT, LEFT):
        if s not in tracks:
            raise SystemExit(f"{name}: tracker {s} not in the file. Found: {list(tracks)}")
    take = {"name": name, "tr": tracks, **find_phases(tracks[WAIST])}
    times = frange(*take["wait"], hz=10)
    # facing from the tracker pair, frame by frame
    fwd = []
    for t in times:
        d = sub(at(tracks[RIGHT], t, True)[0], at(tracks[LEFT], t, True)[0])
        fwd.append(ang((d[2], 0, -d[0])) if kind == "lr" else ang(d))   # forward = up x (left->right)
    facing = circ_mean(fwd)
    walk_fwd = ang((-take["walk_back"][0], 0, -take["walk_back"][1]))
    take["lr_ok"] = sum(math.cos(f - walk_fwd) > 0 for f in fwd) / len(fwd)
    take["facing_vs_walk"] = math.degrees(wrap(facing - walk_fwd))
    # the waist tracker's flattest axis gives its heading; offset turns that into the body's facing
    q_mid = at(tracks[WAIST], sum(take["wait"]) / 2, True)[1]
    take["axis"] = min(((1, 0, 0), (0, 1, 0), (0, 0, 1)), key=lambda e: abs(qrot(q_mid, e)[1]))
    head = circ_mean([ang(qrot(at(tracks[WAIST], t, True)[1], take["axis"])) for t in times])
    take["offset"] = wrap(facing - head)
    return take


def body_yaw(take, q):
    return ang(qrot(q, take["axis"])) + take["offset"]


# ---------- time alignment ----------
def features(take, grid):
    w = take["tr"][WAIST]
    out = []
    for t in grid:
        p0, q0 = at(w, t - 0.05, True)
        p1, q1 = at(w, t + 0.05, True)
        out.append([at(w, t, True)[0][1],
                    math.hypot(p1[0] - p0[0], p1[2] - p0[2]) / 0.1,
                    wrap(body_yaw(take, q1) - body_yaw(take, q0)) / 0.1])
    for k, weight in enumerate((1.0, 1.0, 0.5)):          # standardise each feature in this take
        col = [f[k] for f in out]
        m, sd = st.fmean(col), st.pstdev(col) or 1.0
        for f in out:
            f[k] = weight * (f[k] - m) / sd
    return out


def time_map(ref, src):
    """Return (ref grid times, matching src times, straight-stretch src times) for the padded dance."""
    rs, re, qs, qe = ref["start"], ref["end"], src["start"], src["end"]
    k = (qe - qs) / (re - rs)
    diag = lambda t: qs + (t - rs) * k
    rgrid = frange(rs - PAD_S, re + PAD_S)
    qgrid = frange(diag(rgrid[0]) - BAND_S, diag(rgrid[-1]) + BAND_S)
    fr, fq = features(ref, rgrid), features(src, qgrid)
    m = len(qgrid)
    lo = [max(0, math.ceil((diag(t) - BAND_S - qgrid[0]) * FEATURE_HZ)) for t in rgrid]
    hi = [min(m - 1, math.floor((diag(t) + BAND_S - qgrid[0]) * FEATURE_HZ)) for t in rgrid]
    inf = float("inf")
    D, back = [], []
    for i in range(len(rgrid)):
        row, brow = [], []
        for j in range(lo[i], hi[i] + 1):
            c = sum((a - b) ** 2 for a, b in zip(fr[i], fq[j]))
            if i == 0:
                row.append(c); brow.append(None); continue    # open start
            cands = []
            for di, dj in ((1, 1), (1, 0), (0, 1)):
                pi, pj = i - di, j - dj
                if di == 0:
                    if j - 1 >= lo[i]:
                        cands.append((row[j - 1 - lo[i]], (pi, pj)))
                elif lo[pi] <= pj <= hi[pi]:
                    cands.append((D[pi][pj - lo[pi]], (pi, pj)))
            best = min(cands, default=(inf, None))
            row.append(c + best[0]); brow.append(best[1])
        D.append(row); back.append(brow)
    last = len(rgrid) - 1
    j = lo[last] + min(range(len(D[last])), key=lambda x: D[last][x])   # open end
    matched = {}
    node = (last, j)
    while node is not None:
        i, j = node
        matched.setdefault(i, []).append(qgrid[j])
        node = back[i][j - lo[i]]
    raw = [st.fmean(matched[i]) for i in range(len(rgrid))]
    h = FEATURE_HZ // 2                                    # 1 s moving average, then strictly increasing
    tmap = [st.fmean(raw[max(0, i - h):i + h + 1]) for i in range(len(raw))]
    for i in range(1, len(tmap)):
        tmap[i] = max(tmap[i], tmap[i - 1] + 1e-4)
    return rgrid, tmap, [diag(t) for t in rgrid]


def map_fn(rgrid, tmap):
    def f(t):
        if t <= rgrid[0]:
            return t + tmap[0] - rgrid[0]
        if t >= rgrid[-1]:
            return t + tmap[-1] - rgrid[-1]
        i = bisect.bisect_right(rgrid, t) - 1
        u = (t - rgrid[i]) / (rgrid[i + 1] - rgrid[i])
        return tmap[i] + u * (tmap[i + 1] - tmap[i])
    return f


# ---------- moving trackers between takes ----------
def transfer(ref, src, serial, t, tq):
    """Pose of src's tracker at src time tq, placed relative to ref's waist and facing at ref time t."""
    o, ws, wr = at(src["tr"][serial], tq), at(src["tr"][WAIST], tq), at(ref["tr"][WAIST], t)
    if None in (o, ws, wr):
        return None
    phi = body_yaw(ref, wr[1]) - body_yaw(src, ws[1])
    return add(wr[0], rot_y(phi, sub(o[0], ws[0]))), qmul(qyaw(phi), o[1])


def corr(a, b):
    ma, mb = st.fmean(a), st.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def quality(ref, src, f_map, f_diag):
    """Waist height correlation (straight stretch vs warped) and median waist-path difference, in the dance."""
    grid = frange(ref["start"], ref["end"], 10)
    w_r, w_s = ref["tr"][WAIST], src["tr"][WAIST]
    hr = [at(w_r, t, True)[0][1] for t in grid]
    c_before = corr(hr, [at(w_s, f_diag(t), True)[0][1] for t in grid])
    c_after = corr(hr, [at(w_s, f_map(t), True)[0][1] for t in grid])
    p0r, q0r = at(w_r, ref["start"], True)
    p0s, q0s = at(w_s, f_map(ref["start"]), True)
    yr, ys = body_yaw(ref, q0r), body_yaw(src, q0s)
    d = []
    for t in grid:
        a = rot_y(-yr, sub(at(w_r, t, True)[0], p0r))
        b = rot_y(-ys, sub(at(w_s, f_map(t), True)[0], p0s))
        d.append(math.hypot(a[0] - b[0], a[2] - b[2]))
    return c_before, c_after, st.median(d)


# ---------- main ----------
def report_take(t):
    print(f"  {t['name']:<7} dance {t['start']:6.1f}-{t['end']:6.1f} s ({t['end'] - t['start']:4.1f} s) | "
          f"standing still {t['wait'][0]:.1f}-{t['wait'][1]:.1f} s | left/right check {100 * t['lr_ok']:5.1f}% "
          f"| facing vs walk-back direction {t['facing_vs_walk']:+.0f} deg")


def merge(paths, out_path):
    (tb, raw_b, header), (ta, _, _), (tk, _, _) = (load(p) for p in paths)
    bawah, atas, kepala = make_take(tb, "lr", "bawah"), make_take(ta, "lr", "atas"), make_take(tk, "fb", "kepala")
    print("\nTAKES")
    for t in (bawah, atas, kepala):
        report_take(t)
    bad = [t["name"] for t in (bawah, atas, kepala) if t["lr_ok"] < 0.95]
    if bad:
        raise SystemExit(f"Left/right (or head front/back) check failed in: {bad}. Check RIGHT/LEFT at the top.")

    maps = {}
    print("\nTIME ALIGNMENT onto bawah")
    for src in (atas, kepala):
        rgrid, tmap, diag = time_map(bawah, src)
        maps[src["name"]] = f = map_fn(rgrid, tmap)
        shift = [m - d for m, d in zip(tmap, diag)]
        cb, ca, path = quality(bawah, src, f, map_fn(rgrid, diag))
        print(f"  {src['name']:<7} start offset {src['start'] - bawah['start']:+6.2f} s, stretch "
              f"{(src['end'] - src['start']) / (bawah['end'] - bawah['start']):.3f}, warp {min(shift):+.2f} to "
              f"{max(shift):+.2f} s | waist height correlation {cb:.2f} -> {ca:.2f} | "
              f"waist path differs by median {100 * path:.0f} cm")

    roles = [(atas, LEFT, "MERGED_WRIST_L", "left_controller"), (atas, RIGHT, "MERGED_WRIST_R", "right_controller")]
    frames = {}
    for r in raw_b:
        frames.setdefault(int(r["frame"]), []).append(r)
    missing = {"head": 0, "left_controller": 0, "right_controller": 0}
    with open(out_path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=header)
        wr.writeheader()
        for fr in sorted(frames):
            rows = frames[fr]
            for r in rows:
                wr.writerow(r)
            t = float(rows[0]["time_s"])
            new = []
            for src, serial, name, role in roles:
                new.append((name, role, transfer(bawah, src, serial, t, maps["atas"](t))))
            tq = maps["kepala"](t)
            front, back = transfer(bawah, kepala, RIGHT, t, tq), transfer(bawah, kepala, LEFT, t, tq)
            head = None if None in (front, back) else (tuple((a + b) / 2 for a, b in zip(front[0], back[0])), front[1])
            new.append(("MERGED_HEAD", "hmd", head))
            for name, role, pose in new:
                ok = pose is not None
                if not ok:
                    missing["head" if role == "hmd" else role] += 1
                p, q = pose if ok else ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))
                wr.writerow({**{k: "" for k in header}, "time_s": rows[0]["time_s"], "frame": fr,
                             "segment": rows[0]["segment"], "serial": name, "connected": 1, "valid": int(ok),
                             "status": "OK" if ok else "NO_DATA",
                             "x_m": f"{p[0]:.5f}", "y_m": f"{p[1]:.5f}", "z_m": f"{p[2]:.5f}",
                             "qw": f"{q[0]:.6f}", "qx": f"{q[1]:.6f}", "qy": f"{q[2]:.6f}", "qz": f"{q[3]:.6f}",
                             "vx_mps": 0, "vy_mps": 0, "vz_mps": 0, "speed_mps": 0,
                             "role": role, "system": "vive", "glitch": 0})
    a, b = bawah["wait"][1] - 2.0, bawah["wait"][1]
    print(f"\nFrames with no data (outside the other take's recording): {missing}")
    print(f"Saved: {out_path}")
    print(f"For import_trackers_to_blender.py: CALIBRATE_WINDOW_S = ({a:.1f}, {b:.1f})  "
          f"(last 2 s standing still before the dance, in bawah)")


def selftest():
    path = os.path.join(HERE, "recordings", "mocap_20261130_153839 [ragam 1 bawah].csv")
    tracks = load(path)[0]
    ref = make_take(tracks, "lr", "ref")
    phi, shift, k0, k1 = math.radians(30), (1.0, 0.0, 0.5), 0.7, 1.02    # known turn, shift, delay, slow-down
    fake = {s: ([k0 + k1 * t for t in ts], [add(rot_y(phi, p), shift) for p in ps], [qmul(qyaw(phi), q) for q in qs])
            for s, (ts, ps, qs) in tracks.items()}
    src = make_take(fake, "lr", "fake")
    rgrid, tmap, _ = time_map(ref, src)
    err = sorted(abs(m - (k0 + k1 * t)) for t, m in zip(rgrid, tmap) if ref["start"] <= t <= ref["end"])
    facing_err = math.degrees(abs(wrap(src["offset"] - ref["offset"])))
    src["offset"] = ref["offset"]          # take the facing estimate out, to test the moving maths exactly
    # true time map here: outside the dance the real map runs at normal speed, the fake is slowed everywhere
    pos = sorted(math.dist(transfer(ref, src, RIGHT, t, k0 + k1 * t)[0], at(tracks[RIGHT], t)[0])
                 for t in frange(ref["start"], ref["end"], hz=10))
    print(f"time map error: median {1000 * st.median(err):.1f} ms, 95% {1000 * err[int(0.95 * len(err))]:.1f} ms")
    print(f"facing estimate differs by {facing_err:.2f} deg between identical takes")
    print(f"moved-back tracker position error while dancing: median {1000 * st.median(pos):.2f} mm")
    assert st.median(err) < 0.03 and err[int(0.95 * len(err))] < 0.06, "time map off"
    assert facing_err < 2.0, "facing estimate unstable"
    assert st.median(pos) < 0.001, "moving a tracker between takes doesn't return it to the same place"
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 5:
        merge(sys.argv[1:4], os.path.join(HERE, "recordings", sys.argv[4] + ".csv"))
    else:
        print(__doc__)
