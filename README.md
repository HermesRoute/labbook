# Labbook

A personal study-hours tracker with a GitHub-style activity heatmap, built to track daily study time across certifications and side projects.

Current streak:
![Streak](https://labbook-func.hermesroute.com/api/badge/streak)

Current 30 day heatmap:
![Heatmap](https://labbook-func.hermesroute.com/api/badge/heatmap)

**Live:** [labbook.hermesroute.com](https://labbook.hermesroute.com)

>Note: The site is hosted on Azure Container Apps and is set to scale to zero so it can take a few minutes on first load.

## What it does

- Log study sessions with hours, date, and certification/project reference
- Track certifications and personal projects with status
- Visualise consistency with a 52-week activity heatmap
- Monitor streaks, weekly/monthly hours, and per-cert breakdowns
- Quick-log sessions from curl, Apple Shortcuts, or any HTTP client
- Daily Discord reminder with streak and weekly progress

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| API | FastAPI |
| Database | Azure Cosmos DB (NoSQL) |
| Auth | Microsoft Entra ID (MSAL) |
| Hosting | Azure Container Apps |
| Serverless | Azure Functions (Python) |
| Secrets | Azure Key Vault |
| IaC | Terraform |
| CI/CD | GitHub Actions (OIDC federation) |
| DNS/CDN | Cloudflare |
| Container registry | GHCR |

## Architecture

```
Cloudflare (DNS + proxy)
  ├── labbook.hermesroute.com -> Azure Container Apps (Streamlit + FastAPI)
  └── labbook-func.hermesroute.com -> Azure Functions
                                        ├── POST /api/log (API key auth)
                                        ├── GET  /api/badge/streak (SVG)
                                        ├── GET  /api/badge/heatmap (SVG)
                                        └── Timer: daily Discord reminder

Azure Container Apps -> Cosmos DB (sessions, certs, projects)
Azure Functions -> Cosmos DB (read/write via Key Vault secrets)
```

Both the Container App and Function App use system-assigned managed identities to read secrets from Azure Key Vault. Ingress is restricted to Cloudflare IP ranges only.

## Repo structure

```
├── api/fastapi/           # FastAPI backend
│   └── app/
│       ├── main.py        # Routes + DB backend switch
│       ├── schemas.py     # Pydantic models
│       ├── auth.py        # Entra ID JWT validation
│       └── db/
│           ├── base.py    # Abstract repository
│           ├── sqlite.py  # SQLite adapter (local dev)
│           └── cosmos.py  # Cosmos DB adapter
├── streamlit/             # Streamlit frontend
│   ├── streamlit_app.py   # Entrypoint + navigation
│   ├── auth.py            # MSAL OAuth2 flow
│   └── app_pages/         # Dashboard, sessions, certs, projects
├── functions/azure/       # Azure Functions
│   ├── function_app.py    # All functions (v2 programming model)
│   ├── host.json
│   └── requirements.txt
├── docker/                # Dockerfile + start script
├── infra/azure/           # Terraform configuration
└── .github/workflows/     # CI/CD pipeline
```

## Local development

```bash
# Clone
git clone git@github.com:HermesRoute/labbook.git
cd labbook

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r api/fastapi/requirements.txt
pip install -r streamlit/requirements.txt

# Run with SQLite (no Azure credentials needed)
export DB_BACKEND=sqlite
export DB_PATH=labbook.db

# Start the API
uvicorn api.fastapi.app.main:app --reload --port 8000

# Start Streamlit (in another terminal)
cd streamlit && streamlit run streamlit_app.py
```

## Deployment

Infrastructure is managed with Terraform. CI/CD runs on push to main via GitHub Actions with OIDC federation so no stored credentials.

```bash
cd infra/azure
terraform init
terraform plan
terraform apply
```

The GitHub Actions workflow builds the Docker image, pushes to GHCR, deploys to Container Apps, and publishes the Azure Functions - all on merge to main.

## License

[MIT](LICENSE)