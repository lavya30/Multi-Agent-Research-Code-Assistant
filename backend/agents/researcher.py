import time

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

#tool 1
search = TavilySearchResults(max_results=5)

#tool 2
@tool
def search_arxiv(query: str) -> str:
    """Search arxiv for research papers on a topic."""
    try:
        time.sleep(3)  # ← wait 3s to avoid rate limit
        client = arxiv.Client(
            page_size=3,        # ← small request
            delay_seconds=3,    # ← built in delay
            num_retries=1       # ← only retry once
        )
        search_query = arxiv.Search(
            query=query,
            max_results=3       # ← only 3 papers
        )
        papers = []
        for r in client.results(search_query):
            papers.append(
                f"Title: {r.title}\n"
                f"Summary: {r.summary[:200]}\n"
                f"URL: {r.entry_id}"
            )
        return "\n\n".join(papers) if papers else "No papers found."
    except Exception as e:
        return f"Arxiv unavailable: {e}. Use web search instead."

tools=[search, search_arxiv]
llm_with_tools=llm.bind_tools(tools)
tool_node=ToolNode(tools)

class ResearchState(TypedDict):
    messages:Annotated[list, operator.add]

def researcher_node(state: ResearchState):
    response = llm_with_tools.invoke([
        SystemMessage("""You are expert researcher. 
Use web search for current info and arxiv for research papers.
Give detailed, well sourced findings."""),
        *state["messages"]
    ])
    return {"messages": [response]}

def route(state: ResearchState):
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return "end"

def build_researcher():
    builder=StateGraph(ResearchState)
    builder.add_node("researcher", researcher_node)
    builder.add_node("tools", tool_node)
    builder.set_entry_point("researcher")
    builder.add_conditional_edges("researcher", route, {"tools": "tools", "end": END})
    builder.add_edge("tools", "researcher")
    
    return builder.compile()




