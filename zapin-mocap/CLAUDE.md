# Zapin Padang Sari VR: motion capture pipeline

Context file for Claude Code. Started from a Claude chat (19 Oct to 2 Nov 2026) about setting up VIVE
Ultimate Trackers, testing them, and getting the motion into Blender. Brought up to date with the November
scripts and recordings. Last updated 7 Dec 2026 (arm fix on the desktop).

Companion file: `QUEST_ON_ZENBOOK.md` has the details of the Quest 3S setup through ALVR and the controller
tests (11–13 Nov). Where the two files differ, this one is newer.

## How to work with me

- Be critical. Don't just agree with my suggestions; point out problems directly.
- If a request is unclear, ask before building.
- When you suggest something, give the reasons as bullet points.
- Use plain language someone outside the field can follow.
- Prefer tables and short point-form explanations over long paragraphs.
- Cite papers in APA 7th style.
- For research claims, stick to my sources and say when something isn't covered.

## Project

- Final year project (Computer Science, Multimedia Computing, Universiti Malaya): a VR app for
  learning Zapin Padang Sari, a Malay folk dance from Batu Pahat, Johor.
- Target: a standalone app on **Meta Quest 3S** (older notes say Quest 3; this project uses the 3S).
- Motion capture plan: record an expert dancer, put the motion on a 3D avatar in Blender, then use it in the
  VR app. **The trackers are for recording only**; app users won't wear them.
- What records which body part (decided 25 Nov 2026):
  - waist and both ankles: 3 VIVE Ultimate Trackers
  - head: Quest 3S headset, worn by the dancer
  - arms: Quest controllers, held by the dancer. **No elbow trackers**, so elbows are estimated.
  - fingers: not captured
- **Changed for D03 (30 Nov 2026):** Dr Khairi advised trackers only, no Quest. The same 3 trackers recorded
  legs, then wrists, then head in three takes per ragam, merged by `merge_takes.py` (see "Layered takes,
  30 Nov"). Whether this replaces the Quest plan for the real capture isn't recorded.
- From the dance expert (Dr Khairi):
  - Zapin is taught feet first, then hands, then the full ragam. Padang Sari has four ragam.
  - Hands are the hardest part to capture; even his professional motion capture made the hands look stiff.
  - He photographs each movement as a manual reference, because fast gestures get missed on video.
  - Costume: baju Melayu cekak musang with samping and songkok (men), baju kurung (women).

## Hardware

| Item | Details |
|---|---|
| Desktop | Windows 11 (main OS), Ryzen 7 7800X3D, RX 9070 XT 16 GB, 32 GB RAM. The RX 9070 XT is on Meta's supported list for Link. |
| Laptop | ASUS Zenbook A14, Snapdragon X1 (ARM64), Windows 11 on ARM |
| Headset | Meta Quest 3S |
| Trackers | 3 × VIVE Ultimate Tracker + 1 VIVE Wireless Dongle (one dongle takes up to 5 trackers) |

### Which tracker is worn where

**Not fixed. Check it for every take.** The serial on each body part has changed between sessions, and
left/right has never been confirmed by a foot-lift test.

| Take | Waist | Left ankle | Right ankle | How sure |
|---|---|---|---|---|
| 26 Oct (all 3) | …01032 | …00986 or …00213 | the other one | Waist: sure (about 0.7 m higher than the others). Left/right: **unknown** |
| 16 Nov `take_20261116_144038` | …01032 | unknown | unknown | Waist: sure, from height |
| 17 Nov `mocap_20261117_210455` | …00986 | …01032 | …00213 | Waist: sure, from height. Left/right: **likely, not confirmed** |
| 26 Nov `mocap_20261126_141355` | …00213 | …01032 | …00986 | Waist: sure, from height. Left/right: **likely** (…01032 on the headset wearer's left in 99.9% of frames), not confirmed by a foot lift |
| 30 Nov ragam takes (layered) | …01032 | …00213 | …00986 | Same two trackers moved to the wrists (…00213 left) and head (…00986 front, …00213 back). Left/right: **strong** (end march R-L-R, plus `merge_takes.py` check 100% in all 6 takes) |

(Full serials: 67-BH3N01032, 67-BH3N00213, 67-BH3N00986.)

- **October left/right:** two guesses contradict each other. `import_trackers_to_blender.py` says …00986 is
  left; an earlier note here said …00213 is left *if* the waist tracker was worn on the front. No controllers
  were recorded, so this can't be checked against them.
- **17 Nov left/right:** …01032 was on the headset wearer's left in 97.8% of standing frames (median 27 cm
  apart). This uses the estimated Quest–VIVE line-up, so it's strong evidence but not a confirmation.
- **Do the serial numbers change?** Not known. The recordings can't tell "the trackers were swapped" from
  "the numbers moved". A serial normally stays with its device, so a swap is more likely.
- **Planned: stickers on the trackers.** When adding them, also settle the question above:
  1. Run `tracker_positions.py` and lift one tracker at a time. Write the serial that moves on its sticker.
  2. Add the body place too (WAIST, L ANKLE, R ANKLE).
  3. Restart the trackers, VIVE Hub and SteamVR, then repeat step 1. If each sticker still matches, the
     numbers are fixed. Repeat after re-pairing.
  4. Until this is done, do the foot-lift test before every take.

Waist plus both ankles is HTC's recommended placement for three trackers.

## What runs where

| Task | Zenbook (ARM) | Desktop |
|---|---|---|
| VIVE Hub, pairing, room map | ✅ Works | ✅ |
| SteamVR with trackers, no headset (null driver) | ✅ Works | Should work (not tried) |
| Recording trackers with Python (x64 Python) | ✅ 90 Hz, no gaps over 30 ms | Not tried |
| Quest 3S as a SteamVR headset | ✅ **ALVR over USB**, software encoding on, software decoder off | ✅ Meta Horizon Link |
| Quest controllers in SteamVR | ✅ Through ALVR | ✅ Via Link + VIVE Space Calibrator |
| Trackers + headset + controllers in one recording | Done once (17 Nov), with pauses; see test results. Computer not written down, probably this one | Not recorded |
| Meta Horizon Link | ❌ Driver install fails: `Unable to load DLL 'DIFxAPI.dll'` (logs of 23 Oct and 11 Nov in `%LOCALAPPDATA%\Oculus`). Its drivers are x64; Windows on ARM can't emulate drivers, so no workaround | ✅ |
| Steam Link | ❌ Refused to connect | Not tried |
| Virtual Desktop | Not tried (paid; Snapdragon support unconfirmed) | Not tried |
| Mixed Reality Link (Windows desktop inside the headset) | ✅ Virtual monitors only, no PC VR | |
| ADB to the Quest over USB | ✅ Works. Sending a Unity build: not tried | ✅ |

- Main advantage of the Zenbook: it can record the trackers **without the headset**, so the tracker-only
  setup can travel to the dance studio.
- **The two modes need different SteamVR settings:** null driver on for tracker-only, off for the Quest.
- The documented ALVR setup uses a USB cable, which ties the dancer to the laptop. No Wi-Fi test is recorded.

## Zenbook setup (done)

### SteamVR without a headset (null driver)

**Since 30 Nov 2026 the switch lives in the user settings file**, which SteamVR updates don't overwrite.
The old method edited `resources\settings\default.vrsettings`, which updates replace (that's why it was
found reset on 11–12 Nov).

- Null driver: `SteamVR\drivers\null\resources\settings\default.vrsettings` has `"enable": true,` (still on
  as of 30 Nov; check after SteamVR updates).
- **Tracker-only mode:** `C:\Program Files (x86)\Steam\config\steamvr.vrsettings`, in the `"steamvr"`
  section, has these four lines:
  `"requireHmd" : false,` `"forcedDriver" : "null",` `"activateMultipleDrivers" : true,`
  `"pauseCompositorOnStandby" : false,` (the last = "Pause VR when headset is idle" off)
- **Back to Quest mode:** close SteamVR, delete those four lines (or restore
  `steamvr.vrsettings.before_tracker_mode` from the same folder).
- When it works, the status window shows "Standing by" plus the tracker icons.
- "Game already running" when launching means a stuck SteamVR process. Press Stop in Steam, or end every
  `vr*.exe` in Task Manager > Details, or run `scripts\reset_steamvr.ps1`.

### Python on Windows on ARM

- Use **x64 Python** (python.org "Windows installer (64-bit)"), not ARM64. SteamVR's `openvr_api.dll` is
  x64, and ARM64 Python can't load it.
- Check: `py -c "import sysconfig; print(sysconfig.get_platform())"` must print `win-amd64`.
  Don't use `platform.machine()`; it reports the chip, which is always ARM64 here.
- `python` isn't on PATH on this laptop, so use the `py` launcher: `py -m pip install openvr`,
  `py tracker_recorder.py`.

## Tracker setup notes (VIVE Hub)

- **Pairing:** Settings > VIVE Ultimate Tracker > Trackers > Pair new. Turn the tracker on, wait for solid
  blue, then hold power for 2 s (flashing blue = pairing mode). Pair one at a time and label each tracker.
- **Restart:** hold power 5 s to turn off, 1 s to turn on (hold 10 s to force off).
- **Firmware:** Settings > About > VIVE Ultimate Trackers > Update. One tracker at a time, over USB-C.
- **Room map:** turn on only one tracker (the ★ one), then Tracker setup > Create tracking map. Turn the
  others on afterwards and the map copies over. Redo the map whenever the room changes. The map is tied to
  the room; pairing is tied to the dongle.
- **Power frequency:** 50 Hz (Malaysia), under Advanced.
- **LED:** breathing green = syncing map, flashing blue = pairing, blue = connecting, green = connected,
  flashing red = low battery.
- **Environment (HTC's guidance):**
  - bright enough to read a book, with no direct glare
  - no reflective objects (cover studio mirrors)
  - walls and floor not completely blank
  - keep at least 1.5 m from obstacles
  - stay near the spot where the map was scanned
  - clothes must not cover the cameras (watch the baju Melayu sleeves and the samping at the waist)
- **Lost ankle tracker:** hold it at chest height with the cameras facing out until it tracks, then
  lower it slowly back onto the ankle.
- The waist tracker can go on the lower back; HTC says this helps when the dancer bends forward.

## Folder layout

`zapin-mocap/` sits inside the repo `Tarian-Zapin-Padang-Sari-Research/`.

```
Tarian-Zapin-Padang-Sari-Research/
  Blender Files/                   avatar .blend files (Git LFS), moved here from the repo root on 3 Dec 2026
  zapin-mocap/
    CLAUDE.md
    QUEST_ON_ZENBOOK.md            Quest 3S through ALVR, controller tests
    scripts/
      tracker_positions.py           live position readout (quick checks)
      tracker_recorder.py            records trackers to CSV
      controller_recorder.py         records headset, controllers and hands to CSV
      mocap_recorder.py              records everything together to one CSV (use this one)
      reset_steamvr.ps1              clears a stuck SteamVR session
      merge_takes.py                 3 layered takes (legs / hands / head) -> one CSV
      import_trackers_to_blender.py  CSV -> animated markers in Blender
      fit_avatar_to_dancer.py        reshapes BASEmodel to one dancer's body
      attach_trackers_to_avatar.py   markers -> avatar skeleton, optional bake
      recordings/                    November takes
    private/                       git-ignored: dancer measurements and the code-to-name key
    results/                         October test figures, summary CSV, preview GIF
```

- **Paths in the scripts are relative to the open .blend** (`//` = its folder). Since the move, `CSV_PATH` and
  `DANCER_FILE` start with `//../zapin-mocap/`, so they work for any .blend inside `Blender Files/`.
- The October takes (`recordings/take_20261026_*.csv`) were deleted from the working folder on 3 Dec 2026.
  They're still in git: `git checkout 4886e3a -- recordings/` brings them back.

| Recording | Contents |
|---|---|
| `take_20261026_133335`, `_133453`, `_133624` | Trackers only; the October accuracy tests (in git history only, see above) |
| `hand_test_1_20261112_133923` | Headset + controllers, worn |
| `hand_test_1_20261113_122053` | Headset on a stand; unusable after about 10 s |
| `take_20261116_144038` | Trackers only, 55 s; not analysed beyond the waist check and loss rate |
| `mocap_20261117_210347` | 8 s, no controllers, all trackers at the same low height; not a dance take |
| `mocap_20261117_210455` | Trackers + headset + controllers, 123.5 s |
| `mocap_20261126_141355` | Trackers + headset + controllers, 142.7 s, dancer D01 (see "Combined take, 26 Nov") |
| `mocap_20261129_*` | Wireless Quest takes, dancer D02 (recorded and animated on the other computer; not reviewed here) |
| `mocap_20261130_153523` | 38 s trackers-only test before the ragam takes |
| `mocap_20261130_* [ragam 1/2 bawah/atas/kepala]` | **Layered takes**, dancer D03, trackers only (see "Layered takes, 30 Nov") |
| `merged_ragam1_20261130`, `merged_ragam2_20261130` | Output of `merge_takes.py`: one CSV per ragam with legs, hands and head |

| Blender files | Skeleton (opened read-only in Blender 5.2 on 25 Nov) |
|---|---|
| `BASEmodel.blend` | Plain skeleton called `Armature`; its bone names are the script's current settings. **4.83 m tall as saved.** The mocap files (`BASEmodel_take2_dance`, `BASEmodel_mocap_20261117_210455*`) have it scaled to about 1.70 m |
| `BASEmodel_D01.blend` | BASEmodel reshaped to dancer D01 by `fit_avatar_to_dancer.py` (27 Nov): 1.78 m, at the origin, scale applied, Mirror modifier applied. Start every D01 take from this file |
| `BASEmodel_mocap_20261126_141355.blend` | D01 avatar dancing the 26 Nov take, live constraints (re-run the attach script here to tweak) |
| `BASEmodel_mocap_20261126_141355_baked.blend` | Same, baked to keyframes, constraints removed: the one to export as FBX |
| `BASEmodel_D02est.blend` | BASEmodel fitted to **estimated** D02 lengths (D02 wasn't measured) |
| `BASEmodel_mocap_20261129_223806.blend` | D02's 29 Nov wireless take, made on the desktop; not reviewed in this file |
| `BASEmodel_D03_tape.blend` | First D03 fit, with the tape's leg values. Knees too low; kept only for comparison |
| `BASEmodel_D03.blend` | D03 fit with estimated legs (see "Layered takes, 30 Nov"). Start every D03 take from this file |
| `BASEmodel_mocap_merged_ragam1_20261130.blend` | D03 avatar (shorter arms) dancing merged ragam 1 (7 Dec arm fix), live constraints, **not baked yet** |
| `BASEmodel_D03_longarms.blend`, `BASEmodel_mocap_merged_ragam1_20261130_longarms.blend` | The 3 Dec versions, before the arm fix. Kept for comparison |

- All files are in `Blender Files/`. The desktop has **Blender 5.1.1**: it opens the 5.2-saved files with a
  "newer binary" warning, so work on copies. The D02 and D03 files were saved by 5.1.1.
- Making a mocap file: copy `BASEmodel_<code>.blend` to `BASEmodel_mocap_<take>.blend`, open it, run the
  import, then the attach. Bake into a separate `_baked` copy.

The old `AVATAR*.blend` files (skeleton `metarig`) were deleted on 26 Nov 2026. They are still in git history
(commit 4df5bb2). Their bone names are still in a comment in `attach_trackers_to_avatar.py` (line 66).

**Attach target: `BASEmodel`, reshaped per dancer** (`BASEmodel_D01.blend` for D01, `BASEmodel_D03.blend` for D03). The original's proportions
at 1.70 m:

| Bone | BASEmodel at 1.70 m |
|---|---|
| Thigh (`upperleg`) | 32 cm |
| Shin (`lowerleg`) | 43 cm |
| Upper arm (`upperarm`) | 33 cm |
| Forearm (`lowerarm`) | 17 cm |
| Hand (`hand`) | 4 cm |

- BASEmodel's shin is longer than its thigh, and its forearm is half its upper arm. Real bodies are usually the
  other way round for the legs. `fit_avatar_to_dancer.py` fixes this per dancer.
- BASEmodel quirks the scripts now handle: its own IK on both shins (the attach script switches it off), and
  its IK handle bones `hellikk.L/R` deform 77 foot vertices each (the attach script stops them deforming;
  otherwise the feet tear when they move).
- **Scale by limb, not by total height.** Evidence: the deleted AVATAR was also 1.70 m, but its legs were 14 cm
  longer (thigh 48 cm, shin 41 cm).

## Scripts

### tracker_positions.py

Prints each tracker's position about 10 times a second, plus how far it has moved since the script
started. Use it for quick checks, like lifting the left foot to find out which ankle tracker is left.

### mocap_recorder.py (use this for full takes)

- Run: `py mocap_recorder.py <take_name> [--hz 90] [--seconds N] [--no-hands]`. It lists the devices, then
  waits: **Space** starts recording (added 26 Nov 2026; `time_s` and `--seconds` count from that press). Same M
  and Ctrl+C keys as `tracker_recorder.py` after that.
- Records the headset, controllers, bare hands (when the controllers are put down) and VIVE trackers with
  shared timestamps.
- Same CSV columns as `tracker_recorder.py`, plus `role, system, glitch`.
- `glitch` = 1 when a jump implies more than 6 m/s. A Quest position that hasn't changed for 0.25 s counts as
  frozen in the summary, but isn't marked in the CSV.
- The summary works out speed from positions, counts repeats, and averages the last 2 s of the first and last
  segments for the return error.
- **Known issues:**
  - `TRACKER_PLACES` is fixed to the October placement, so the 17 Nov CSV calls …01032 "waist" although it was
    on an ankle. **Trust the serial, not `role`, for VIVE trackers.**
  - The 6 m/s limit only sees jumps over about 7 cm per sample, so it misses most October-style jolts. Ankle
    speeds reached 4.7–7.3 m/s in October, so it could also flag fast real steps.
- The Quest and VIVE positions are in **different spaces**. The import script lines them up afterwards.

### controller_recorder.py

Quest devices only (headset, controllers, hands). Details are in `QUEST_ON_ZENBOOK.md`.

### tracker_recorder.py

- Run: `py tracker_recorder.py <take_name> [--hz 90]`. Saves `recordings/<take_name>_<date>_<time>.csv`.
- Keys: **M** starts a new segment (0 = standing still, 1 = dancing, 2 = standing still again).
  **Ctrl+C** stops and prints a summary.
- CSV columns: `time_s, frame, segment, serial, connected, valid, status, x_m, y_m, z_m, qw, qx, qy, qz,
  vx_mps, vy_mps, vz_mps, speed_mps`. One row per tracker per frame. Positions are in metres in SteamVR
  axes (Y up); the quaternion is in w, x, y, z order.
- **Known issues (still in this script; `mocap_recorder.py` fixes the speed and start-to-end ones):**
  - `status` stays "OK" during visible glitches, so it can't spot them. Detect glitches from the positions.
    It does report full tracking loss (`OUT_OF_RANGE`, seen on 17 Nov).
  - The velocity columns lag the positions by about 55–65 ms and under-read peaks. The summary's
    "top speed" therefore reads too low: 2.7–4.8 m/s, versus 4.7–7.3 m/s from positions. Compute speed
    from positions.
  - The summary's "start-to-end" uses single samples. Better: the average of the last 2 s of the first
    and last segments.
  - About 1% of frames repeat the previous position (polling timing vs tracker updates), and the next
    frame catches up. Harmless, but drop repeats before analysis.
  - Timestamps are poll times, not tracker sample times.

### import_trackers_to_blender.py

Works in Blender 4.2+. Tested headless in Blender 4.2 LTS and 5.2 LTS on the three October takes. That was
recorded before the Quest import was added.

- **Settings:**
  - `CSV_PATH`: `//../zapin-mocap/scripts/recordings/<take>.csv`, relative to the .blend file, so it works on
    any computer as long as the .blend is in `Blender Files/`. Now set to `merged_ragam1_20261130.csv`
  - `FPS` (60)
  - `HIP_SERIAL`, `ANKLE_SERIALS`
  - `LEFT_ANKLE_SERIAL` / `RIGHT_ANKLE_SERIAL`: set for the 30 Nov ragam takes (waist …01032, left …00213,
    right …00986). Change all four for other takes.
  - `CALIBRATE_WINDOW_S`: seconds where the dancer stands still. `None` = the last 2 s of segment 0. Now
    (33.0, 35.0) for merged ragam 1; ragam 2 needs (22.0, 24.0) (`merge_takes.py` prints these). The 17 Nov
    take needed (33.5, 35.5).
  - `ANKLE_TRACKER_HEIGHT`: per dancer, measured. Now D03's value; D01's and D02's are in the comment
  - `SMOOTH` (5-sample median filter, removes the landing jolts)
- **What it does:**
  - Drops repeated frames, optionally smooths, then resamples to `FPS` (linear for position, slerp for
    rotation).
  - Converts the axes and creates empties: `Tracker_Hip`, plus `Tracker_Ankle_L` / `Tracker_Ankle_R`
    (or `Tracker_Ankle_<serial>` if left/right isn't set).
  - The empties sit under `Mocap_Align`: hidden and fixed. It puts the floor at z = 0, the start spot at
    the origin, and the dancer facing −Y once left/right is known.
  - `Mocap_Align` sits under `Mocap_Root`, which is at the origin; move, rotate or scale it to fit the
    avatar.
  - Takes from `mocap_recorder.py`: also creates `Quest_Head` and `Quest_Hand_L/R` under `Quest_Align`.
    `fit_quest` lines up the Quest and VIVE spaces by matching the headset's path to the waist tracker's path
    while standing. **This is an estimate, not a calibration:** it assumes the head stays above the waist, so
    leaning and bending add error. Median leftover on 17 Nov: 6.4 cm (re-checked 25 Nov outside Blender).
    Fitting each half of the take separately changed the turn by about 4°.
  - Skips rows marked invalid or glitch, then fills the gap with a straight line. Nothing warns you when a gap
    is seconds long (the waist had several on 17 Nov).
  - Adds timeline markers: `calibrate`, and `segment 1`, `segment 2`, … where M was pressed.
  - Importing a new take replaces the previous take's markers.
- **Verified (October takes):** markers match the CSV to about 1 mm, and body distances are preserved.

### merge_takes.py (added 2 Dec 2026)

- Combines the three layered takes of one ragam into one CSV the import script reads like a full take:
  `py merge_takes.py <bawah.csv> <atas.csv> <kepala.csv> <out_name>` → `recordings/<out_name>.csv`.
  Plain Python, no Blender.
- Settings: `WAIST`, `RIGHT` (right ankle/wrist, **front** of head), `LEFT` (left ankle/wrist, back of head).
- How it works:
  - **Finds the dance** from the waist: walk back (> 0.8 m) → still → dance → walk forward.
  - **Time:** *bawah*'s timeline is kept. *atas* and *kepala* are stretched onto it, then fine-tuned by
    dynamic time warping on the waist (height, speed, turning), limited to ±1 s.
  - **Space:** hands and head are taken relative to the waist and the body's facing in their own take, then
    placed the same way on *bawah*'s waist. The facing comes from the tracker pair while standing still before
    the dance, so the waist tracker turning on its belt doesn't matter.
  - **Head:** midpoint of the two head trackers, with the front tracker's rotation.
  - **Output:** *bawah*'s rows unchanged, plus `MERGED_WRIST_L/R` (roles `left/right_controller`) and
    `MERGED_HEAD` (role `hmd`), all with `system = vive`.
- **Left/right check:** the "right" tracker must be on the body's right (head: in front) in 95% of still
  frames, judged against the walk-back direction. Otherwise it stops.
- Prints per take:
  - dance window, offset, stretch, warp range
  - waist height correlation before → after alignment
  - median waist-path difference, a repeatability measure: how differently the dancer travelled
  - the `CALIBRATE_WINDOW_S` to use
- **Self-check:** `py merge_takes.py --selftest` (fake take: shifted 0.7 s, slowed 2%, turned 30°). Result:
  time map within 7 ms median, 16 ms at 95%; the facing estimate is repeatable to 0.01°.
- The import script uses merged head/hands as they are (no `fit_quest` estimate) when their `system` is
  `vive`. It also ignores the `Null…` fake headset that no-headset recordings contain.

### fit_avatar_to_dancer.py (added 27 Nov 2026)

- Reshapes BASEmodel (skeleton **and** mesh) to one dancer. Copy `BASEmodel.blend` to
  `Blender Files/BASEmodel_<code>.blend`, then
  `blender -b "Blender Files/BASEmodel_<code>.blend" --python zapin-mocap/scripts/fit_avatar_to_dancer.py`,
  then save. (Or open the copy and run the script from the Scripting tab.)
- Reads the lengths from `DANCER_FILE` (`//../zapin-mocap/private/<code>_bones.json`, git-ignored; now D03), so
  no measurements are in the tracked script.
- JSON keys, in metres: `height`, `thigh`, `shin`, `upper_arm`, `forearm`, `hand`, `hip_height`,
  `neck_height`. The torso is set from `neck_height − hip_height`. Keys starting with `_` are notes.
- BASEmodel's ankle joint stays about 7.7 cm above the floor, so the knee lands at 7.7 cm + shin. Use this when
  a shin has to be worked out from a knee height.
- Steps:
  1. Scales to the dancer's height, stands the avatar on the floor at the origin, applies the transforms.
  2. Stretches the thighs, shins, upper arms and forearms along their length only, and the torso so hip joint
     to base of neck matches. Scales the hands evenly, with the fingers, to the wrist-to-fingertip length.
  3. Bakes that into the mesh and makes it the new rest pose.
- It applies the mesh's Mirror and Armature modifiers, so it can't be undone in the saved file.
- **Self-check:** prints target vs reached lengths and stops if a limb misses by more than 5 mm.
- Head, neck, feet, shoulder spacing and hip spacing are left as BASEmodel has them.
- **D01 result:** every limb within 1 mm; total height 1.78 m (target 1.79); hip 1.006 m; neck 1.457 m. Renders
  showed no tearing at the joints.
- **D03 result (2 Dec):** self-check passed; hip joint and base of neck within about 1 cm of target. The avatar
  ends **about 3–4 cm taller than the dancer**, because the head keeps BASEmodel's size (about 5% too big
  for D03). Scaling the head in the fit isn't done.

### attach_trackers_to_avatar.py

- **Settings:**
  - `ARMATURE_NAME`
  - `BONES`: hips, plus thigh, shin and foot for each leg, plus chest, head, upper arms, forearms and hands.
    Set for `BASEmodel.blend` now.
  - `SPINE_BONES` (2 for BASEmodel)
  - `FEET`: `"flat"` or `"follow"`
  - `HIP_TILT` (1.0)
  - `HIP_DROP` (0.05 m)
  - `ELBOW_FROM_CONTROLLER`: per dancer, elbow to the controller grip or to the wrist tracker. Now 0.26 (D03
    after the arm fix); D01's and D02's are in the comment
  - `ARM_CALIBRATE_FRAMES` (added 7 Dec): first and last frame of a T-pose with **straight arms** (check the
    video); the forearm direction is learned there. `None` = the old way, from the 15% of frames with the arms
    stretched furthest (D01). Now (280, 400) for merged ragam 1
  - `BAKE`
- Switches off the avatar's own constraints on the bones it drives, and stops their IK handle bones from
  deforming the mesh. It prints what it switched off.
- **Needs:**
  - the import already run, with left/right set
  - the avatar in its rest pose at the origin, on the floor, facing −Y
  - its scale applied, and no other animation on it
- **Helper empties it creates:**
  - `Target_Hips`: follows the hip tracker, lowered by `HIP_DROP`
  - `Target_HipsUpright`: position and heading only
  - `Target_Foot_L/R`: start at the foot bones and follow the ankle trackers
  - `Target_FootFlat_L/R`: the rest tilt plus the tracker's heading
  - `Pole_L/R`: 0.5 m in front of each knee, parented to the upright hips
- **Bone constraints:**
  - Hips: Copy Transforms from `Target_HipsUpright`, plus Copy Rotation from `Target_Hips` with
    influence = `HIP_TILT`.
  - Shins: IK with chain length 2 and an automatic pole angle, targeting `Target_Foot`.
  - Feet: Copy Rotation from `Target_FootFlat` (flat) or `Target_Foot` (follow).
- **Upper body (only when the take has head and hand devices: the Quest, or a merged take's
  `MERGED_HEAD` / `MERGED_WRIST_L/R`):**
  - Spine: IK, so the top of the chest follows the headset. Head: turns with the headset.
  - Arms: the upper arm and forearm *point* the way the dancer's did. The hands don't land exactly on the
    controllers, because the avatar's arms are a different length.
  - Elbows: **estimated**, `ELBOW_FROM_CONTROLLER` back from the controller along the forearm direction.
  - Hands: turn with the controllers; the forearm takes half of the twist. No fingers.
  - Prints checks for the neck, forearm direction and wrist angles.
  - The forearm direction is learned from a straight-arm T-pose (`ARM_CALIBRATE_FRAMES`), or else from frames
    where the arm is stretched, assuming a straight wrist. Wrist trackers on the back of the hand (D03)
    therefore move the estimated elbow when the wrist bends. With a T-pose, the printed "forearm direction"
    spread is only within the held pose (about 0–1°), so it can't be compared with the old figures.
  - Merged takes: the "headset pitch" check means nothing for a VIVE head tracker (its axes differ). Only
    check that the calibrate value matches the usual value.
- **Output:**
  - Prints the leg over-stretch percentage and the hip-tracker tilt, with advice.
  - `BAKE` uses `nla.bake` with visual keying and clears the constraints. It handles the Blender 4.x vs
    5.x difference in bone selection.
- Works for plain skeletons (built by hand, or from Mixamo). **Not for Rigify control rigs.**
- **Results on a stand-in skeleton (October takes, hips and legs only):**
  - Nothing jumps at the calibrate frame (when `HIP_DROP` is 0).
  - Feet sit on their targets: median 0 mm.
  - Knees bend forward 99.4–99.9% of the time.
  - Flat feet: 0° tilt change. Follow feet: median 10.6° and 95th percentile 46° of tilt.
  - Over-stretched legs: 22–39% of frames without `HIP_DROP`. With 0.05 m: about 4% in takes 1–2 and 11%
    in take 3. With 0.08 m: 1–2% and 5%.

## Coordinates and conventions

- SteamVR/OpenVR: right-handed, +Y up, −Z forward. Blender: +Z up, and characters face −Y.
- Conversion: rotate +90° about X, so (x, y, z) becomes (x, −z, y). For rotations,
  q_blender = qc · q · qc⁻¹, where qc is 90° about X.
- The VIVE tracking map's origin, facing and zero height are arbitrary and change between sessions. Its zero
  height was about 30 cm below the real floor in October, and roughly 0.9–1.0 m above it on 16–17 Nov. The
  import script works the floor out from the ankle trackers, so never hard-code this.

## Test results (26 Oct 2026, Zenbook, 3 takes of about 60 s of semi-fast dancing)

| Take | Ankle …00213 return error | Ankle …00986 return error | Hip return error | Notes |
|---|---|---|---|---|
| 1 (13:33) | 1.4 cm | 1.2 cm | 3.4 cm | No segment marks; first/last 3 s used as the still periods |
| 2 (13:34) | 0.5 cm | 0.8 cm | 3.3 cm | |
| 3 (13:36) | 7.5 cm | 4.7 cm | 4.8 cm | All three shifted the same way. Cause unknown: stood off the mark (not remembered) or the whole map shifted |

- **Return error** = distance between the average position in the last 2 s of the starting still period
  and the last 2 s of the ending still period. The hip also shifts with posture, so the ankles are the
  cleaner measure. Ankle values were confirmed within about 0.2 cm using medians instead of means.
- Recording rate held at about 89.9 samples/s, with no gaps over 30 ms.
- **Jolts:** 3–7 cm jumps lasting 1–3 frames, mostly right after a foot lands. Ankle trackers only; the hip
  had none. Detection method: drop repeated frames, then flag points more than 3 cm off a 9-sample median
  path. Counts depend on the method (3–27 per ankle per take with this one, 0–12 with a 5-sample moving
  average), so treat counts as rough.
- High alternating leg lifts (up to about 0.9 m above standing height) tracked smoothly.
- **Hip tracker tilt vs standing:** median 7–11°, above 17–27° 10% of the time, peaks 38–51°. Probably the
  tracker rocking on its strap rather than the pelvis. Strap it tighter, or try the lower back.
- **Earlier tests (21–23 Oct):**
  - Trackers left still wobbled about 1 mm.
  - A tracker walked about 2 m out and back by hand returned within 0.6–0.7 cm.
  - In one fast-circles test, a tracker lost tracking and didn't return to zero.

## Combined take, 17 Nov 2026 (`mocap_20261117_210455`)

Trackers, headset and controllers together, 123.5 s. Checked from the CSV on 25 Nov. The computer wasn't written
down; probably the Zenbook, as the device names match its ALVR takes.

| Device | Tracked | Lost |
|---|---|---|
| Waist …00986 | 88.3% | 8.5–10.5, 55.7–57.7, 88.0–90.7 and 116.1–123.5 s, plus two short losses between 113.4 and 115.1 s |
| Ankles …01032, …00213 | 100% | – |
| Headset | 100% | – |
| Controllers | about 94% | Only from 113.8 s on |

- **The waist is the weak point.** Its first three losses sit within about 1 s of an M press (7.5, 55.8,
  88.3 s). Possible cause, not confirmed: bending or sitting at the laptop covered its cameras.
- Average rate 86.9 samples/s, with 48 gaps over 30 ms. All gaps over 100 ms are after 112 s (longest 1.2 s).
- **Treat everything after about 112 s as unusable.** The controllers were off by 116 s, with SteamVR
  showing bare hands instead.
- "Tracked" means SteamVR called it valid. It doesn't prove a controller position was measured, not guessed.
- No return-to-start figure and no comparison of the arms with video is recorded for this take.
- 16 Nov, trackers only: …00986, then on an ankle, was tracked 94.4% of the time; the other two 100%. The
  same serial lost tracking in both sessions, so check it (cameras, strap, battery). Two takes aren't proof
  of a fault.

## Combined take, 26 Nov 2026 (`mocap_20261126_141355`, dancer D01)

Trackers, headset and controllers, 142.7 s, recorded with the Space-to-start recorder. Checked 27 Nov.

| Device | Tracked | Notes |
|---|---|---|
| Waist …00213 | 99.5% | One loss, 39.9–40.7 s (`OUT_OF_RANGE`) |
| Ankles …01032, …00986 | 100% | |
| Headset | 100% | Height 1.59–1.71 m: standing the whole take |
| Controllers | 100% / 99.8% | Right: 27 glitch rows flagged |

- 90.0 samples/s, **no gaps over 30 ms**. Much cleaner than 17 Nov.
- Segments (from the M presses): 0 = 0–5.3 s still (used to calibrate), 1 = 5.3–43 s mostly arms,
  2 = 43–84 s, 3 = 84–102 s slow, 4 = 102–140 s fastest, 5 = 140–142.7 s. What each segment *is* (ragam,
  feet-only practice) wasn't written down.
- **Attach results on `BASEmodel_D01`:**
  - Legs over-stretched in 0.9% of frames.
  - Hip tracker tilt 90% under 10° (October: 17–27°, so the strap was better).
  - Quest–VIVE line-up: 4.0 cm median.
  - Top of spine vs headset: 0.9 cm median.
  - Head pitch at the calibrate frame −3° (usual −2°).
  - Forearm direction spread: 7° (left) and 13° (right).
  - Wrists: 15° median, 90% under 48°.
- Renders at frames 258, 3700 and 7300 look like plausible dancing.
  - The elbows are estimated, and at frame 3700 one pokes out behind the body.
  - **Not compared with video yet.**
- No return-to-start figure: segment 0 is still, but the last segment isn't a still period.

## Layered takes, 30 Nov 2026 (dancer D03, from Dr Khairi's team)

Dr Khairi advised trackers only, no Quest. Ragam 1 and ragam 2 were each recorded three times; the waist
tracker …01032 stayed on the whole time:

| Take | Trackers | Sync gesture |
|---|---|---|
| *bawah* | ankles | march R, L, R |
| *atas* | wrists (right-ankle tracker on the right wrist) | 3 claps |
| *kepala* | head: …00986 in front, …00213 behind | head sway R, L, R |

- **Protocol:** sync gesture → T-pose about 5 s → walk back → stand → dance → walk forward → sync gesture →
  T-pose → stop. Front and right-side phone videos of every take, on the desktop in `Video Zapin/` at the repo
  root (git-ignored). See "Video comparison" below.
- All 6 takes: 99.3–100% tracked, no gaps over 30 ms. The `Null` fake headset was recorded in all of them
  (recorder fix not yet on that computer).
- *ragam 1 bawah* has **no march at the start** (ankles still for the first 13 s); the end march is there.
- **Dance length was 36–37 s in all 6 takes.** The M presses differ between takes, so segments aren't used.
- `merge_takes.py` results (onto *bawah*):

| | Warp | Waist height correlation | Waist path difference |
|---|---|---|---|
| Ragam 1 *atas* | −0.96 to +0.08 s in the dance (arms take started about 1 s "early") | 0.07 → 0.87 | 13 cm |
| Ragam 1 *kepala* | about −0.2 s, steady | 0.48 → 0.93 | 16 cm |
| Ragam 2 *atas* | −0.7 to −0.1 s | −0.06 → 0.93 | 30 cm |
| Ragam 2 *kepala* | about −0.1 s, steady | 0.84 → 0.89 | 26 cm |

- The about −1 s shift in ragam 1 *atas* is real: it stayed the same when the limit was raised to 2 s.
- Test import (empty scene) at the calibrate frame: left ankle and hand on the left, hands at 0.78 m, head
  straight above the feet and 0.5 m above the waist tracker. Plausible.
- The waist tracker's height stayed within 1.1 cm across all 6 takes, so its strap didn't slip.

### D03 avatar and ragam 1 (2–7 Dec 2026)

- **Measurements:** `private/D03_measurements.md` and `D03_bones.json` (desktop only). The wrist trackers sat
  on the **back of the hands**, so elbow-to-tracker is longer than the forearm. That's expected.
- **Estimated, not measured (approved by me):**
  - The hand length was not measured.
  - With the tape values, the thigh came out much longer than the shin, and `BASEmodel_D03_tape` had knees
    too low. So `BASEmodel_D03` uses typical proportions for the dancer's height (Winter, 2009) for the hip
    height, thigh and shin.
  - Re-measure the hip joint, knee and hand, then re-run the fit.
- **T-pose span vs the avatar (checked 7 Dec on the laptop):** the wrist-tracker span in all 4 T-poses (start
  and end of ragam 1 and ragam 2 *atas*) agrees within 3 cm, with both wrists level (0.2–3.4 cm apart).
  `BASEmodel_D03` predicts a span about 11% wider. Avatar span = shoulder joint spacing + 2 × (upper arm +
  `ELBOW_FROM_CONTROLLER`); its shoulder spacing is BASEmodel's, not measured. Possible causes: arms too long
  on the avatar, or bent arms / shoulders forward in the T-pose. Check the T-pose video before fixing.
- **Merged ragam 1 on `BASEmodel_D03`, 3 Dec** (now `..._longarms.blend`; after the arm fix only the forearm
  spread and wrist rows changed, see below):

| Check | Ragam 1 | D01 (26 Nov) |
|---|---|---|
| Legs over-stretched | 0% of frames | 0.9% |
| Hip tracker tilt | 90% under 18° (**script warns**) | 90% under 10° |
| Top of spine vs head | 0.9 cm median, 95% under 3.6 cm | 0.9 cm |
| Forearm direction spread | 12° left, 13° right | 7°, 13° |
| Wrists | 11° median, 90% under 23° | 15°, under 48° |
| "Headset pitch" at calibrate | +63° (usual +64°): consistent, the value itself means nothing | −3° (usual −2°) |

- **Timeline** (60 fps): walk back about frames 420–540, still 600–1610 (calibrate frame 1549), dance about
  1620–3900, walk forward about 4000–4140.
- **My check in Blender (3 Dec):** "apart from some imperfections, looks pretty good."
- **Dr Khairi's feedback (7 Dec):** the proportions look off; the hands seem too long, so the arms look like
  they have more energy than the body. Likely cause: the attach script *aims* the arms instead of pulling the
  hands to the trackers, so arms that are too long make every gesture sweep wider.
- **Arm fix, done 7 Dec on the desktop:**
  - **Video check:** in the front video's T-pose the arms are straight. In the 3 Dec avatar at the same moment
    (frame about 330), the right arm went up to head height with a bent elbow, and the left arm was straight
    but raised.
  - **Shorter arms:** `upper_arm` and `forearm` × **r = 0.87** in `D03_bones.json` (old values in
    `_note_arms_v1`; hand left as it was). The fit was re-run on a fresh copy of `BASEmodel.blend` and its
    self-check passed. `ELBOW_FROM_CONTROLLER` = 0.26.
  - **Shorter arms alone weren't enough.** The T-pose span then matched, but the elbows still bent 22–39°.
    Main cause: the forearm direction, learned from the "arms stretched furthest" frames, was 10–15° off.
    Fix: learn it from the start T-pose (`ARM_CALIBRATE_FRAMES` = (280, 400)), then check it on the **end**
    T-pose, which wasn't used for learning.
  - **`HIP_DROP` test:** 0.02 instead of 0.05 straightened the right arm but bent the left more, so it only
    moved the error between the arms. Kept at 0.05. (Legs over-stretched: 0.0% at 0.05, 0.4% at 0.02.)
  - **T-pose check** (median, left / right; start = frames 280–400, end = frames 4480–4700):

| | 3 Dec (`_longarms`) | Shorter arms only | Shorter arms + T-pose forearm (now) |
|---|---|---|---|
| Elbow bend, end T-pose | 28° / 35° | 24° / 29° | **7° / 12°** |
| Upper arm raised, end T-pose | −3° / 29° | −1° / 23° | 4° / 4° |
| Elbow bend, start T-pose (used for learning, so not a test) | 25° / 47° | 22° / 39° | 1° / 1° |
| Avatar span ÷ tracker span | 1.05–1.07 | 0.97 | 0.99–1.00 |

  - Unchanged after the fix: legs 0% over-stretched, top of spine vs head 0.9 cm, wrists 12° median (90%
    under 23°).
  - Renders (front, old above new, frames 340, 4580, 2100, 2800, 3500) were made on 7 Dec in the session's
    temporary folder. Re-render for Dr Khairi if they're gone.
  - **Still open:**
    - Shoulder spacing is BASEmodel's. If the real shoulders are narrower, r makes the arms too short.
      Re-measuring D03 is still the proper fix.
    - The hand wasn't shortened. It's an estimate, and next to the shorter forearm it's now relatively bigger.
      Look at the hands next to the video. The straight, un-animated fingers may also make them look long.
    - At the T-poses the avatar's chest is 4–5 cm off-centre compared with the wrist trackers (a merge
      limitation), and its shoulders are 5 cm lower (`HIP_DROP`). So the arms still rise about 4–13°.
- **My check of the new arms (8 Dec):** better, but during the dance the elbows sometimes still look crooked.
  Next step: the video comparison below.

### Video comparison (planned 8 Dec, not started)

- **Files** (`Video Zapin/`, git-ignored): `Tangan` = *atas* (arms), `Kaki` = *bawah* (legs), `Kepala` =
  *kepala* (head). Each one has `(Front).MP4` (3840×2160) and `(Side).MOV` (1920×1080), both 59.94 fps.
  Each file holds both ragam (Tangan: front 6.7 min, side 7.1 min).
- **Blender can read them; no ffmpeg needed.** Tested 8 Dec: a temporary scene with a sequencer movie strip
  and `render.render(write_still=True)` saves one frame in about 0.2 s. `movieclips.load` gives the frame
  count, fps and size.
- **Privacy, to settle first:** every frame Claude looks at goes to Anthropic's servers, and the dancer's face
  shows. Check that the ethics approval and D03's consent cover this. If not, I pick the problem moments and
  describe them, and Claude works from the frame numbers.
- **Plan (ragam 1 first):**
  1. Compare the arms with the **Tangan** videos (the avatar's arms come from that take), the legs with
     **Kaki**. The torso in the avatar comes from Kaki and Kepala, so it can differ from the Tangan video.
  2. Sync: find the 3 claps in the Tangan video's sound (Blender's `aud` module can read the audio) and in
     the *atas* wrist-tracker data. Map *atas* time to the avatar's frames through `merge_takes.py`'s time
     warp (up to about 1 s, so it can't be skipped for fast gestures). The script doesn't save the warp yet: it's
     `maps["atas"](t)` (*bawah* time → *atas* time) in `merge_takes.py`, used where the output rows are
     written.
  3. Every 0.5–1 s of the dance (about 40–75 moments): video frame next to the avatar rendered from the same
     side (front: ortho view along +Y; side: from the dancer's right).
  4. List the wrong elbows and arms with frame numbers. Look for the pattern, and fix it in the attach
     script, not frame by frame.
- **Limits:** still images, not motion. From 2D video Claude can tell "clearly bent" from "straight", but not
  5°. There's no elbow tracker: when the wrist bends, the estimated elbow moves. Some crooked elbows can only
  be reduced (e.g. by limiting the elbow angle) and then go in the report as a limitation.

- **Not done yet:**
  - Video comparison (above). Show Dr Khairi the new arms next to the front video. Compare the side video
    too: the forward lean around frame 2100 (if the dancer was more upright, the hip tracker rocked: try
    `HIP_TILT` 0.5).
  - Bake ragam 1 (`BAKE = True` in a `_baked` copy) and export FBX.
  - Ragam 2: same steps with `merged_ragam2_20261130.csv` and `CALIBRATE_WINDOW_S` (22.0, 24.0). First find
    its T-pose frames (wrist trackers about 1.35 m apart and still) for `ARM_CALIBRATE_FRAMES`, check in the
    video that the arms were straight, and check the other T-pose afterwards.
- **Limitation for the report:** the avatar combines three performances. The time warp lines up the timing,
  but differences in the movement itself remain (the waist paths differ by 13–30 cm).

## Recording protocol (for the real capture)

- **Before every take:** foot-lift test to confirm waist, left and right, and write the serials down.
- **Have someone else press M,** so the dancer doesn't go to the laptop mid-take.
- Watch the live status for `LOST`, above all on the waist.
- Leave the headset on and keep holding the controllers until recording stops.

- Mark segments with M: standing still, dancing, standing still again.
- Tape outlines for **both** feet, and film the feet with a phone at the start and end of every take.
- Repeat each test 3–5 times. Report all takes, including bad ones like take 3; dropping them is
  cherry-picking.
- Strap the trackers firmly, label them L/R, and use the same ankle every session.
- Record near the map's scan spot, cover mirrors, and check the lighting.
- **Floor-reference test (not done yet):** keep one tracker fixed on the floor during a take. If it
  "moves", the map shifted; if it doesn't, the dancer stood in a different spot. This answers the take 3
  question.
- Check the "actual rate" in the recorder's summary (it should be about 90/s).
- Layered takes: do the sync gesture at the start **and** the end (ragam 1 *bawah* missed the start march).

## Dancer measurements (before attaching to BASEmodel)

**Workflow (decided 26 Nov 2026):** I will give the dancer's body measurements and the tracker positions
**before** the motion is attached to `BASEmodel`.

- **Filled-in values live in `zapin-mocap/private/`** (git-ignored, personal data): `D01_measurements.md`
  for dancer D01 (taken 27 Nov 2026; several values are estimates, marked in the file), and `dancer_codes.md`
  linking codes to names. Never copy names or measurements into tracked files.
  - D03: `D03_measurements.md` and `D03_bones.json` (2 Dec 2026; estimates marked). D02: only
    `D02_bones_estimated.json`. These are only on the desktop, which doesn't have D01's files or
    `dancer_codes.md`.
- **For Claude:** before running or changing `attach_trackers_to_avatar.py` on BASEmodel, read the dancer's
  file in `private/`. If it's missing or incomplete, ask; don't attach with guessed values.
- Measured values replace the assumed ones: `ELBOW_FROM_CONTROLLER` (was 0.30 m) and `ANKLE_TRACKER_HEIGHT`
  (was 0.10 m; one value for both ankles, which was true for D01).
- **Decided 27 Nov 2026: change BASEmodel's bones (and mesh) to the dancer's lengths**, with
  `fit_avatar_to_dancer.py`. This keeps real step sizes and knee angles. Not chosen: scaling the motion to the
  avatar, which changes step sizes.
- D01's file has several **estimated** values (hip width, neck height, hand length, waist tracker and headset
  heights). Hand length and neck height feed into `BASEmodel_D01`; re-measure them and re-run the fit.
- The reshaped avatar's bone lengths are D01's body lengths, and `.blend` files are pushed to GitHub. Check
  that the ethics approval allows this.
- Body measurements are personal data: use a dancer code (not the name), and check the ethics approval.
- My sources don't cover how to choose body landmarks. Find a biomechanics reference before citing them.

### A. Body (once per dancer, barefoot, both sides, measured twice, to about 1 cm)

| Priority | Measurement | Used for | Left | Right |
|---|---|---|---|---|
| 1 | Floor to hip joint (bony bump on the outer hip) | Pelvis height, leg reach | | |
| 1 | Thigh: hip bump to outer knee | Knee position (IK) | | |
| 1 | Shin: outer knee to outer ankle bone | Knee position (IK) | | |
| 1 | Outer ankle bone to floor | Feet on the floor | | |
| 2 | Front hip bone to front hip bone (one value) | Hip joint spacing | | |
| 2 | Upper arm: shoulder tip to outer elbow | Arm shape | | |
| 2 | Forearm: elbow to wrist | Arm shape | | |
| 2 | Elbow to middle of the controller grip, or to the middle of the wrist tracker | `ELBOW_FROM_CONTROLLER` | | |
| 2 | Hand: wrist crease to tip of the middle finger | Hand size | | |
| 2 | Shoulder width, tip to tip (one value) | Arm spacing | | |
| 3 | Total height; floor to base of neck | Checks, spine length | | |

- **Check before leaving:** thigh + shin + ankle height should equal floor to hip, and the thigh and shin are
  usually close in length (Winter, 2009). D03's thigh came out much longer than the shin, so the hip and knee
  marks were probably off; re-mark the knee if this happens.

Dancer code: ____  Date: ____  Measured by: ____

### B. Tracker positions (every session, at the start and again at the end)

| Device (serial) | Centre to floor | Offset from the nearest joint (up / out / forward) | Where on the body, which way up |
|---|---|---|---|
| Waist (…____) | | from the hip joint: | front / lower back |
| Left ankle (…____) | | from the outer ankle bone: | |
| Right ankle (…____) | | from the outer ankle bone: | |
| Headset | middle of headset: | to base of neck: | |
| Wrist trackers (layered takes) | | elbow to tracker middle: | back of hand / wrist |

- Take front, side and back photos with a ruler in view.
- If the start and end values differ by more than about 1 cm, a strap slipped during the session.
- **Calibrate pose for every take:** stand still for 5 s in BASEmodel's rest pose (upright, looking ahead, feet
  placed the same way), then hold a T-pose for 5 s. The attach script fixes every tracker-to-bone offset at
  the calibrate frame.

## Arms and hands

**Decided (25 Nov 2026): Quest controllers for the arms, with no elbow trackers.** Fingers are still undecided.
D03 (30 Nov) was recorded with VIVE trackers on the wrists instead, in a separate take (see "Layered takes").
The table below is about the Quest plan.

| Consequence of this choice | What to do about it |
|---|---|
| The dancer must wear the headset (it tracks the controllers), so no songkok and a changed view | Check that Dr Khairi and the dancer accept it |
| Elbows are estimated from the controller's direction and `ELBOW_FROM_CONTROLLER` (measured per dancer) | Compare elbows with phone video; report it as a limitation |
| Hands out of the headset's view may be guessed but still reported as "OK" (e.g. kopak squats) | Run the out-of-view test in `QUEST_ON_ZENBOOK.md` **before** the real capture |
| Holding a controller blocks natural hand shapes | Photos and video, with fingers animated by hand in Blender |
| Two tracking systems, lined up only by estimate | Do a proper calibration, or measure the line-up error |
| USB cable between headset and laptop | Test ALVR over Wi-Fi, or manage the cable safely |

Options not chosen:

| Option | Why it could still matter |
|---|---|
| 2 more Ultimate Trackers on the wrists | Same tracking system as the legs and no headset needed; `QUEST_ON_ZENBOOK.md` preferred this after the stand test. Costs money; still no wrist bend or fingers |
| Quest hand tracking | Captures fingers, but loses fast or out-of-view hands; can't run while holding controllers |

- Fingers: suggested option is photos and video, animated by hand in Blender. It matches Dr Khairi's
  photo-per-movement practice.
- Ask Dr Khairi whether hand shapes and finger positions matter in Padang Sari.

## Limitations of the capture

- Tracked: pelvis, ankles, head and the two controllers. **Estimated:** knees, spine bend and elbows. Not
  captured: fingers.
- Layered takes (D03): wrist and head trackers instead of the Quest, and the avatar combines three
  performances. D03's avatar legs use typical proportions, not measurements.
- Quest and VIVE data are lined up by an estimate (see `fit_quest`).
- No usable arm-accuracy figure yet: the first controller take's return error wasn't usable (see
  `QUEST_ON_ZENBOOK.md`), and the October results cover the trackers only.
- Foot tilt (heel lifts, pointed toes) isn't measured, because the tracker sits above the ankle joint.
- Precision reference: about 5 mm on average (Kulozik & Jarrassé, 2024).
- The avatar animation needs an expert check. Rizhan et al. (2025) found experts rated raw motion
  templates 92–100%, but the same motion on a 3D avatar only 68.6% (Rodat) and 74.5% (Zapin Terengganu).

## Open items / next steps

1. Put stickers on the trackers and check whether the serials stay the same (steps under Hardware).
2. Confirm left/right with the foot-lift test. Nothing so far is confirmed.
3. Find out why the waist tracker loses tracking, then record a clean combined take.
4. Run the controller test with hands out of view, and compare the elbows with video.
5. Do the floor-reference test to settle the take 3 question.
6. Do the ankle test properly: outlines for both feet, phone video, 3–5 repeats.
7. Script fixes:
   - `mocap_recorder.py`: set the tracker places per session instead of the fixed `TRACKER_PLACES`
   - `import_trackers_to_blender.py`: a warning for long gaps (`CSV_PATH` changed to `//../` on 3 Dec)
   - `tracker_recorder.py`: the old summary, if it's still used
8. D01: replace the estimated measurements with real ones (see `private/D01_measurements.md`), then re-run the
   fit and attach. Whether BASEmodel is also the *final* avatar for the app isn't recorded.
9. Compare the 26 Nov avatar animation with phone video of the take, above all the elbows.
10. **D03** (details under "D03 avatar and ragam 1"):
    - arm fix done 7 Dec: show Dr Khairi; check the hands (not shortened)
    - **next:** settle the video privacy question, then do the video comparison of ragam 1 (elbows sometimes
      crooked), then bake and export it
    - attach, check and bake ragam 2
    - re-measure the hip joint, knee and hand, then re-run the fit
    - check the T-pose spread in the video
11. Avatar head: the fit keeps BASEmodel's head, which is too big for shorter dancers. Decide whether the fit
    should scale it.
12. Sync the `private/` folder (D02 and D03 files are only on the desktop) and the recorder's `Null` fix
    across both computers.
13. Decide where the real recording happens: at the studio in Batu Pahat with the Zenbook, or with the
    dancer at the desktop.
14. Decide about the fingers (see Arms and hands).
15. Export the baked animation as FBX for Unity (the Quest app).

## References

Hamza, H. Z. (2023). Exploring the elements of main zapin: A preliminary reports and studies from fieldwork
in Johor. *Jurai Sembah, 4*(1), 9–20. https://doi.org/10.37134/juraisembah.vol4.1.2.2023

Kulozik, J., & Jarrassé, N. (2024). *Evaluating the precision of the HTC VIVE Ultimate Tracker with robotic
and human movements under varied environmental conditions* (arXiv:2409.01947). arXiv.
https://arxiv.org/abs/2409.01947

Md Nor, M. A. (2009). The spiritual essence of tawhid (oneness-peerlessness) in zapin dance performance by
the beholders of the Tariqat Naqsabandiah in Southeast Asia. *Jati, 14*, 33–40.

Rizhan, W., Mazian, A. I., Rahim, N., Jamal, A. A., Ismail, I., & Fadzli, S. A. (2025). Folk dance motion
templates based on motion capture technique for guaranteeing authenticity of folk dance: Case studies of
Malay folk dances. *Digital Applications in Archaeology and Cultural Heritage, 38*, Article e00449.

Winter, D. A. (2009). *Biomechanics and motor control of human movement* (4th ed.). John Wiley & Sons.
(Not one of my checked sources yet. Claude used its segment-length proportions for D03's estimates; check
them against the book before citing.)

Setup facts come from HTC's VIVE Ultimate Tracker support pages and Meta's "Windows PC requirements for
Meta Horizon Link" page.
