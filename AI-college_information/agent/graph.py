"""
LangGraph Workflow Architecture for AI College Information Assistant.

Graph Nodes:
- 'chatbot': Analyzes student intent and decides whether to respond directly or invoke specialized tools.
- 'tools': LangGraph ToolNode that executes the selected college tools.

Conditional Flow:
- START -> chatbot
- chatbot -> (has tool_calls?) -> tools
- chatbot -> (no tool_calls)  -> END
- tools -> chatbot (to synthesize final student response)
"""

from typing import Dict, Any, Optional
from langchain_core.messages import HumanMessage, BaseMessage
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from tools.college_tools import college_tools_list
from agent.llm_factory import get_llm


def create_college_agent(checkpointer: Optional[Any] = None):
    """Builds and compiles the LangGraph state machine for the College Information Assistant."""
    if checkpointer is None:
        checkpointer = MemorySaver()
        
    llm = get_llm()
    # Bind the 4 required tools + faculty/policy tool to the LLM
    llm_with_tools = llm.bind_tools(college_tools_list)
    
    # Define chatbot node
    def chatbot_node(state: MessagesState):
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}
        
    # Tool execution node
    tool_node = ToolNode(college_tools_list)
    
    # Construct LangGraph StateGraph
    workflow = StateGraph(MessagesState)
    
    # Register Nodes
    workflow.add_node("chatbot", chatbot_node)
    workflow.add_node("tools", tool_node)
    
    # Establish Edges & Conditional Routing
    workflow.add_edge(START, "chatbot")
    workflow.add_conditional_edges("chatbot", tools_condition)
    workflow.add_edge("tools", "chatbot")
    
    # Compile graph with checkpointing memory
    app = workflow.compile(checkpointer=checkpointer)
    return app


def run_query(query: str, thread_id: str = "default_student", agent_app: Optional[Any] = None) -> Dict[str, Any]:
    """Helper function to execute a query against the LangGraph agent and retrieve trace details."""
    if agent_app is None:
        agent_app = create_college_agent()
        
    config = {"configurable": {"thread_id": thread_id}}
    
    # Get initial message count if thread exists
    current_state = agent_app.get_state(config)
    initial_count = len(current_state.values.get("messages", [])) if current_state and current_state.values else 0
    
    input_message = HumanMessage(content=query)
    
    # Stream/Invoke through graph
    final_state = agent_app.invoke({"messages": [input_message]}, config=config)
    all_messages = final_state.get("messages", [])
    new_messages = all_messages[initial_count:] if initial_count < len(all_messages) else all_messages
    
    # Collect execution trace details for UI and debugging
    tool_executions = []
    final_reply = ""
    
    for msg in new_messages:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_executions.append({
                    "tool": tc.get("name"),
                    "args": tc.get("args")
                })
        elif msg.type == "ai" and msg.content:
            final_reply = msg.content
            
    return {
        "reply": final_reply or (all_messages[-1].content if all_messages else "No response generated."),
        "tools_called": tool_executions,
        "message_count": len(all_messages)
    }
