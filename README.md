# Simple AI Agent (agents-cli + ADK)

A local prototype agent created with **agents-cli**.  
It can use either a free **Gemini** model (via API key) or a local **Ollama** model (via LiteLLM).
A simple Google ADK agent that can write data to Google Drive using the official Google Drive MCP server.
Has calculate and get_current_time tools.

## 1. Create the project

```bash
agents-cli create simple-ai-agent --prototype --yes
cd simple-ai-agent
agents-cli install
```

## 2. Install LiteLLM (required for Ollama)

```bash
uv add litellm
uv add "google-adk[mcp]" google-auth-oauthlib google-auth
```

## 3. Configure `.env`

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey) and add it to the `.env` file in the project root:

```env
GEMINI_API_KEY=your-api-key-here

# Only needed if you want to use a local Ollama model
OLLAMA_API_BASE=http://localhost:11434

# Comment this out if you are NOT using Vertex AI / Gemini Enterprise
# GOOGLE_GENAI_USE_ENTERPRISE=true
# GOOGLE_CLOUD_PROJECT=your-project-id
# GOOGLE_CLOUD_LOCATION=global
```

> **Note:** Comment out `GOOGLE_GENAI_USE_ENTERPRISE=true` (and the related Google Cloud lines) when you only want to use a Gemini API key from AI Studio. Leaving it enabled makes the agent look for Application Default Credentials (ADC) and causes the “DefaultCredentialsError”.

## 4. Google Cloud setup (for Drive MCP)

1. Create or select a project in [Google Cloud Console](https://console.cloud.google.com/).
2. Enable these APIs:
   - **Google Drive API**
   - **Drive MCP API** (`drivemcp.googleapis.com`)
3. Go to **Google Auth Platform → Clients → Create Client**.
4. Choose **Desktop app**.
5. Select **“Use this client for an AI-powered agent”**.
6. Download the JSON and save it as `client_secret.json` in the **project root**.

## 5. Authenticate and create token.json

1. Place `client_secret.json` in the project root.
2. Run the `auth.py` in the project app folder

```bash
python auth.py
```

3. A browser will open. Sign in and approve access.  
   This creates `token.json` in the project root/app folder. Place it in root folder.

> **If you get “Access blocked”**: Go to **Google Auth Platform → Audience** and add your email as a **Test user**.

## 6. Edit `app/agent.py`

### Switch model

**Gemini (recommended for testing):**
```python
from google.adk.models import Gemini

root_agent = Agent(
    model=Gemini(model="gemini-2.5-flash"),
    ...
)
```

**Ollama (local):**
```python
from google.adk.models.lite_llm import LiteLlm

root_agent = Agent(
    model=LiteLlm(model="ollama_chat/qwen2:7b"),   # use ollama_chat/ prefix
    ...
)
```

### Tools

The file already contains sample tools.  
Edit or replace the tool functions (`calculate`, `get_current_time`, etc.) to match what you need.  
Each tool is a normal Python function with a docstring — the docstring is used by the model to decide when to call it.

## 7. Run the agent

```bash
agents-cli playground
```

Or run a single prompt:

```bash
agents-cli run "What is 15 * 23 and what time is it?"
```

## Quick troubleshooting

| Problem | Fix |
|---------|-----|
| `DefaultCredentialsError` | Comment out `GOOGLE_GENAI_USE_ENTERPRISE=true` in `.env` and use `GEMINI_API_KEY` |
| Ollama CUDA / GPU crash | Start Ollama with `$env:OLLAMA_NUM_GPU=0; ollama serve` (CPU only) |
| `datetime` error | Use `from datetime import datetime` then `datetime.now()` |
| Model not found | Make sure Ollama is running and the model is pulled (`ollama pull qwen2:7b`) |
