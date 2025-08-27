from config import mcp_servers, get_llm
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langgraph_supervisor.supervisor import create_supervisor
from langgraph.graph.state import StateGraph, CompiledStateGraph
from langgraph.checkpoint.memory import InMemorySaver


class AgentController:
    def __init__(self,):
        self.mcp_client_docker = MultiServerMCPClient({"docker-mcp": mcp_servers["docker-mcp"]})
        self.mcp_client_kubernetes = MultiServerMCPClient({"kubernetes": mcp_servers["kubernetes"]})
        self.mcp_client_aws_diagrams = MultiServerMCPClient({"aws-diagrams": mcp_servers["aws-diagram-mcp-server"]})
        self.mcp_client_aws_knowledge = MultiServerMCPClient({"aws-knowledge": mcp_servers["aws-knowledge-mcp-server"]})
        self.llm = get_llm()

        self.aws_agent = None
        self.kubernetes_agent = None
        self.docker_agent = None

        self.supervisor_workflow: StateGraph = None
        self.agent: CompiledStateGraph | None = None
        self.checkpointer = InMemorySaver()

    async def create_agent(self, name, tools, is_supervisor=False, prompt=None):
        if is_supervisor:
            return create_supervisor(
                model=self.llm,
                agents=tools,
                prompt=prompt,
                add_handoff_back_messages=False,
                add_handoff_messages=False
            )
        return create_react_agent(
            model=self.llm,
            tools=tools,
            name=name
        )

    async def init_agents(self):
        self.kubernetes_agent = await self.create_agent(
            name="kubernetes-agent",
            tools=await self.get_mcp_tools_kubernetes(),
            prompt=(
                "You are an expert in Kubernetes cluster management. You perform various tasks related to Kubernetes ONLY WHEN USERS SPECIFY TO APPLY IT."
            )
        )
        print("Kubernetes agent initialized")

        self.docker_agent = await self.create_agent(
            name="docker-agent",
            tools=await self.get_mcp_tools_docker(),
            prompt=(
                "You are an expert in Docker container management. You perform various tasks related to Docker containers ONLY WHEN USERS SPECIFY TO APPLY IT."
            )
        )
        print("Docker agent initialized")

        self.aws_agent = await self.create_agent(
            name="aws-knowledge-and-diagram-agent",
            tools=await self.get_mcp_tools_aws_knowledge() + await self.get_mcp_tools_aws_diagrams(),
            prompt=(
                "You are an expert in AWS knowledge and Architect, who can generate diagrams. You provide accurate and detailed information about AWS services and best practices."
            )
        )
        print("AWS agent initialized")

        self.supervisor_workflow = await self.create_agent(
            name="supervisor",
            tools=[self.aws_agent, self.kubernetes_agent, self.docker_agent],
            is_supervisor=True,
            prompt=(
                "You are a supervisor agent that coordinates between Multiple Agents.\n" +
                "You have agents who can:\n" +
                "- Manage Kubernetes clusters\n" +
                "- Manage Docker containers\n" +
                "- Provide AWS knowledge and generate diagrams as well\n" +
                "YOU MUST DO:\n" +
                "- Always understand query first and then make your decision\n" +
                "- Always confirm user before performing any operation on Docker and Kubernetes. Do not confirm with users when query is asking to get or list anything.\n" +
                "- Always read query and understand if users is asking to generate any manifest files or asking to apply it. Do not apply until user specifically mention to apply it.\n" +
                "- Always ask AWS agents to use `~/Desktop/devops-assistant/working-directory` as a working directory while generating diagrams."
            )
        )
        print("Supervisor agent initialized")

        self.agent = self.supervisor_workflow.compile(checkpointer=self.checkpointer)
        print("Agent initialized")

    def store_diagram(self):
        self.agent.get_graph().draw_png(output_file_path="diagram.png")

    async def get_mcp_tools_docker(self):
        return await self.mcp_client_docker.get_tools()

    async def get_mcp_tools_kubernetes(self):
        return await self.mcp_client_kubernetes.get_tools()

    async def get_mcp_tools_aws_diagrams(self):
        return await self.mcp_client_aws_diagrams.get_tools()

    async def get_mcp_tools_aws_knowledge(self):
        return await self.mcp_client_aws_knowledge.get_tools()

    async def astream_invoke(self, messages, thread_id=1):
        if not self.agent:
            raise RuntimeError("LLM is not initialized.")
        async for chunk in self.agent.astream(messages, config={"recursion_limit": 50, "max_concurrency": 5, "configurable": {"thread_id": f"{thread_id}"}}):
            yield chunk
