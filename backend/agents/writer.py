from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated
import operator
import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

@tool
def save_report(filename: str, content: str) -> str:
    """Save final report to a markdown file."""
    try:
        os.makedirs("output", exist_ok=True)
        with open(f"output/{filename}.md", "w", encoding="utf-8") as f:
            f.write(content)
        return f"✅ Report saved to output/{filename}.md"
    except Exception as e:
        return f"Error: {e}"

tools = [save_report]
llm_with_tools = llm.bind_tools(tools)
tool_node = ToolNode(tools)

class WriterState(TypedDict):
    messages: Annotated[list, operator.add]

def writer_node(state: WriterState):
    response = llm_with_tools.invoke([
        SystemMessage("""You are expert technical writer.
Take research findings and code results, format into clean structured markdown report.
Include: summary, key findings, code examples, conclusions.
ALWAYS save report using save_report tool."""),
        *state["messages"]
    ])
    return {"messages": [response]}

def route(state: WriterState):
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return "end"

def build_writer():
    builder = StateGraph(WriterState)
    builder.add_node("writer", writer_node)
    builder.add_node("tools", tool_node)
    builder.set_entry_point("writer")
    builder.add_conditional_edges("writer", route, {"tools": "tools", "end": END})
    builder.add_edge("tools", "writer")
    return builder.compile()