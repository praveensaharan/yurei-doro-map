# server/: the site and its JSON API on Cloud Run

One small container serves the static site (the same files GitHub Pages serves) and a read-only API.
Nothing is stored and there is no AI. Lookups use POST, so coordinates stay out of URLs and request logs.

## Run locally

```sh
pip install -r server/requirements.txt
uvicorn server.app:app --port 8080
# http://localhost:8080/          the site
# http://localhost:8080/api/docs  the API, with a form to try each call
```

## API

| Call | What it answers |
|---|---|
| `POST /api/plot` `{"lat": 34.7108, "lon": 137.7261}` | Is this spot inside a planned road? If so: the route, decision year and years since, built share (estimate), the Article 53 building limits and contact, the building standing there (use, storeys, share inside the line, residents estimate, whether it fits the limits), and when the route would be finished at the pace so far. If not: the nearest planned road and its distance. `city` (13106, 14150, 22130) is optional |
| `GET /api/routes/22130` | Every route in a city: decision year, width, length, built share, city figure, buildings and residents on the line, outlook |
| `GET /api/cities` | The covered cities with their headline figures and the check against each city's own table |
| `GET /api/health` | Status |

## Deploy (Google Cloud Run)

```sh
gcloud auth login --no-launch-browser
gcloud config set project <PROJECT_ID>
gcloud run deploy yurei-doro-map --source . --region asia-northeast1 --allow-unauthenticated
```

`--source .` builds the Dockerfile with Cloud Build. `.gcloudignore` leaves out `pipeline/` and `.git`. To refresh the
data, rerun `python -m pipeline.run`, then deploy again.
