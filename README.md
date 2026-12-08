# JobFit Lite

A small beginner project that matches sample jobs to a candidate's skills, interests, and location.

## Project files

- `index.html` — page structure and form
- `style.css` — page appearance
- `app.js` — browser behavior: saves the profile, calls the backend, and displays results
- `server.py` — local web server and job matching API
- `jobs.json` — sample job listings
- `requirements.txt` — Python packages (none are needed)

## Run locally

Install Python 3, open a terminal in this folder, and run:

```powershell
python server.py
```

Open <http://localhost:8000>. Stop the server with Ctrl+C.

## Matching overview

The Python backend compares lowercase words from the profile with each job's title, description, and skills. It filters out unrelated jobs, applies a location filter if supplied, calculates a simple weighted score, and returns the results. The browser displays each match and its reasons. This is keyword matching, not an LLM.

## Deploy on Render

Upload the contents of this folder to a GitHub repository. In Render, create a **Web Service** from that repository, select Python, set the build command to `pip install -r requirements.txt`, and the start command to `python server.py`. The server reads Render's `PORT` setting when deployed.
