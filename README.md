# AI Traffic Management System

A Flask-based prototype for viewing traffic-management pages and controlling demo traffic-signal states. It includes a camera directory, a dashboard for recent vehicle counts, and basic account registration and login.

## Features

- Home page and camera directory with location filtering.
- Traffic-signal page with demo manual states and emergency-priority controls.
- Dashboard that reads recent vehicle counts from a local SQLite database.
- Vehicle-detection helper using OpenCV and Ultralytics YOLO.
- Health-check endpoint at `/health`.

The camera feed is currently disabled. Signal changes are held in memory, and the dashboard displays data only when traffic counts have been added to the local database.

## Run locally

Install Python, then install the dependencies and start the Flask app:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). On Windows, `start.bat` can be used to start the app and open it in a browser.

The app creates `database.db` in the project directory on startup. Set the `FLASK_SECRET_KEY` environment variable to a secure value when running outside local development.

## GitHub Pages preview

The repository deploys a static preview to GitHub Pages from the `main` branch. The expected site URL is `https://talalazeem.github.io/traffic-system/`.

GitHub Pages serves static files only. The preview does not run the Flask server, login, database, or backend signal controls.

## Project files

- `app.py` — Flask routes, authentication, signal controls, and database setup.
- `home.html`, `cameras.html`, `signals.html`, `login.html` — primary page templates.
- `templates/dashboard.html` — traffic statistics dashboard.
- `traffic_analysis.py` — traffic-density and signal-timing helper functions.
- `vehicle_detection.py` — YOLO-based vehicle-detection helper.
- `requirements.txt` — Python dependencies.
