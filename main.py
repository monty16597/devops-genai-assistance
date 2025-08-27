import uuid
from agent_controller import AgentController
from langchain_core.messages import BaseMessage
import asyncio

supervisor = AgentController()


def get_new_thread_id():
    """Generates a new thread ID."""
    return str(uuid.uuid4())


async def invoke():
    await supervisor.init_agents()
    thread_id = get_new_thread_id()
    while True:
        prompt = input("User Prompt (type 'reset' to reset the conversation or 'exit' or 'quit' to stop): ")
        if prompt.lower() in ["exit", "quit", "\n"]:
            print("Exiting...")
            break
        elif prompt == "":
            continue
        elif prompt.lower() == "reset":
            thread_id = get_new_thread_id()
            continue
        async for chunk in supervisor.astream_invoke({"messages": [{"role": "user", "content": prompt}]}, thread_id=thread_id):
            for key in chunk.keys():
                if chunk.get(key).get("messages"):
                    last_message: BaseMessage = chunk.get(key).get("messages")[-1]
                    if isinstance(last_message.content, list):
                        print("================================== Ai Message ==================================")
                        print("Name: {}".format(last_message.name))
                        for item in last_message.content:
                            print(item)
                    else:
                        last_message.pretty_print()

asyncio.run(invoke())
