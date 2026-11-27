# PharmAssist

PharmAssist is a pharmaceutical intelligence application with a React/Vite frontend, a FastAPI backend, CrewAI agents using Gemini, Clerk authentication, and MongoDB persistence. It combines market, trade, patent, clinical, internal-document, and web intelligence with PDF reports and voice interaction.

## Repository layout

```text
pharmassist/                 # Git repository root; run Git commands here
├── backend/
│   ├── app/                # API, agents, configuration, and services
│   ├── dummyData/          # Bundled data used by tools
│   ├── mockData/           # Bundled example agent payloads
│   ├── tests/
│   ├── .env.example        # Backend configuration template
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── .env.example        # Public frontend configuration template
│   ├── package.json
│   └── package-lock.json
└── docker-compose.yml      # Currently starts the backend only
```

The parent `Pharm_Assist/` directory on the original machine is a workspace, not this project's Git root. A normal clone places this README directly at the cloned repository root.

## Prerequisites

- Git.
- Python 3.12 for the commands below. The original workspace has a Python 3.12.4 environment; other Python versions have not been validated by this guide.
- Node.js satisfying `^20.19.0 || >=22.12.0`, as required by the locked Vite packages, and npm.
- A running MongoDB server or MongoDB Atlas deployment.
- Your own Gemini and Clerk credentials, plus internet access for authentication, model calls, and live data sources.
- Playwright Chromium for PDF generation; Linux also needs its browser system libraries.
- Docker with Compose if using the optional container setup.

## Clone and configure your own copy

Fork the repository if you want to push changes to your own GitHub account. Replace `YOUR_GITHUB_USERNAME` and `YOUR_REPOSITORY` throughout this guide.

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git pharmassist
cd pharmassist
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

On Windows PowerShell, use `Copy-Item backend/.env.example backend/.env` and `Copy-Item frontend/.env.example frontend/.env` instead of `cp`.

Only copy the templates for a new setup; preserve an existing `.env` file if it already contains your configuration. Edit both new files and replace every `replace_with_...` placeholder before starting the application.

### API keys and environment variables

| Variable | File | Required / purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | `backend/.env` | Required for Gemini analysis, planning, and agents. Create your own key in [Google AI Studio](https://aistudio.google.com/apikey); see the [Gemini key guide](https://aistudio.google.com/docs/api-key). |
| `GEMINI_MODEL` | `backend/.env` | Set explicitly to a model ID available to your project. Use the bare ID; the backend adds `gemini/`. If omitted, the code currently defaults to `gemini-3.6-flash`; check availability rather than relying on that default. |
| `CLERK_PUBLISHABLE_KEY` | `backend/.env` | Required to locate Clerk's signing keys for token verification. Copy it from your application's [Clerk dashboard](https://dashboard.clerk.com/). |
| `CLERK_SECRET_KEY` | `backend/.env` | Used for server-side Clerk user-profile lookups. Supply it for the full authenticated application. Keep it private. |
| `VITE_CLERK_PUBLISHABLE_KEY` | `frontend/.env` | Required for the frontend to start. Must equal the backend publishable key and belong to the same Clerk application as the secret key. |
| `MONGO_URI` | `backend/.env` | Database connection string, not an API key. Defaults to `mongodb://localhost:27017`. For Atlas, use your own URI, database user, and network access configuration. |
| `MONGO_DB_NAME` | `backend/.env` | Optional database name; defaults to `pharmassist_db`. Choose a separate name for independent environments. |
| `MONGO_CHAT_COLLECTION` | `backend/.env` | Optional session collection; defaults to `chat_sessions`. |
| `FRONTEND_URL` | `backend/.env` | Browser origin allowed by CORS. Use `http://localhost:5173` locally and your frontend's HTTPS origin when deployed. |
| `VITE_API_URL` | `frontend/.env` | Backend base URL. Use `http://localhost:8000` locally, your backend HTTPS URL when deployed, or `/api` with a correctly configured proxy. |
| `OPENAI_API_KEY` | `backend/.env` | Optional; used only for backend audio transcription via OpenAI Whisper. Gemini analysis and browser speech recognition do not need it. |

Values prefixed with `VITE_` are included in the browser bundle. Put only public configuration there. Real `.env` files are ignored by Git; the committed `.env.example` files contain placeholders only.

No IQVIA, Statista, ClinicalTrials.gov, patent, or COMTRADE API key is read by the current application code. Some tools use bundled JSON or example/fallback data and some access public websites. Adding a key alone does not turn those tools into licensed live-data integrations. Reddit support also contains literal credential placeholders in `backend/app/agents/web_intelligence_agent/tools/forum_fetcher.py`; setting `REDDIT_CLIENT_ID` or `REDDIT_CLIENT_SECRET` alone will not configure it without a code change.

### Changes needed after cloning

1. Replace the backend Gemini, model, Clerk, and MongoDB configuration with your own values.
2. Set the frontend Clerk publishable key to match the backend. Configure your own Clerk application's sign-in options and deployment domains as needed.
3. Start MongoDB before the API. For [MongoDB Atlas](https://www.mongodb.com/docs/get-started/), create a database user, permit the backend machine's network access, and copy its connection URI into `MONGO_URI`. URL-encode special characters in database credentials inside a URI.
4. Set `FRONTEND_URL` and `VITE_API_URL` for the machine or deployment you are using. In a browser on another machine, `localhost` refers to that browser's machine; use a backend address it can reach.
5. If deploying with Vercel's `/api` proxy, replace the existing hard-coded backend destination in `frontend/vercel.json` with your own backend URL, and set `VITE_API_URL=/api`. For direct API access, set `VITE_API_URL` to your backend's HTTPS URL and configure CORS accordingly.
6. Keep `backend/dummyData/` and `backend/mockData/` with the source. Replacing them with your own data or live integrations requires preserving the expected schemas.
7. Set your fork or new repository as Git's `origin` before pushing; see the commands below.

For a standard local setup, configuration is in the two `.env` files; the application resolves its data paths relative to the backend directory. You do not need to replace the original author's filesystem paths in the source.

## Run locally

### 1. Prepare the backend

From the repository root, on macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m playwright install chromium
```

On Windows PowerShell, create and activate the environment before entering `backend`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -m playwright install chromium
```

On Linux, use `python -m playwright install --with-deps chromium` to also install browser libraries; installing system packages may require administrator privileges. Install Chromium after installing requirements so its version matches the installed Playwright package.

MongoDB must already be reachable at `MONGO_URI`. Startup connects to the database and creates indexes; an unreachable database prevents the API from starting. The bundled JSON files do not replace MongoDB session persistence.

Start the API from `backend/`, with the virtual environment active:

```bash
python -m uvicorn app.api.main:app --reload --host 127.0.0.1 --port 8000
```

- API: `http://localhost:8000`
- Interactive API documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

The backend's `package.json` contains a separate `pdfjs-dist` dependency, but the Python startup command above does not invoke Node. The frontend installs its own PDF viewer dependency.

### 2. Start the frontend

Open a second terminal at the repository root:

```bash
cd frontend
npm ci
npm run dev -- --host localhost --port 5173 --strictPort
```

Open `http://localhost:5173` and sign in using your configured Clerk application. `npm ci` installs the committed lockfile without re-resolving package versions. Restart Vite after changing frontend environment variables; deployed Vite builds must be rebuilt for those changes to take effect.

### 3. Verify the setup

With the API running:

```bash
curl http://localhost:8000/health
```

Expected response: `{"status":"healthy"}`. This checks that the API responds; it does not validate model access or every external integration. Verify Clerk sign-in, create a session, run an analysis, and generate a PDF to check the complete workflow.

From `backend/`, with the virtual environment active, run the existing unit tests:

```bash
python -m pip install pytest
python -m pytest tests -v
```

From `frontend/`, check the production build and lint rules:

```bash
npm run build
npm run lint
```

These are verification commands, not a claim that a fresh installation or all checks have passed on every operating system.

## Optional Docker backend

The current Compose file enables only the backend. It does not start MongoDB, and its frontend service is commented out. Start the frontend separately using the instructions above.

Before running Compose, configure `backend/.env` with a database URI reachable **from the container**. `localhost` inside the backend container refers to that container. Use an Atlas URI, a database service on a shared Docker network, or an appropriate host address. Docker Desktop commonly provides `host.docker.internal` for a host database; Linux host access may need an explicit host-gateway mapping.

From the repository root:

```bash
docker compose up --build backend
```

Stop it from another terminal with `docker compose down`.

The Dockerfile uses a Playwright 1.48.0 base image while Python requirements allow newer Playwright releases. If PDF generation reports a missing browser executable, align the image version with the installed package or install Chromium for that package during the image build. The current Dockerfiles also permit `.env` in their build contexts, so review that before publishing container images; `.gitignore` does not control Docker's copied files.

## Reproduce the setup on another system

Use the same Git commit, runtime versions, dependency versions, environment variable names, and data schemas:

1. Clone the repository and check out the desired commit (`git checkout COMMIT_SHA`). Record the source revision with `git rev-parse HEAD`.
2. Recreate the virtual environment on the destination machine; do not copy `.venv`, `.vnev`, or `node_modules` across machines. Install Python dependencies and the matching Playwright browser as shown above.
3. Use `npm ci` with the committed frontend `package-lock.json`. Record `node --version`, `npm --version`, and `python --version` for a validated installation.
4. Copy the `.env.example` templates and enter credentials for the destination environment. Use the same accessible Gemini model ID when comparing runs.
5. Start MongoDB with the expected database settings. A new database is enough for new sessions; previous chats, users, and sharing records require a separate authorized database migration or restore. They are not stored in Git.
6. Keep the bundled fixtures and run the health, sign-in, analysis, PDF, test, and build checks above.

**Current limitation:** most backend requirements use minimum versions (`>=`), and there is no committed Python dependency lockfile. Fresh installations can therefore resolve different versions or encounter dependency conflicts. The existing `openai` and `litellm` pins also need to remain compatible with the resolved CrewAI release. The current Docker build installs those same unpinned requirements, so Docker alone does not guarantee an identical dependency set.

After obtaining and validating a working backend environment, a maintainer can record its exact installed packages from `backend/`:

```bash
python -m pip check
python -m pip freeze > requirements.lock.txt
```

Review and commit that snapshot only after confirming the application and tests work. Future machines can then install it with `python -m pip install -r requirements.lock.txt`. A freeze snapshot is not a universal cross-platform lock: validate it on each target OS/CPU, or pin the runtime, image, and dependencies for a consistent container platform. Resolve installation conflicts in a clean environment rather than using `--no-deps` to bypass them.

Identical dependencies also do not guarantee identical analysis outputs: live websites, external data, model availability, and generated model responses can change. Preserve permitted input fixtures and record the model and query when comparing results. There is no complete offline mode enabled by these environment templates.

## Common setup problems

| Symptom | What to check |
| --- | --- |
| Frontend says the Clerk key is missing | Set `VITE_CLERK_PUBLISHABLE_KEY` in `frontend/.env`, then restart Vite. |
| API returns authentication errors | Match the frontend and backend Clerk application/keys; sign in again. |
| MongoDB connection fails during startup | Start the database; check URI, database credentials, Atlas network access, and container networking. |
| Gemini returns authentication or model errors | Check `GEMINI_API_KEY`, model access, quota, and the bare `GEMINI_MODEL` ID. |
| Browser requests fail with CORS/network errors | Check `VITE_API_URL`, `FRONTEND_URL`, API reachability, and HTTPS for deployed services. |
| PDF generation cannot find Chromium | Run `python -m playwright install chromium` in the active environment, and install Linux browser dependencies if required. |
| Voice controls are unavailable | The browser must support speech recognition/synthesis and allow microphone access. Browser speech input does not use the optional backend OpenAI key. |
| Some sources show sample data or no results | Inspect the relevant agent and fixtures. Credentials alone do not implement missing live-source integrations. |

## Push the project to GitHub

Run all commands from this repository's root. On the original workspace, first run `cd /Users/kavyaaggarwal/Pharm_Assist/pharmassist`. Confirm that `git rev-parse --show-toplevel` points to this folder before staging files.

### Existing Git checkout (including this project)

Create an empty repository in your GitHub account, or use your fork. For a new destination, leave GitHub's README, license, and `.gitignore` initialization options unchecked so you do not create a competing initial history.

Inspect the current remote and branch:

```bash
git rev-parse --show-toplevel
git remote -v
git branch --show-current
git status --short
```

The current destination repository is `https://github.com/Saumya0330/PharmAssist.git`. To push there, use the following command (your account needs write access):

```bash
git remote set-url origin https://github.com/Saumya0330/PharmAssist.git
```

If publishing to your own repository instead, replace the destination:

```bash
git remote set-url origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git
```

If `origin` does not exist, use `git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git` instead. If it already points to your intended repository, keep it.

Check that private environment files are ignored, then stage the project and inspect the staged file names:

```bash
git check-ignore backend/.env frontend/.env
git add .
git diff --cached --name-only
git diff --cached --stat
```

The two real `.env` files, environments, dependencies, logs, generated reports, and build output should be excluded. `README.md`, source files, dependency manifests/lockfiles, fixture data, and both `.env.example` templates should be included when new or changed. Review fixture contents before publishing your copy. `.gitignore` does not untrack files already committed; if a private file is already tracked, remove it from the index explicitly (for example, `git rm --cached backend/.env`). Rotate any credential previously published in Git history.

For an initial publication to your empty repository using `main`:

```bash
git commit -m "Document setup and update repository ignore rules"
git branch -M main
git push -u origin main
```

For later updates to the same branch:

```bash
git add .
git diff --cached --stat
git commit -m "Describe your changes"
git push
```

Authenticate with your configured GitHub credential manager or SSH setup. For an existing remote with its own commits or collaboration rules, integrate that history or push a feature branch and open a pull request; do not force-push over it.

### Folder without its own Git repository

Only for a separate copy that has no `.git` directory, initialize Git inside the project folder first:

```bash
git init -b main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY.git
```

Then follow the ignore check, staging, review, commit, and first-push steps above. A parent directory can have an unrelated repository; initializing inside the project prevents accidentally staging files from that parent.
