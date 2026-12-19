from typing import Dict, TypedDict, List
from langgraph.graph import StateGraph, START,END
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from groq import Groq
load_dotenv()

print("Fine")

# to see all models available in api key
# client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# for m in client.models.list().data:
#     print(m.id)



# gemini = os.getenv('GEMINI_API_KEY')
# print(gemini)

gemini_llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    api_key = os.getenv("GEMINI_API_KEY")
)

groq_llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    api_key=os.getenv("GROQ_API_KEY")
)

class AgentState(TypedDict):
    message : List[HumanMessage]

def process(state : AgentState) -> AgentState:
    response = groq_llm.invoke(state['message'])
    print(f"Response : {response.content}")
    return state

graph = StateGraph(AgentState)
graph.add_node("process_node", process)

graph.add_edge(START, "process_node")
graph.add_edge("process_node", END)
# graph.set_entry_point("process_node")

agent = graph.compile()

user_input = input("??????????? Enter your question -> ")
while user_input != "exit":
    agent.invoke({"message" : [HumanMessage(content=user_input)]})
    user_input = input("-> Ask Something ->  ")




# response = groq_llm.invoke("Explain Langgraph in 2 liness")
# print(response)
# print("Ans : " , response.content)

