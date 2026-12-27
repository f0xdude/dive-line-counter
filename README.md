# Dive line counter

A hand-held, fully 3D-printed mechanical counter for measuring cave guideline between tie-offs.

The line drops in from the top and runs over a ribbed wheel; one turn of the wheel is 0.1 m. A thumb flap presses a roller onto the line. Three click dials read 00.0 to 99.9 m through windows on the front, and their rims stick out of the bottom edge so they can be rolled back to zero by thumb.

## Status

**Experimental and untested.** When this was written, nothing here had been printed or used on a line. Every figure below comes from the CAD model and its contact simulation, not from a real part. Treat the first print as a fit test, prove it in a pool or open water before any overhead environment, and have someone qualified check the finished tool before it is used.

## What is here

| Folder | Contents |
|---|---|
| `docs/` | Build guide (PDF): print settings per part, 16 assembly steps, bench checks, zeroing procedure |
| `print/` | Two 3MF print files with the parts laid out. They carry the walls and infill set in the design; check supports and orientation against the table in the build guide |
| `cad/` | `dive-line-counter.step`: the whole assembly as STEP |
| `design/` | The design source: one text file per part, the assembly, the build steps and the simulated scenes |

The files in `design/` are plain text in the Partdown format used by Claude's 3D Builds. They can be read and diffed anywhere, but need that tool to rebuild the model. `design.mesh.txt` and `preview.mesh.txt` are generated from the others.

## The design in brief

- **Size:** about 117 x 92 x 43 mm plus the axle caps and thumb flap.
- **Pieces:** 30 printed parts, about 203 g of PETG plus supports. No screws, springs or other bought parts.
- **Structure:** two plates joined by posts and four 10 mm printed axles, locked by printed wedge keys under domed caps. The frame is open on every edge so silt can flush through. Running fits have 0.35 mm of clearance.
- **Line:** a wheel with a flat ribbed groove floor that feeds 100 mm per turn, sized for 2.5 mm line. A 2 mm or 3 mm line should read within about 1.6 % of that, so calibrate for the line you use.
- **Counting:** a Geneva-style drive. At each stage one stubby tooth turns a 10-slot star, and a scalloped lock ring on the star rides on a round hub so the star is held between steps. The tooth engages for only 28 degrees of its dial's turn, between 9 and 0.
- **Clicks:** each dial clicks on its own star through a flat two-arm printed spring, so the line does not have to pay for a click and a dial can be rolled by thumb while its star stays put.
- **Direction:** it counts up one way along the line and down the other.
- **Zeroing:** release the flap, then roll each dial to 0. Rolling a dial through 9/0 steps the next one, so right to left (tenths, metres, tens) is simplest.

## Checked in simulation only

A contact simulation of the dials, stars, teeth and click springs (the line and its grip are not simulated; the wheel is motor-driven):

- 30 cm of line steps the tenths dial three digits, standing still between steps.
- 00.7 to 01.1 carries metres one digit; 09.7 to 10.1 carries metres and tens.
- Rolling the tens dial by thumb clicks it round while its star stays put, at about 4 N on the rim.
- Line pull through every step and carry peaked at about 0.2 N.
- No clashes in the assembled pose or through the flap's swing. A full sweep of all joints was not run.

## Known limits

- **Wet-line grip is untested.** Slip can only make the counter read low.
- **One-sided play at a 9 or a 0.** A star is held within about 1.4 degrees between steps, but when the dial driving it rests at 9 or 0 it can drift roughly 4 to 5 degrees one way.
- **Wheel phase is not reset.** Zeroing the dials does not zero the wheel, so the first step can come after anything from 0 to 10 cm.
- **Click force is a rough estimate** and could be several times off.
- **Supports are needed** under the lock ring of each star and on the line wheel.
- **Untested fits:** axles, wedge keys, caps, hinge pin and roller pin (held by friction only), the tenths dial in its driver, the springs on their flats.
- **Assembly order** was worked out from the model, not from a print.
- The frame is open between the plates, so a loose line can get in among the posts, stars and dials. The scalloped dial rims can hold a line resting on them.
- One peg hole near the top of the front plate leaves a very thin edge that will print ragged. It is cosmetic.
- The counter does not hold the line. The open top and free-lifting flap are meant to let the line drop out when the thumb is released, and the domed caps and flush hinge are meant to let loose line slide off; none of that is tested.
- Never leave the counter clipped on a guideline, and never use it to pull on the line.
