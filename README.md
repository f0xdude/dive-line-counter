# Cave Line Counter

By Andrey Manolov, [www.manolov.tech](https://www.manolov.tech)

![Cave Line Counter](docs/images/cave-line-counter.png)

A hand-held mechanical counter for measuring cave guideline while surveying. It is 3D printed apart from four M3 screws and nuts.

The line drops into an open bay at the right-hand end and runs over a ribbed wheel; one turn of the wheel is 100 mm of line. A thumb flap with two grooved rollers presses the line onto the wheel and bends it round it. Three number drums on one shaft read 00.0 to 99.9 m in 0.1 m steps through a slanted window. A knob on the left end resets all three drums at once.

## Pictures

These are renders of the CAD model, not photos of a print.

| | |
|---|---|
| ![Top view with the count-up arrow](docs/images/top-arrow.png) | ![Thumb flap lifted](docs/images/flap-open.png) |
| From above: the arrow shows the count-up direction, the window is at the front edge | Thumb flap lifted: the line drops into the open bay under the two rollers |
| ![Name label on the back wall](docs/images/back-label.png) | ![Number drums and line wheel on the reset shaft](docs/images/drums.png) |
| The name sunk into the back wall | The three number drums and the line wheel on the reset shaft |

## Status

**Experimental. Not tested in water.**

- A first print of this design in PCTG counted, carried and reset correctly on the bench, with about 1 to 2 degrees of play on the digits.
- That print had a single narrow pinch roller, and the line could sit beside it and slip. This revision replaces it with two wider grooved rollers. The new flap and rollers, the direction arrow and the name label **have not been printed yet**.
- Nothing has been proven on a wet line, in water or on a dive. Grip on wet or silty line and the calibration over a measured length are both unmeasured.

A tool that snags or drags a guideline can put a diver in danger under a ceiling. Prove it in a pool or open water first, never leave it clipped on a guideline, never pull on the line with it, and have someone qualified check the finished tool before it is used on a dive. A survey reading from it is only as good as your own check against a measured length of your own line.

## What is here

| Folder | Contents |
|---|---|
| `docs/` | `cave-line-counter-build-guide.pdf`: what to buy, print settings for every part, 16 assembly steps with pictures, the reset procedure, bench checks and known limits |
| `print/` | One STL per printed part, already lying on its print face, with the quantity in the file name. `cave-line-counter-print-set.3mf` holds all 22 pieces laid out with walls and infill set. `PRINT-SETTINGS.txt` lists the settings for the STLs |
| `cad/` | `cave-line-counter-assembly.step`: the whole assembly as STEP |
| `design/` | The design source (see below) |

### Design source

`design/project/` holds one text file per part, the assembly (`main.asm.txt`), the build steps (`build_it.tab.txt`) and the animated scenes (`try_it.tab.txt`). They are plain text in the Partdown format used by Claude's 3D Builds: readable and diffable anywhere, but they need that tool to rebuild the model. `design.mesh.txt` and `preview.mesh.txt` are generated from the others.

`design/gen.py` is the Python script that writes the part and assembly files, with every dimension as a named constant near the top. The two tab files were edited by hand after it ran.

## The design in brief

- **Size:** about 98 x 52 x 55 mm, about 156 g assembled.
- **Pieces:** 22 printed pieces from 16 files (about 151 g of filament), plus 4 stainless M3 x 16 countersunk screws (ISO 10642) and 4 stainless M3 nuts (ISO 4032).
- **Printing:** PETG or PCTG, 0.4 mm nozzle, 0.2 mm layers. No part is meant to need supports. Running fits are 0.3 to 0.4 mm.
- **Counting:** an odometer. Each drum is one piece with a 20-tooth gear, a lock ring and two carry teeth. Once per turn the carry teeth step a small 8-tooth transfer pinion, which moves the next drum one digit; between steps the pinion rests against the lock ring and holds that drum still. The line wheel drives the tenths drum the same way.
- **Direction:** a raised arrow on the roof shows which way to move the counter along the line to count up: window toward you, counter moving away from you. Moved the other way it counts down.
- **Reset:** turn the knob a quarter turn anticlockwise so its arrow points up, pull it out about 6 mm, turn one full turn clockwise, push it back in, then a quarter turn clockwise to lock. The pull slides the pinions out of mesh, and pegs on the shaft carry every drum round to 0.
- **Line:** the wheel is sized in the model for a 2 mm line that pinches down to about 1.2 mm. Each 0.16 mm on the wheel's groove radius changes the reading by 1 percent, so check it against a measured 10 m of your own line.

## Known limits

- It reads 00.0 to 99.9 m and then rolls over. Back-and-forth movement along the line cancels out.
- Slip makes it read low. How well a wet, silty or slippery line grips the ribs has not been tested.
- How silt and grit affect the running fits over time is unknown.
- The counting was checked in the CAD model with simplified contact between tooth shapes. That is an estimate, not proof. Tooth, pin and screw strength, wear, and creep in PETG or PCTG are not checked.
- The rollers, the flap and the hinge pin take the whole thumb force.
- The push fits (roller pins, hinge pin, knob guard) were not fit-tested in this revision.
- The open bay and the free-lifting thumb flap are meant to let the line drop out when the thumb lets go, and the bevelled edges should give a loose line nothing to catch on. Neither has been tested.

## Earlier versions

The history of this repository holds two earlier designs, both replaced by this one:

- `c773175`: a Geneva-drive counter with three click dials. As a print it counted, but the dials dragged each other, drifted and could jam.
- `66dea37`: the first star-and-kick design, which jammed.

## License

CC0 1.0 Universal. Anyone can use this for anything, with no restrictions. See `LICENSE`.
