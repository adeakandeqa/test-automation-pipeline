# CI/CD Test Automation Portfolio

![Tests](https://github.com/YOUR_GITHUB_USERNAME/cicd-test-portfolio/actions/workflows/tests.yml/badge.svg)

UI and API tests for a small to-do web app, run automatically in **GitHub Actions** and **Jenkins**.

The app runs in Docker, the tests use **Python, pytest and Playwright**, and every run publishes an HTML report, JUnit results, and screenshots plus traces for any failed test.

## What this project shows

| Skill | Where |
|---|---|
| UI tests with the Page Object Model | `tests/pages/`, `tests/test_login.py`, `tests/test_todos_ui.py` |
| API tests (status codes, validation, auth) | `tests/test_api.py` |
| Data-driven tests | `@pytest.mark.parametrize` in login and API tests |
| Independent tests (clean state before every test) | `reset_app_state` fixture in `tests/conftest.py` |
| Config from environment variables, no hard-coded secrets | `tests/conftest.py`, CI secrets |
| App under test started in the pipeline | `docker-compose.yml` with health check |
| Smoke vs full suites | pytest markers: `smoke`, `ui`, `api` |
| GitHub Actions pipeline | `.github/workflows/tests.yml` |
| Jenkins declarative pipeline | `Jenkinsfile` |
| Failure evidence (report, screenshot, Playwright trace) | `test-results/` artifacts |

## Project structure

```
app/                      Demo Flask app (the system under test) + its Dockerfile
tests/
  conftest.py             Fixtures: base URL, credentials, logged-in API client, data reset
  pages/                  Page objects
  test_login.py           UI: login, logout, access control
  test_todos_ui.py        UI: add, complete, delete to-dos
  test_api.py             API tests
docker-compose.yml        Starts the app (and optionally the test runner)
Dockerfile.tests          Test runner image (Playwright + browsers)
.github/workflows/        GitHub Actions pipeline
Jenkinsfile               Jenkins pipeline
jenkins/                  Run Jenkins locally in Docker for practice
```

## Run it locally

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) and Python 3.12+.

**Option A: tests on your machine (best while writing tests)**

```bash
docker compose up -d --build --wait app        # start the app at http://localhost:5000

python -m venv .venv
source .venv/bin/activate                      # Windows: .venv\Scripts\activate
pip install -r requirements-test.txt
playwright install chromium

pytest                                         # full suite
pytest -m smoke                                # only smoke tests
pytest --headed --slowmo 500                   # watch the browser
```

**Option B: everything in Docker (exactly what Jenkins runs)**

```bash
docker compose --profile tests run --rm tests            # full suite
docker compose --profile tests run --rm tests -m smoke   # smoke only
docker compose --profile tests down
```

Open `test-results/report.html` to see the report. To see a failed test step by step, run `playwright show-trace test-results/artifacts/<test-name>/trace.zip`.

Demo login: `demo` / `demo123`

## How the pipelines run

| Trigger | GitHub Actions | Jenkins |
|---|---|---|
| Pull request | Smoke tests | – |
| Push to `main` | Full suite | – |
| Nightly (02:00) | Full suite | Full suite |
| Manual | Choose smoke or full | Choose smoke or full (`SUITE` parameter) |

Both pipelines:
1. Start the app with `docker compose up --wait`, which waits until the health check passes.
2. Run pytest, retrying a failed test once (`--reruns 1`). Reruns show in the report, so flaky tests stay visible.
3. Publish the HTML report, JUnit XML, screenshots and traces, even when tests fail.
4. Tear down the containers.

### Set up GitHub Actions

1. Create a new **public** repository called `cicd-test-portfolio` on GitHub and push this folder to it:
   ```bash
   git init
   git add .
   git commit -m "Test automation project with CI pipelines"
   git branch -M main
   git remote add origin https://github.com/YOUR_GITHUB_USERNAME/cicd-test-portfolio.git
   git push -u origin main
   ```
2. Open the **Actions** tab and watch the first run.
3. Replace `YOUR_GITHUB_USERNAME` in the badge at the top of this README.
4. Optional: add `TEST_USER` and `TEST_PASSWORD` under **Settings → Secrets and variables → Actions**. Without them, the pipeline uses the demo values.
5. Download the report from the run's **Artifacts** section.

### Set up Jenkins (locally, in Docker)

```bash
cd jenkins
docker compose up -d --build
docker compose exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

1. Open http://localhost:8080, paste the password, and install the suggested plugins.
2. **Manage Jenkins → Credentials → System → Global credentials → Add credentials**: kind *Username with password*, ID `todo-test-user`, username `demo`, password `demo123`.
3. **New Item → Pipeline**. Under *Pipeline*, choose **Pipeline script from SCM → Git**, enter your repository URL, set the branch to `*/main` and the script path to `Jenkinsfile`.
4. Click **Build Now**. The first run only registers the `SUITE` parameter; after that, use **Build with Parameters**.
5. Open the build to see **Test Result** (from JUnit) and the archived HTML report.

Test failures mark the build **UNSTABLE** (yellow). A broken run, such as the app not starting, marks it **FAILURE** (red), so you can tell "the product has a bug" apart from "the pipeline is broken".

## Design decisions

- **Each test resets the data first.** Tests never depend on each other or on run order, which is essential once tests run in parallel or are retried.
- **Stable selectors (`data-testid`).** Tests don't break when text or styling changes.
- **API for setup, UI for behaviour.** `test_todo_created_via_api_shows_in_ui` creates data through the API, which is fast, then checks it in the UI.
- **Playwright's auto-waiting assertions (`expect`)**, with no `sleep()`. The timeout is raised slightly for slower CI machines.
- **Test-only reset endpoint**, enabled only through `ENABLE_TEST_RESET=true`, so it never exists in production.
- **Evidence kept only on failure.** Traces, screenshots and videos are saved for failed tests only, which keeps artifacts small.

## Ideas to extend it

- Run the suite in parallel with `pytest-xdist` (`-n auto`). This needs one app per worker or per-worker test data.
- Add Firefox and WebKit as a matrix in GitHub Actions.
- Publish an Allure report to GitHub Pages.
- Add an accessibility check with `axe-playwright-python`.
- Add a GitLab CI version (`.gitlab-ci.yml`).
