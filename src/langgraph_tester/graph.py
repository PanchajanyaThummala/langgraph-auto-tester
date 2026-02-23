import os
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from .state.schema import GraphState
from .tools.git_tools import clone_and_checkout_sandbox
from .nodes.analyzer import analyzer_node
from .nodes.coder import coder_node
from .nodes.runner import runner_node
from .nodes.releaser import releaser_node

# --- ROUTER FUNCTIONS ---

def route_after_analyzer(state: GraphState) -> Literal["coder_node", "__end__"]:
    """If no diffs found, end early."""
    if state.get("test_plan") is None:
        print("No changes detected. Ending pipeline.")
        return "__end__"
    return "coder_node"

def route_after_runner(state: GraphState) -> Literal["releaser_node", "coder_node", "__end__"]:
    """Determines the next step based on test execution results."""
    result = state.get("test_results")
    
    if result == "PASS":
        return "releaser_node"
        
    elif result == "SYNTAX_ERROR":
        # Check retry limit
        if state.get("retry_count", 0) >= 3:
            print(f"❌ Max retries reached for Syntax Errors. Ending Execution. Logs:\n{state['error_logs']}")
            return "__end__"
        print("🔄 Syntax Error detected. Routing back to Coder Node for self-correction.")
        return "coder_node"
        
    elif result == "BUSINESS_LOGIC_FAIL":
        print("🚨 DEVELOPER BUG DETECTED: The business logic fails the requested tests.")
        print(f"Ending pipeline cleanly for Human Intervention. Error Logs:\n{state['error_logs']}")
        return "__end__"
        
    return "__end__"

# --- INIT NODE (Setup Env) ---
def setup_node(state: GraphState) -> GraphState:
    print(f"---SETUP: Cloned {state['repo_name']} on {state['feature_branch']}---")
    clone_and_checkout_sandbox(state["repo_name"], state["feature_branch"])
    return {"retry_count": 0} # initialize the retry state counter

# --- BUILD GRAPH ---

def create_agent_graph():
    workflow = StateGraph(GraphState)
    
    # Add Nodes
    workflow.add_node("setup_node", setup_node)
    workflow.add_node("analyzer_node", analyzer_node)
    workflow.add_node("coder_node", coder_node)
    workflow.add_node("runner_node", runner_node)
    workflow.add_node("releaser_node", releaser_node)
    
    # Define Edges
    workflow.add_edge(START, "setup_node")
    workflow.add_edge("setup_node", "analyzer_node")
    workflow.add_conditional_edges("analyzer_node", route_after_analyzer)
    workflow.add_edge("coder_node", "runner_node")
    workflow.add_conditional_edges("runner_node", route_after_runner)
    workflow.add_edge("releaser_node", END)
    
    # Compile
    checkpointer = MemorySaver()
    app = workflow.compile(checkpointer=checkpointer)
    return app
