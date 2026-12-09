# The 20 pipeline stages, in simple words

What happens to a phone video, step by step, from the moment the server gets it until it can be opened in the browser.
One command runs all of it (`scripts/run_full.sh`). The minutes are from our main room (run R-136, 240-second video,
RTX 3070); 106.1 minutes in total.

**Two words you need first:**

- **Keyframe**: one picture taken out of the video. A 240 s video has about 7,200 pictures; we keep about 1,000.
- **Gaussian Splatting (3DGS)**: our way of storing a 3D room. Instead of triangles, the room is made of hundreds of
  thousands of tiny coloured, see-through blobs ("Gaussians", "splats"). Looked at together from any angle, they look
  like a photo of the room.

**Before stage 1: the capture check (seconds).** A quick look at whether the recording can be used at all: is there a
video, does it play, is it not black, are there camera positions from ARCore, is there disk space. If not, the run stops
straight away with the reason, instead of failing after an hour.

---

## Phase 1: CAMERAS (32.9 min)

*Goal: for every keyframe, find out exactly where the phone was and which way it pointed.*

### 1. select: pick the sharp pictures (2.1 min)
**What:** choose about 1,000 good pictures out of the video.
**How:** we look at small groups of 6 – 7 frames in a row and keep the sharpest one of each group. The phone's gyroscope
tells us how fast the phone was turning at each frame; turning fast means blur, so we prefer frames where the phone was
still. A sharpness score on the image itself breaks ties.

### 2. sfm: find where the camera was (28.4 min)
**What:** "Structure from Motion". Work out the camera position for every keyframe, and a rough 3D point cloud.
**How:** the program COLMAP finds small recognisable spots (corners, edges, patterns) in every picture and matches the same
spots across pictures. If a spot is seen from three positions, both the spot's 3D position and the camera positions can
be calculated, like triangulating with two eyes. Then we line the result up with ARCore's path. **ARCore is used only for
real-world size (metres) and for which way is down (gravity)**, not for the camera positions themselves, because ARCore
sometimes jumps without telling us. This is the slowest step after training; on the lab PC we built a COLMAP that runs on the GPU to speed it up.

### 3. analyze: check how good it went (under 0.1 min)
**What:** a health check of the camera result.
**How:** the recording is cut into 5-second pieces. Each piece is marked "textured" (fine), "weak", "featureless" (plain
wall, nothing to match) or "hole" (no camera placed). From that the pipeline decides the route: normal, or the sensor route
of stage 4. Every choice is written into a file (`auto.json`) with the reason.

### 4. sensor: camera path from the phone's sensors (only when stage 2 fails)
**What:** our solution for plain walls. Skipped in the main room ("skip"), because the walls there had enough detail.
**How:** when the pictures give nothing to match, we use the phone's motion sensors instead. The gyroscope tells how the
phone turned, the accelerometer how it moved, and we follow small dots through the video to connect neighbouring frames.
We also correct the gyroscope's error (bias) and close loops: when the phone comes back to a place it saw before, the
path is pulled together so the room doesn't appear twice.

### 5. densify: add pictures where it is weak (2.3 min)
**What:** in the weak 5-second pieces, add some of the video frames we skipped in stage 1.
**How:** the extra frames see the walls from slightly different angles, which helps training. Their positions are filled
in from the neighbouring keyframes and the gyroscope. In the main room, 5 of 48 pieces got extra frames (94 frames).

### 6. export: hand over to training (under 0.1 min)
**What:** convert the pictures and camera positions into the file format the training program (nerfstudio) reads.
**How:** just writes a list of pictures with their camera position and lens settings. Nothing is calculated.

---

## Phase 2: 3D MODEL (53.0 min)

*Goal: build the 3D room out of splats.*

### 7. prior: guess the depth of every picture (1.9 min)
**What:** for each keyframe, an estimate of how far away every pixel is.
**How:** an AI model, **Depth Anything 3**, looks at one picture and guesses the distance to everything in it. Its guess
has no true scale, so we stretch it to fit the real 3D points from stage 2. Pixels the model is unsure about are dropped.
These depth maps are used later to keep walls flat and in the right place ("depth priors").

### 8. init: starting points (17.5 min)
**What:** a dense first 3D point cloud, so training does not start from nothing.
**How:** COLMAP's dense matching (PatchMatch) runs on a subset of the pictures at low resolution and gives depth for many
more pixels than stage 2. These points are coloured from the pictures, put into metres, and thinned out. Each point becomes
one starting splat. (This used to take 2 hours on all frames; the fast version takes minutes.)

### 9. train: build the 3D model (32.9 min)
**What:** the main step. Move, resize and recolour the splats until the model looks like the photos.
**How:** 15,000 rounds. In each round the program draws the model from one keyframe's camera position, compares it with the
real photo, and adjusts the splats to make the difference smaller. Extra rules help it: the depth from stage 7 (walls at
the right distance), flat surfaces stay flat, a blur model (some photos are blurry, so it doesn't copy the blur), and small
corrections of the camera positions. Result for the main room: about 637,000 splats.

### 10. ply: save the model (0.8 min)
**What:** save the finished model as one file (`splat.ply`), in metres, with "up" pointing up.
**How:** just exports it from the training program.

---

## Phase 3: UNDERSTAND (20.0 min)

*Goal: know what is in the room: walls, floor, ceiling, doors, switches, and a solid surface.*

### 11. layout: find the walls, floor and ceiling (4.2 min)
**What:** the room's shape: every wall (any number, any angle), floor height, ceiling height, corners, room size.
**How:** we draw the model's depth from many camera positions and look for flat areas. Flat areas that stand upright are
walls, flat areas lying down are floor (lowest) or ceiling (highest). Seen from above, the walls become lines, and where
two lines meet is a corner. That gives the room length (6.575 m in the main room) and height.

### 12. sem2d: find objects in the pictures (13.3 min)
**What:** find doors, windows, light switches, sockets, lights, AC units and so on in the 2D pictures.
**How:** two AI models. **Grounding DINO** gets a text list ("door, window, light switch, socket, ...") and draws a box
around anything that matches; we did not have to train it on our rooms. **SAM** then turns each box into an exact outline
(mask). The pictures are turned upright first, because the phone records them sideways.

### 13. sem3d: put the labels onto the 3D model (0.3 min)
**What:** give every splat a label: wall, floor, ceiling, door, switch, ...
**How:** voting. For every picture with outlines, we check which splats are visible on that spot; each gets one vote for
that label. A splat becomes, say, "socket" only if enough pictures agree. Walls, floor and ceiling come from the layout of
stage 11.

### 14. verify: double-check small objects (0.2 min)
**What:** a second opinion on switches and sockets, because small things are easy to confuse (a bottle label can look like
a switch).
**How:** another AI model, **CLIP**, looks at close-up crops of each candidate and scores how much it looks like an
electrical plate compared with other things. Candidates that don't convince it are rejected.

### 15. sem3d2: label again with the verdicts (0.2 min)
**What:** the final labels.
**How:** the same as stage 13, now leaving out the candidates stage 14 rejected.

### 16. mesh: a solid surface (0.5 min)
**What:** turn the cloud of splats into a normal 3D surface made of triangles (a "mesh"), like in a 3D game.
**How:** the model's depth is drawn from many camera positions and fused into one volume (TSDF fusion); the surface of that
volume becomes the mesh, and small loose pieces are removed. Main room: about 1.84 million triangles.

### 17. meshlabels: labels on the mesh (1.3 min)
**What:** colour the mesh by label (floor, walls, fixtures, other) and make a small version for the web (`.glb`).
**How:** each triangle takes the label of the nearest labelled part: on a wall plane means wall, near a socket splat
means socket, and so on.

---

## Phase 4: DELIVER (0.7 min)

*Goal: a package the web viewer can open fast.*

### 18. web: the web bundle (0.1 min)
**What:** the folder the viewer opens.
**How:** the splats are split into groups by label (floor, ceiling, walls, openings, electrical, other), so the viewer can
show or hide each group. A small file (`scan.json`) carries the room facts: floor area, ceiling height, walls, and where
each fixture is. The mesh goes in too.

### 19. plan: the floor plan (under 0.1 min)
**What:** a 2D drawing of the room seen from above, with lengths.
**How:** drawn from the walls of stage 11: walls with their lengths, doors and windows as gaps, fixtures as marks, room
height and floor area in the title. Saved as an image (SVG) and as a CAD file (DXF) that architects' software opens.

### 20. webc: compress for the web (0.6 min; 37 s in R-185)
**What:** make the splat files much smaller, so they load fast on a phone or slow internet.
**How:** each group is re-encoded in the **.sog** format on the GPU. The web files are about 92 % smaller than the trained
model, and .sog saves another 18 – 28 % on top. The bundle is then ready to upload to online storage (Cloudflare R2), and
the web viewer streams it from there.

---

## If someone asks

- **Which stages can stop the run?** Stages 1 – 10 and stage 18 (web). Every other stage has a fallback: if it fails,
  the run goes on without that part and writes a warning.
- **Why is it 20 and the slide says one command?** `run_full.sh` runs all 20 in order; you can also restart from any
  stage (`--from train`) without redoing the earlier ones.
- **Where do the minutes come from?** Run R-136 in `docs/progress/TRAINING.md` (`timing.json` and `stages.tsv` of that
  run). Stage 20 was added later; its time is from R-185 on the same model.
