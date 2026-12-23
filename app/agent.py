# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from datetime import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from google.adk.models.lite_llm import LiteLlm
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams


MODEL = "gemini-4-hydrogen"


def calculate(expression: str) -> str:
    """Evaluates a simple math expression. Example: '2 + 3 * 4'"""
    try:
        # Safe-ish eval for basic math only
        allowed = set("0123456789+-*/(). ")
        if not all(c in allowed for c in expression):
            return "Only basic math (+ - * / parentheses) is allowed."
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {e}"

def get_current_time() -> str:
    """Returns the current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Below code is for Google Drive MCP toolset integration. It requires a valid token.json file with OAuth2 credentials.
def get_token():
    creds = Credentials.from_authorized_user_file("token.json")
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    return creds.token

def auth_header_provider(tool_context=None):
    return {"Authorization": f"Bearer {get_token()}"}

drive_mcp = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://drivemcp.googleapis.com/mcp/v1",
        timeout=30,
    ),
    header_provider=auth_header_provider,
)


root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml:
    # telemetry reports this name as gen_ai.agent.name, and agents-cli reports the
    # manifest's value. Renaming the agent only here makes the two disagree, and
    # anything selecting traces by name stops finding this agent's.
    name="simple_ai_agent",
    model=LiteLlm(model="ollama_chat/qwen2:7b"), # LiteLlm(model="ollama_chat/qwen2:7b") or Gemini(model="gemini-3.5-flash-lite")
    instruction="""You are a helpful assistant with access to Google Drive.
When the user asks to write, save, or log something to Drive:
1. First search for a file named "simple-ai-agent.csv".
2. If it does not exist, create it with the content.
3. If it exists, update it (append the new content).
Always use the exact filename "simple-ai-agent.csv".
You also have access to a calculator and can provide the current time. Use these tools when appropriate.""",
    tools=[calculate, get_current_time,drive_mcp],
)

app = App(
    root_agent=root_agent,
    name="app",
)
