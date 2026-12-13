# csc418-a3-tests

**CSC418 Assignment 3 — Selenium test repository**

20 headless-Chrome Selenium tests that run against the PHP web app in
[`csc418-a3-webapp`](https://github.com/StepUpSol/csc418-a3-webapp).

The Jenkins pipeline in the app repo clones this repo, builds the test image,
and runs it against `http://localhost:8080` on the Jenkins host.

## Files

- `test_webapp.py` — the 20 `unittest.TestCase` test methods
- `requirements.txt` — only `selenium`
- `Dockerfile` — `python:3.12-slim` + `chromium` + `chromium-driver`

## Run locally

```bash
docker build -t a3-tests .
docker run --rm -e APP_URL=http://host.docker.internal:8080 a3-tests
```

## Author

Umar Shafqat — FA23-BDS-031
