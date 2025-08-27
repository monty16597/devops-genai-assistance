import os
import dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

dotenv.load_dotenv()
LLM_MODEL_PROVIDER = os.getenv("LLM_MODEL_PROVIDER", "google")

mcp_servers = {
    "kubernetes": {
      "command": "npx",
      "transport": "stdio",
      "args": ["mcp-server-kubernetes"]
    },
    "docker-mcp": {
      "command": "uvx",
      "transport": "stdio",
      "args": [
        "docker-mcp"
      ]
    },
    "aws-knowledge-mcp-server": {
        "url": "https://knowledge-mcp.global.api.aws",
        "transport": "streamable_http"
    },
    "aws-diagram-mcp-server": {
      "command": "uvx",
      "transport": "stdio",
      "args": ["awslabs.aws-diagram-mcp-server"],
      "env": {
        "FASTMCP_LOG_LEVEL": "ERROR"
      },
    },
    "aws-cost-explorer": {
      "command": "uvx",
      "transport": "stdio",
      "args": [
         "awslabs.billing-cost-management-mcp-server@latest"
      ],
      "env": {
        "FASTMCP_LOG_LEVEL": "ERROR",
        "AWS_PROFILE": "default",
        "AWS_REGION": "us-east-1"
      },
    }
}


def get_llm():
    llm = None
    print("Using LLM model provider:", LLM_MODEL_PROVIDER)
    if LLM_MODEL_PROVIDER == "google":
        if "GOOGLE_API_KEY" not in os.environ:
            raise RuntimeError("GOOGLE_API_KEY environment variable is not set when LLM_MODEL_PROVIDER is 'google'. Check out https://aistudio.google.com/apikey ")
        model_id = os.getenv("GOOGLE_MODEL_ID", "gemini-2.5-flash")
        print("Using Google model ID:", model_id)
        llm = ChatGoogleGenerativeAI(
            model=model_id,
            temperature=0,
            max_tokens=None,
            timeout=None,
            max_retries=5,
        )
    return llm
