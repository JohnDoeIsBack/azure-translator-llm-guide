# Azure Translator Web App

A DeepL-style translation web app powered by the Azure Translator Preview API (`2025-10-01-preview`). Supports both Neural Machine Translation (NMT) and LLM-based translation (GPT-4o) with live translate-as-you-type.

## Features

- **Live translate-as-you-type** with 400ms debounce
- **NMT / LLM engine toggle** — switch between Neural Machine Translation and GPT-4o
- **100+ languages** via searchable dropdown
- **LLM-only controls** — tone (formal / informal / neutral) and gender (female / male / neutral)
- **Language swap** — swaps source/target and moves output into input
- **Auto-detect source language** — default, works with both engines
- **Dark / Light theme** — toggle in header, persists via localStorage
- **Copy button** and **character count**
- **Engine badge** — response shows NMT or LLM badge with token/character metadata

## Prerequisites

1. An **Azure AI Foundry resource** (Kind: `AIServices`) with a GPT-4o or GPT-4o-mini deployment. See the [setup guide](https://github.com/JohnDoeIsBack/azure-translator-llm-guide) for details.
2. Python 3.10+

## Quick Start

```bash
# Clone and enter the directory
cd translator-app

# Install dependencies
pip install -r requirements.txt

# Configure your credentials
cp .env.example .env
```

Edit `.env` and fill in your values:

```env
AZURE_TRANSLATOR_ENDPOINT="https://<your-resource>.cognitiveservices.azure.com"
AZURE_TRANSLATOR_KEY="<your-foundry-resource-key>"
AZURE_DEPLOYMENT_NAME="<your-gpt4o-deployment-name>"
```

Start the server:

```bash
uvicorn main:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000) in your browser.

## Project Structure

```
translator-app/
├── main.py              # FastAPI backend — proxies to Azure Translator API
├── static/
│   └── index.html       # Frontend — single-file HTML/CSS/JS
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
├── .env                 # Your actual credentials (git-ignored)
└── .gitignore
```

## How It Works

```
Browser (index.html)
    │
    │  POST /api/translate  (debounced, abort-on-new-keystroke)
    ▼
FastAPI (main.py)
    │
    │  POST /translator/text/translate?api-version=2025-10-01-preview
    ▼
Azure Foundry Resource (Translator + GPT-4o)
```

- The frontend sends translation requests to `/api/translate` on every keystroke (debounced 400ms).
- The backend proxies the request to the Azure Translator API using the resource-specific endpoint.
- The response is parsed to detect which engine handled the request (NMT vs LLM) based on response fields.

## Deploy to Azure

The simplest approach is a single **Azure App Service** since FastAPI serves both the frontend and API:

1. Create an App Service (Python 3.11+, B1 tier or higher)
2. Set Application Settings:
   - `AZURE_TRANSLATOR_ENDPOINT` = your Foundry endpoint
   - `AZURE_TRANSLATOR_KEY` = your Foundry key (or [Key Vault reference](https://learn.microsoft.com/en-us/azure/app-service/app-service-key-vault-references))
   - `AZURE_DEPLOYMENT_NAME` = your GPT-4o deployment name
   - `SCM_DO_BUILD_DURING_DEPLOYMENT` = `true`
3. Set startup command: `uvicorn main:app --host 0.0.0.0 --port 8000`
4. Deploy via VS Code Azure extension, GitHub Actions, or `az webapp up`

## Related

- [Azure Translator LLM Guide](https://github.com/JohnDoeIsBack/azure-translator-llm-guide) — comprehensive API reference with curl and Python examples
