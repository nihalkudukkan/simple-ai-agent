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


root_agent = Agent(
    # Keep in sync with create_params.root_agent_name in agents-cli-manifest.yaml:
    # telemetry reports this name as gen_ai.agent.name, and agents-cli reports the
    # manifest's value. Renaming the agent only here makes the two disagree, and
    # anything selecting traces by name stops finding this agent's.
    name="simple_ai_agent",
    model=LiteLlm(model="ollama_chat/qwen2:7b"), # LiteLlm(model="ollama_chat/qwen2:7b") or Gemini(model="gemini-3.5-flash-lite")
    instruction="You are a helpful AI assistant designed to provide accurate and useful information.",
    tools=[calculate, get_current_time],
)

app = App(
    root_agent=root_agent,
    name="app",
)
