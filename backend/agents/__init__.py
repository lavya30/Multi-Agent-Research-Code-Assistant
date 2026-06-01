from agents.researcher import build_researcher
from langchain_core.messages import HumanMessage

researcher = build_researcher()
result = researcher.invoke({
    "messages": [HumanMessage("latest developments in LLM agents 2024")]
})
print(result["messages"][-1].content)