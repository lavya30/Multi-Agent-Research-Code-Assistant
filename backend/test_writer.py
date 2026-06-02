from dotenv import load_dotenv
load_dotenv()

from agents.writer import build_writer
from langchain_core.messages import HumanMessage

writer = build_writer()
result = writer.invoke({
    "messages": [HumanMessage("""
Write a report on: Python Prime Numbers
Research: Prime numbers divisible only by 1 and themselves.
Code result: first 10 primes = [2,3,5,7,11,13,17,19,23,29]
Save as 'primes-report'
""")]
})
print(result["messages"][-1].content)