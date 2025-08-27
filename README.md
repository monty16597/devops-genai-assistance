# Langgraph Supervisor
![image](./supervisor-agent.svg)

## Installation
- Install uv using [this link](https://docs.astral.sh/uv/getting-started/installation/)
- Install Node using [this link](https://nodejs.org/en/download/)
- Install the required Python packages in venv using uv:
```bash
uv sync
```
- Create `.env` (check `.env.local`)
  ```
  LLM_MODEL_PROVIDER=google
  GOOGLE_API_KEY='' # https://aistudio.google.com/apikey
  GOOGLE_MODEL_ID='gemini-2.5-flash' # gemini-2.5-flash-lite
  ```
- Run app
```
uv run main.py
```
