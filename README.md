# Dive line counter

A hand-held, fully 3D-printed mechanical counter for measuring cave guideline between tie-offs. This is a from-scratch redesign with an open frame.

The line drops in from the top and runs over a ribbed wheel; one turn of the wheel is 0.1 m. A thumb flap presses a roller onto the line. Three click dials read 00.0 to 99.9 m through windows on the front, and their rims stick out of the bottom edge so they can be rolled back to zero by thumb.

## Status

**Experimental and untested.** At the time of this commit nothing here had been printed or used on a line. Every figure below comes from the CAD model and hand estimates, not from a real part. Treat the first print as a fit test, try it in a pool or open water before any overhead environment, and have someone qualified check the design before it is used.

## What is here

| Folder | Contents |
|---|---|
| `docs/` | Build guide (PDF): print settings per part, 14 assembly steps, 5 bench checks |
| `print/` | `cave-line-counter.3mf`: the printed parts laid out. It carries no wall, infill or orientation settings, so set those by hand from the table in the build guide |
| `cad/` | `cave-line-counter.step`: the whole assembly as STEP |
| `design/` | The design source: one text file per part, the assembly, the build steps and the motion scene |

The files in `design/` are plain text in the Partdown format used by Claude's 3D Builds. They can be read and diffed anywhere, but need that tool to rebuild the model. `design.mesh.txt` and `preview.mesh.txt` are generated from the others.

## The design in brief

- **Size:** about 107 x 74 x 36 mm plus the thumb flap.
- **Pieces:** 22 printed parts, about 108 g of PETG plus supports. No bought hardware, no screws.
- **Structure:** two 4 mm plates joined by posts and four 10 mm printed axles, locked by printed wedge keys under domed caps. Open edges so silt can flush through. Running fits have 0.35 mm of clearance.
- **Line:** a 36 mm wheel with a flat ribbed groove floor, sized for 2.5 mm line. A 2 mm or 3 mm line should read within about 1.6 % of that.
- **Counting:** a single-tooth and star-wheel indexer (Geneva family, without a locking ring). One tooth on the wheel kicks the tenths dial every 10 cm; one carry tooth on each dial kicks the next as it passes 9 to 0.
- **Clicks:** a 4 mm thick tongue cut into a plate seats a bump in dimples on each dial. The tongue is relaxed when seated.
- **Direction:** it counts up one way along the line and down the other.
- **Reset:** release the flap, then roll the dials to zero from right to left: tenths, metres, tens. A dial at 9 blocks its left neighbour.

## Checked on the model only

- No clashes in the assembled pose, and at the 10 m position.
- Each carry stage was stepped through 8 positions without a clash in the first layout; the current numbering is its mirror image and was not re-stepped.
- The on-screen motion turns the dials at smooth ratios, not in clicks, so it does not prove carry timing.

## Known limits and estimates

- **Line grip pays for every click.** Estimated line pull needed: about 0.6 N per tenths click, 1.3 N at a metre carry, 2.3 N at a 10 m carry, give or take half. A light 15 N thumb squeeze should give roughly 4 N. None of this is measured on wet line. Slip can only make it read low.
- **Wheel phase is not reset.** Zeroing the dials does not zero the wheel, so the first click can come after anything from 0 to 10 cm.
- **Carry timing is set by geometry only** and will need tuning on a test print.
- **Supports are needed** for the tenths dial, tens dial, drive wheel and back plate (which has no flat side).
- **Push fits are untested:** axles, wedge keys, caps, hinge pin and roller pin.
- **Wheel axle strength is a hand estimate:** about 26 MPa in the 10 mm printed pin at a 400 N load.
- The counter does not hold the line. The open top and free-lifting flap are meant to let the line drop out when the thumb is released; that is untested.
- The domed caps on the back are meant to let loose line slide off; small notches and valleys between them remain.
- Never leave the counter clipped on a guideline, and never use it to pull on the line.
