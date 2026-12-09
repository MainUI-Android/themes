# System models

One low-poly 3D model of every system MainUI knows (`kit/systems.json`, plus `android`),
drawn by Python like everything else here. `kit/render3d.py` turns them into the system
icons themes use: lit 3D pictures, flat colour and one-colour 2D pictures, and line drawings.

The modelling library (`model.py`) and the first 24 models come from
[X7 Game](https://github.com/MarsInsanity/X7Game), whose frontend shows the same consoles.
This folder is GPL-3.0-or-later, as X7 Game is (the licence text is in [COPYING](COPYING)); the pictures drawn from it are theme art
under the repository's licence. The Android robot (`systems/android.py`) is reproduced or
modified from work created and shared by Google and used according to terms described in the
[Creative Commons 3.0 Attribution License](https://creativecommons.org/licenses/by/3.0/).

## A model

`systems/<id>.py` builds `m = Model('<id>')` at module level and sets:

| | |
|---|---|
| `SUBJECT` | what it is, one line: `"Sony PlayStation (SCPH-1001), grey"` |
| `REFS` | the Wikimedia Commons photos its shape and colours follow: `["File:PSX-Console-wController.png"]` |
| `VIEW` | `(yaw, pitch)` of the 3D icon's camera, degrees. Default `(30, 24)`: from the front right, looking down a little |
| `FLAT` | `(yaw, pitch)` of the flat icons (orthographic). Handhelds: `(0, 0)`, the front. Home consoles and computers: the angle that shows them best, usually `(0, 35)` to `(0, 60)`, or a slight turn like `(20, 40)` |
| `FOV` | the 3D camera's field of view (default 30) |

The module's docstring says what makes the model read as that system (see `psx.py`).
Shared code for a family goes in `systems/_<family>.py` (not a system itself).

## Conventions

- Centimetres at real size. Y is up, the front faces +Z, the model stands on y = 0, centred
  on x = 0, z = 0. Handhelds stand upright with the screen facing +Z.
- Triangles only, counter-clockwise seen from outside (back faces are culled: check with
  the `roles` and `shaded` sheets that no face is missing).
- Every colour is a `Mat(role, (r, g, b))`, the real hardware's colour. Roles:
  - `shell` the main body plastic, `shell2` a second body colour (two-tone cases, lids),
  - `trim` seams, grooves and bezels, `screen` a display, `button` buttons, D-pads, sticks
    and keys, `accent` coloured details (stripes, coloured buttons, plates),
  - `hole` slots, ports, vents and cavities, `light` LEDs, `metal` metal parts, `label`
    stickers and label areas, `wood` wood grain.
- No text, logos or trademarks: a logo's place is a plain shape or nothing.
- Up to 2500 triangles. Use enough segments for round shapes to look round at 200 px
  (16 to 32 for a big curve).
- Systems that share hardware still get their own picture: the base model with what sets
  it apart (an add-on, a different colour, the accessory it is known for). `Model.merge`
  adds another model's triangles: `m.merge(load('snes'), Model.move(0, 0, 0))`.
- Engines, ports and fantasy consoles have no hardware: model an object that stands for
  them, as the line-art icons do (`kit/system_glyphs.py`): no logos there either.

## Checking

```
python3 kit/models/sheet.py /tmp/x.png psx gb --style all --size 240
python3 kit/models/sheet.py /tmp/x.png psx gb --style shaded --size 106   # icon size
python3 kit/models/sheet.py /tmp/x.png --style roles                      # every model
```

`--style all` draws each model shaded (3D), flat, mono, as lines and by role. The sheet
prints anything `models.check()` finds (plain colours without a role, too many triangles,
a model below the floor).
