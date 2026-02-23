from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from ..state.schema import GraphState, TestPlan
from ..tools.git_tools import get_git_diff, read_sandbox_file

def analyzer_node(state: GraphState) -> GraphState:
    """Calculates diff and generates structured test plan."""
    print("---ANALYZING DIFF---")
    
    # Get physical diff
    diff_content = get_git_diff(state["base_branch"], state["feature_branch"])
    
    if "No differences found" in diff_content:
        # Pass empty test plan handled by conditional routing
        return {"git_diff_content": diff_content, "test_plan": None}
        
    # Read files for full context (simplification: looking for python files in diff)
    full_context = ""
    for line in diff_content.split('\n'):
        if line.startswith("+++ b/") and line.endswith(".py"):
            file_name = line[6:]
            full_context += f"--- {file_name} ---\n{read_sandbox_file(file_name)}\n\n"
            
    # LLM Interaction for Structured Output
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    structured_llm = llm.with_structured_output(TestPlan)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert Senior QA Architect. Your job is to analyze the Git Diff and full file context, identify EXACTLY what NEW logic was added, and output a strict Test Plan outlining what 100% needs to be tested."),
        ("human", "Here is the Git Diff showing what changed:\n{diff}\n\nHere is the full context of those files:\n{context}\n\nProvide the Test Plan.")
    ])
    
    analyzer = prompt | structured_llm
    test_plan = analyzer.invoke({"diff": diff_content, "context": full_context})
    
    return {"git_diff_content": diff_content, "full_file_contents": full_context, "test_plan": test_plan}
