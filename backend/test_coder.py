# test_coder_save.py
from dotenv import load_dotenv
load_dotenv()

from agents.coder import build_coder
from langchain_core.messages import HumanMessage

coder = build_coder()
result = coder.invoke({
    "messages": [HumanMessage("""
Task: find first 10 prime numbers
1. Write the python code
2. Run it using run_python tool
3. Save it to file using save_code tool with filename 'primes.py'
Do all 3 steps.
""")]
})
print(result["messages"][-1].content)