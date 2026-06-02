
import subprocess as sp 

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated
import operator
import arxiv
from dotenv import load_dotenv
load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# TOOL 1 — run python code
@tool
def run_python(code: str) -> str:
    """Run python code and return output."""
    try:
        result = sp.run(
            ["python", "-c", code],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return result.stdout or "Code ran successfully, no output."
        return f"Error: {result.stderr}"
    except sp.TimeoutExpired:
        return "Error: Timeout — code ran >10s"
    
# TOOL 2 — save code to file
@tool
def save_code(filename: str, code: str) -> str:
    """Save code to a .py file."""
    try:
        with open(f"output/{filename}", "w") as f:
            f.write(code)
        return f"✅ Saved to output/{filename}"
    except Exception as e:
        return f"Error: {e}"

tools=[run_python, save_code]
llm_with_tools=llm.bind_tools(tools)
tool_node=ToolNode(tools)

class CoderState(TypedDict):
    messages:Annotated[list, operator.add]

def coder_node(state: CoderState):
    response = llm_with_tools.invoke([
        SystemMessage("""You are expert Python coder.
Write clean, well commented code.
Always run code to verify it works before responding.
If code fails, fix and retry."""),*state["messages"]])
    return {"messages": [response]}

def route(state):
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return "end"

def build_coder():
    builder = StateGraph(CoderState)
    builder.add_node("coder", coder_node)
    builder.add_node("tools", tool_node)
    builder.set_entry_point("coder")
    builder.add_conditional_edges("coder", route, {"tools": "tools", "end": END})
    builder.add_edge("tools", "coder")
    return builder.compile()