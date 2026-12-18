from typing import Annotated, Sequence, TypedDict
from dotenv import load_dotenv  
import os
from langchain_core.messages import BaseMessage # The foundational class for all message types in LangGraph
from langchain_core.messages import ToolMessage # Passes data back to LLM after it calls a tool such as the content and the tool_call_id
from langchain_core.messages import SystemMessage # Message for providing instructions to the LLM
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph,START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver

# Annotated 
# email = Annotated[str, "Email should be valid"]
# print(email.__metadata__)

#sequence

#reducer functions
# def sum_reducer(numbers: Sequence[int]) -> int:
#     return sum(numbers)

# def max_reducer(numbers: Sequence[int]) -> int:
#     return max(numbers)

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_API_KEY")
)

class AgentState(TypedDict):
    messages : Annotated[Sequence[BaseMessage], add_messages]


@tool
def add(a: int, b:int):
    """This is an addition function that adds 2 numbers together"""

    return a + b 

@tool
def subtract(a: int, b: int):
    """Subtraction function"""
    return a - b

@tool
def multiply(a: int, b: int):
    """Multiplication function"""
    return a * b

tools = [add, subtract, multiply]

model = llm.bind_tools(tools)

def model_call(state:AgentState) -> AgentState:
    system_prompt = SystemMessage(content=
        "You are my AI assistant, please answer my query to the best of your ability."
    )
    response = model.invoke([system_prompt] + state["messages"])
    return {"messages": [response]}  # by using reducer

def should_continue(state: AgentState) :
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:
        return "end"
    else:
        return "continue"

graph = StateGraph(AgentState)
graph.add_node("our_agent", model_call)

tool_node = ToolNode(tools=tools)
graph.add_node("tools", tool_node)


graph.set_entry_point("our_agent")
graph.add_conditional_edges("our_agent", should_continue, {
    "end":END,
    "continue":"tools"
})
graph.add_edge("tools", "our_agent") 

memory = InMemorySaver()
app = graph.compile(checkpointer=memory)

def print_stream(stream):
    # print("STReSM ---------- ", stream)
    for s in stream:
        message = s["messages"][-1]
        if isinstance(message, tuple):
            print("final message:  ", message)
        else:
            message.pretty_print()

config = {"configurable":{"thread_id":"1"}}        
# inputs = {"messages": [("user", "Add 40 + 12 and then multiply the result by 6. Also tell me a joke please.")]}
user_input = input("Enter your query: ")
while user_input != "exit":
    inputs = {"messages": [("user", user_input)]}
    print_stream(app.stream(inputs, config=config, stream_mode="values"))
    # response =  app.invoke(inputs)
    # print("Response: ", response["messages"][-1].text)
    user_input = input("Enter your query: ")

print(app.get_state(config).values["messages"])

# In Memory Saver lives in the -> RAM
# It will store the state of the graph in memory for the duration of the program execution
