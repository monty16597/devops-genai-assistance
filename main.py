from agent_controller import AgentController
from langchain_core.messages import HumanMessage
import asyncio
import hashlib

supervisor = AgentController()


def generate_lightweight_hash(data_string):
    """Generates a SHA256 hash for the given string."""
    # Create a SHA256 hash object
    sha256_hash = hashlib.sha256()

    # Update the hash object with the data (encoded to bytes)
    sha256_hash.update(data_string.encode('utf-8'))

    # Return the hexadecimal representation of the hash
    return sha256_hash.hexdigest()


async def invoke():
    await supervisor.init_agents()
    messages_hash = []
    while True:
        prompt = input("User Prompt (type 'exit' or 'quit' to stop): ")
        if prompt.lower() in ["exit", "quit", "\n"]:
            print("Exiting...")
            break
        elif prompt == "":
            continue
        async for chunk in supervisor.astream_invoke({"messages": [{"role": "user", "content": prompt}]}):
            if chunk.get("supervisor"):
                messages = chunk["supervisor"]["messages"]
                for m in messages:
                    if isinstance(m.content, str) and generate_lightweight_hash(m.content) not in messages_hash:
                        messages_hash.append(generate_lightweight_hash(m.content))
                        m.pretty_print()
                    elif isinstance(m.content, list):
                        pass

asyncio.run(invoke())
