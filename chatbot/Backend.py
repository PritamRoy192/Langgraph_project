from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import TypedDict, Literal, Annotated
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
from langgraph.graph.message import add_messages

load_dotenv()

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

def chat_bot(state: ChatState):
    messages = state["messages"]
    response = llm.invoke(messages)
    return {'messages': [response]}

checkpointer = MemorySaver()
graph = StateGraph(ChatState)

graph.add_node('chat_node', chat_bot)

graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

workflow = graph.compile(checkpointer=checkpointer)

if __name__ == "__main__":
    thread_id = '1'
    while True:
        user_message = input("Type your message: ")
        print('user :', user_message)
        if user_message.strip().lower() in ['exit', 'quit', 'bye']:
            break
        config = {'configurable': {'thread_id': thread_id}}
        response = workflow.invoke({'messages': [HumanMessage(content=user_message)]}, config=config)
        print('AI:', response['messages'][-1].content)