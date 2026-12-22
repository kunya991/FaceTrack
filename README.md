# FaceTrack

**Employee sign-in and shift reporting** · Python, Django, SQLite, OpenCV, DeepFace

[Watch the 69-second walkthrough](FaceTrack.mp4) · [Run the demo](#run-the-demo)

[![Shift report for three fictional employees](report.png)](FaceTrack.mp4)

## The problem

Employees need a quick way to sign in. Administrators need to approve new accounts and review attendance. A sign-in timestamp alone cannot tell them how long someone worked, especially when a shift crosses midnight.

## My contribution

I built the Django prototype, connected the browser camera to a Python verification workflow, and implemented separate employee and administrator views. I integrated the pretrained Facenet512 model through DeepFace. I also separated the shift calculation from the recognition code so I could test timekeeping without using employee photos.

## How sign-in works

1. **Enrollment.** An employee submits a photo. A Django administrator reviews the registration before the account becomes eligible for matching.
2. **Verification.** The browser sends a frame to the local Django server. OpenCV decodes it. DeepFace checks for a single face and runs an anti-spoofing check. Facenet512 compares the face against approved reference photos.
3. **Access.** A successful match starts a worker session and creates a LoginRecord in SQLite. Employees see their own tasks. Administrators can filter the sign-in log by date and assign tasks.

## A night shift in the demo

The isolated demo simulates sign-in and uses fictional employees. A shift starts at 22:00 on April 12 and ends at 06:00 on April 13. That gives **8 hours**. A second shift adds 8 hours 30 minutes. The report totals **16 hours 30 minutes** and leaves an open shift out of the total.

The calculator uses full timestamps. A missing end returns None, while equal timestamps return zero. Reversed timestamps raise ValueError. Timezone-aware timestamps are converted to UTC before subtraction.

## Evidence and limits

Across the two versions, 22 tests cover registration, approval, access boundaries, shift arithmetic and the demo walkthrough. Successful login tests use a simulated match. The prototype stores sign-in events only. The demo illustrates clock-out and reporting without writing to the employee database.

The prototype checks reference photos sequentially, so a larger roster can increase latency. Lighting, camera angle and image quality may affect matching. False acceptance and rejection rates and resistance to spoofing have not been measured. Production use would require a separate evaluation and a policy for consent, retention and deletion of biometric data.

## Run the demo

This repository contains the standalone simulation and shift calculator. The original camera application, model weights, photos and employee database are excluded. The demo interface is in Russian.

Use Python 3.10 or 3.11. On Windows, run these commands in PowerShell.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.\.venv\Scripts\python.exe -m django runserver 127.0.0.1:8001 --settings=demo.settings --noreload
```

Open the [guided walkthrough](http://127.0.0.1:8001/story/) or [choose a scenario](http://127.0.0.1:8001/). The demo needs no camera or credentials.

## Run the 12 included tests

```powershell
.\.venv\Scripts\python.exe -m unittest zhans.test_shifts
.\.venv\Scripts\python.exe -m django test demo --settings=demo.settings
```

The other 10 tests cover the private Django application.
