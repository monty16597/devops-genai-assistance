# Langgraph Supervisor
![image](./supervisor-agent.svg)

## Installation
- Install uv using [this link](https://docs.astral.sh/uv/getting-started/installation/)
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

- Activate the virtual environment:
```bash
source .venv/bin/activate
```
- Run app
```
streamlit run main.py
```
