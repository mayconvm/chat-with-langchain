from typing import Annotated
from langgraph.graph import StateGraph, END
from typing import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from src.cache.cache_content import CacheContent
from langchain_mcp_adapters.client import MultiServerMCPClient
import dotenv
import os
from src.prompt.base import PROMPT_BASE
import asyncio

dotenv.load_dotenv()

model_base = os.getenv("MODEL_BASE")
cache_provider = os.getenv("CACHE_PROVIDER")


class State(TypedDict):
    messages: Annotated[list, add_messages]


llm_start = ChatGoogleGenerativeAI(
    model=model_base,
    max_retries=2,
    # cached_content=CacheContent(cache_provider).get_cache(),
)


client = MultiServerMCPClient(
    {
        "agenda": {
            "transport": "http",
            "url": os.getenv("MCP_URI_AGENDA"),
        },
    }
)

mcp_tools = asyncio.run(client.get_tools())

# llm_tools = llm_start.bind_tools([{"google_search": {}}] + mcp_tools)
llm_tools = llm_start.bind_tools(mcp_tools)


def chatbot(state: State):
    # System prompt
    system_msg = SystemMessage(content=PROMPT_BASE)
    messages = [system_msg] + state["messages"][-10:]

    # print(messages)

    return {"messages": [llm_tools.invoke(messages)]}


workflow = StateGraph(State)
workflow.add_node("chatbot", chatbot)

workflow.set_entry_point("chatbot")
workflow.add_edge("chatbot", END)


chat = workflow.compile(checkpointer=MemorySaver())
config = {"configurable": {"thread_id": "abc123"}}


if __name__ == "__main__":
    while True:
        user_input = input("User: ")
        response = chat.invoke({"messages": [("user", user_input)]}, config)
        print("Assistant: ", response["messages"][-1].content)
