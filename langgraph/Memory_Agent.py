    from typing import Dict, TypedDict, List
from langgraph.graph import StateGraph, START,END
from langchain_core.messages import HumanMessage, AIMessage
import os
from typing import Union
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

class AgentState(TypedDict):
    messages : List[Union[HumanMessage, AIMessage]]


#setting the llm 
gemini_key = os.getenv("GEMINI_API_KEY")
llm = ChatGoogleGenerativeAI(api_key=gemini_key, model="gemini-3.5-flash-lite")

#testing the llm 
# response = llm.invoke([HumanMessage(content="Hello!")])
# print(response.content)

def process_input(state : AgentState) -> AgentState:
    """ this function solves the request you input"""
    response = llm.invoke(state["messages"])
    state["messages"].append(AIMessage(content=response.text))
    print('AI response:', response.text, '\n')
    # print('Updated state messages:', state["messages"])
    return state

#setting a graph 
graph = StateGraph(AgentState)
graph.add_node("process", process_input)
graph.add_edge(START, "process")
graph.add_edge("process", END)

agent = graph.compile()

#storing the conversation history
converstation_history = []

user_input = input("You: ")
while user_input.lower() != "exit":
    converstation_history.append(HumanMessage(content=user_input))
    state = agent.invoke({"messages" : converstation_history})
    converstation_history = state["messages"]
    user_input = input("You: ")


with open("conversation_history.txt", "w") as f:
    for message in converstation_history:
        if isinstance(message, HumanMessage):
            f.write(f"You: {message.content}\n")
        elif isinstance(message, AIMessage):
            f.write(f"AI: {message.content}\n\n")

print("Conversation history saved to conversation_history.txt")