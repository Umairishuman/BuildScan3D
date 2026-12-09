# FYP-1 final presentation: spoken script (8 minutes)

For the deck `docs/final-submission/FYP1-FinalPresentation-F26-115-BuildScan3D-umair.pptx` (2026-12-09). The same text is
in each slide's speaker notes. Speaking speed assumed: about 140 words a minute. Total planned: **7:40**, leaving 20 s
spare. The architecture and features (slides 7 – 10) get 3 minutes; results are kept short. Slides 24 (demo backup),
26 (references) and 28 onwards (backup) are not presented; open them only if asked.

| Slide | Presenter | Time | Running total |
|---|---|---|---|
| 1 Title | Umair | 0:10 | 0:10 |
| 2 Problem and objective | Umair | 0:20 | 0:30 |
| 3 Mid-evaluation feedback | Tayyab | 0:20 | 0:50 |
| 4 Iteration plan | Zaid | 0:10 | 1:00 |
| 5 What each of us built | Umair | 0:20 | 1:20 |
| 6 Five steps | Tayyab | 0:15 | 1:35 |
| 7 System architecture | Umair | 1:00 | 2:35 |
| 8 The 20 stages | Tayyab | 0:50 | 3:25 |
| 9 Backend | Umair | 0:35 | 4:00 |
| 10 Frontend | Zaid | 0:35 | 4:35 |
| 11 Main room | Tayyab | 0:20 | 4:55 |
| 12 Metric accuracy | Tayyab | 0:15 | 5:10 |
| 13 Construction site | Tayyab | 0:10 | 5:20 |
| 14 Mesh | Tayyab | 0:05 | 5:25 |
| 15 Featureless walls | Tayyab | 0:25 | 5:50 |
| 16 Featureless walls, result | Tayyab | 0:10 | 6:00 |
| 17 More rooms | Umair | 0:05 | 6:05 |
| 18 Processing time | Umair | 0:15 | 6:20 |
| 19 Labels and web | Zaid | 0:20 | 6:40 |
| 20 Testing | Zaid | 0:15 | 6:55 |
| 21 Form 10 | Umair | 0:05 | 7:00 |
| 22 Form 13 | Zaid | 0:05 | 7:05 |
| 23 Demo | Umair | 0:10 | 7:15 |
| 25 Conclusion | Umair | 0:20 | 7:35 |
| 27 Thank you | Umair | 0:05 | 7:40 |

If the 8 minutes include the live demo, cut slides 3, 4, 13, 14, 17, 21 and 22 to one sentence each or skip them
(about 1 minute saved) and keep the demo to the finished scan in the viewer.

---

### 1 · Title (Umair, 0:10)

Assalam-o-Alaikum. We are BuildScan 3D, project F26-115. In one sentence: we turn an ordinary Android phone video into a
measurable 3D model of a room, with no LiDAR.

### 2 · Problem and objective (Umair, 0:20)

A LiDAR scanner or a photogrammetry expert costs money and time, but almost everyone on a site has an Android phone. Our
objective is the whole chain in one command: video in, a metric, labelled 3D model out. Since the poster, the pipeline
became automatic, we built a web viewer that can measure, and we processed thirteen recordings.

### 3 · Mid-evaluation feedback (Tayyab, 0:20)

At the mid evaluation you asked for seven things. Viewer speed, file size, no hand tuning and new design diagrams are
done. Processing time is partly done: on average a minute of video now takes about 25 minutes to process, on our own GPUs.
The server and reproducibility are also partly done, and the rest of that work is in our FYP-2 plan.

### 4 · Iteration plan (Zaid, 0:10)

We planned five iterations. Two are done, and most of iteration two, which we had planned for FYP-2, is already
finished. Three iterations remain for FYP-2.

### 5 · What each of us built (Umair, 0:20)

I built the capture app and the processing server. Tayyab built the reconstruction pipeline, the automatic recipe and the
featureless-wall work. Zaid built the compression, the viewer's level of detail and measurement markers, and the CI with
621 tests.

### 6 · Five steps (Tayyab, 0:15)

The idea in five steps: capture a video with the phone's sensors, solve where the camera was, train a 3D Gaussian
Splatting model, understand the room, meaning walls, labels, a mesh and a floor plan, and view it compressed in a browser.
Now the architecture behind it.

### 7 · System architecture (Umair, 1:00)

This is the whole system in two layers. The top lane is the frontend: what people actually use. On the left, our Android
capture app. It records video together with ARCore poses and IMU data, and while you walk it shows a live quality banner
and a coverage map, so you know the recording is good enough before you leave the room. On the right, the 3D viewer in
the browser, where you sign in, open a scan and measure it.

The bottom lane is the backend, which users never see. The app uploads over Wi-Fi or a USB cable to our FastAPI server.
The server checks an upload token and starts a job, one GPU job at a time. That job is our GPU pipeline: one command,
twenty stages in four phases. When it finishes, the model is published to Cloudflare R2 storage, and the viewer streams
it from there. Let's zoom into the pipeline.

*(Click: the zoom into the 20 stages.)*

### 8 · The 20 stages (Tayyab, 0:50)

Twenty stages, all from one command, with the real minutes from our main room. Cameras: we pick sharp keyframes, solve the
camera positions with COLMAP, and use ARCore only for real-world scale and gravity. An analyzer checks every five-second
window; if the walls are too plain to match, stage four builds the camera path from the phone's gyroscope and
accelerometer instead. 3D model: Depth Anything 3 gives depth priors, and training the Gaussian Splatting model takes about
33 minutes. Understand: the room layout, labels from Grounding DINO and SAM, checked with CLIP, and a mesh. Deliver: the
web bundle, a floor plan and compression. 106 minutes in total, and the pipeline writes down every choice it made and why.

### 9 · Backend (Umair, 0:35)

Inside the server, a request passes five layers. The middleware checks the upload token and the size. The API routes take
the upload and let the app poll the status and logs. The job manager queues jobs and holds a GPU lock, because one GPU can
only run one job. The executor runs the pipeline on our GPU PC; a RunPod cloud mode exists but still runs the older recipe.
Last, the publisher uploads the result to R2, and refuses if storage would pass 9.5 gigabytes, our free-tier limit.

### 10 · Frontend (Zaid, 0:35)

The web side is a Next.js site on Vercel. Every request first passes a sign-in gate with admin and viewer roles; that is
built and tested on a branch, not yet on the live site. The pages list the scans and open the viewer and the floor plan,
and the API routes read the scan list from R2. The viewer runs in the browser with Three.js and Spark: it streams the
compressed splats, one group per label, so you can switch walls, floor or fixtures on and off, show the mesh, and measure
directly on the scan. The stored files are still public by their address; making them private is next.

### 11 · Main room (Tayyab, 0:20)

Results on our main room, which we measured with a tape. One command took the 240-second video to a web bundle in 106
minutes. On frames held out from training we get 24.6 dB PSNR. The room is 6.575 metres long in the model against 6.700 on
the tape, 1.86 percent off. SSIM is 0.82, below our own target of 0.85.

### 12 · Metric accuracy (Tayyab, 0:15)

Our target is at most five percent error. The older hand-tuned model was within 0.19 percent of the tape, and a second room
was within 2.2 to 3.3 percent of its drawing. Two later runs got the scale wrong and were rejected; we report those too.

### 13 · Construction site (Tayyab, 0:10)

This is a real building under construction. 1022 of 1023 frames were placed, the four walls closed, and the scale check
needed no correction.

### 14 · Mesh (Tayyab, 0:05)

The same scan as a mesh: the bricks, planks and the window opening come through.

### 15 · Featureless walls (Tayyab, 0:25)

Our hardest problem is plain walls. Here, normal structure from motion placed only 87 of 5,629 frames, and ARCore had lost
tracking for 64 percent of the walk. So we built a camera path from the phone's gyroscope and accelerometer, and kept each
step only if it improved the score on frames held out from training.

### 16 · Featureless walls, result (Tayyab, 0:10)

Before, the walls appeared several times; after, one clean room, with 1000 of 1004 frames confirmed by the pipeline alone.
It is one recording, so we call it promising, not solved.

### 17 · More rooms (Umair, 0:05)

In total thirteen recordings and about 190 runs, from classrooms to a lecture hall.

### 18 · Processing time (Umair, 0:15)

Training and camera solving take most of the time. We cut training from 42 to 28 minutes, and camera solving on one scan
from 167 to 17 minutes. Our 15-minute target was set for an RTX 4090, which we have not been able to test on.

### 19 · Labels and web (Zaid, 0:20)

Labels: 15 of 15 detections were correct in the main room, though that is also the room we tuned on. Our web files are 92
percent smaller than the trained model, and the .sog format saves another 18 to 28 percent. Level of detail halves the
frame time on a laptop. Eight scans are live on our site.

### 20 · Testing (Zaid, 0:15)

621 automated tests pass in CI. What is still open we list ourselves: one featureless recording, a scale that moved 12
percent between two runs of one scan, and the full phone-to-server-to-viewer run and a phone browser are not tested yet.

### 21 · Form 10 (Umair, 0:05)

This is our register of the panel's points; the partly done items are part of the FYP-2 plan.

### 22 · Form 13 (Zaid, 0:05)

The tools and AI we used. No tool does the core work for us; we set the goals, made every decision and recorded the rooms.

### 23 · Demo (Umair, 0:10)

In the demo we show a recorded run, because one run takes 42 to 112 minutes, and then finished scans live in the viewer,
including measuring a real object.

### 25 · Conclusion (Umair, 0:20)

So: one command turns a phone video into a measurable 3D model, within five percent wherever we checked. For FYP-2 we set
three gates: by week 3 a phone recording reaches the viewer with no manual step; by week 7, five new taped rooms within
five percent; and by week 10, five users outside the team completing at least 90 percent of the tasks.

### 27 · Thank you (Umair, 0:05)

Thank you. We are happy to take your questions.
