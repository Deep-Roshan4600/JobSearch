"""A tiny job matcher using only Python's standard library."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
import os
import re

ROOT = Path(__file__).parent
STOP_WORDS = {"a", "an", "and", "at", "for", "in", "of", "or", "the", "to", "with", "skills", "experience", "interested", "interest", "good", "strong"}


def words(text):
    """Convert text to lowercase words and remove common filler words."""
    return set(re.findall(r"[a-z0-9+#.]+", text.lower())) - STOP_WORDS


def load_jobs():
    """Read the sample jobs from the JSON data file."""
    return json.loads((ROOT / "jobs.json").read_text(encoding="utf-8"))


def rank_jobs(profile, jobs):
    skills = words(profile.get("skills", ""))
    interests = words(profile.get("interests", ""))
    preferred_location = profile.get("location", "").strip().lower()
    ranked = []

    for job in jobs:
        searchable_text = " ".join([job["title"], job["description"], *job["skills"]])
        job_words = words(searchable_text)
        skill_hits = sorted(skills & job_words)
        interest_hits = sorted(interests & job_words)
        location_match = bool(preferred_location) and preferred_location in job["location"].lower()

        # A supplied location is a filter. Hide jobs with no matching criteria.
        if preferred_location and not location_match:
            continue
        if not skill_hits and not interest_hits and not location_match:
            continue

        skill_score = round(65 * len(skill_hits) / max(1, len(skills)))
        interest_score = min(25, 5 * len(interest_hits))
        location_score = 10 if location_match else 0
        score = min(100, skill_score + interest_score + location_score)

        reasons = []
        if skill_hits:
            reasons.append("Your matching skills: " + ", ".join(skill_hits))
        if interest_hits:
            reasons.append("Related interests: " + ", ".join(interest_hits))
        if location_match:
            reasons.append("Matches your location filter")

        ranked.append({**job, "score": score, "reasons": reasons})

    return sorted(ranked, key=lambda item: (-item["score"], item["title"]))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if urlparse(self.path).path != "/api/match":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            profile = json.loads(self.rfile.read(size) or b"{}")
            body = json.dumps({"jobs": rank_jobs(profile, load_jobs())}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (ValueError, OSError, KeyError, TypeError) as error:
            self.send_error(400, str(error))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    host = "0.0.0.0" if "PORT" in os.environ else "127.0.0.1"
    print(f"JobFit Lite running at http://localhost:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
