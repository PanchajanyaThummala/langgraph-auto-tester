import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from ..state.schema import GraphState

def coder_node(state: GraphState) -> GraphState:
    """Takes the test plan and writes a pytest file."""
    print("---WRITING TESTS---")
    
    if not state.get("test_plan"):
        return {"generated_test_code": "No tests planned."}

    # Format the Test Plan into a string for the LLM
    plan = state["test_plan"]
    plan_text = f"Objective: {plan.summary}\nCases to Author:\n"
    for test in plan.tests:
        plan_text += f"- {test.test_name} (Negative: {test.is_negative_case}): {test.description}\n"

    llm = ChatOpenAI(model="gpt-4o", temperature=0) # using 4o for superior python coding
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert Test Automation Engineer. Write a complete pytest script based on the provided Test Plan. ONLY output raw, valid python code. No markdown formatting, no backticks, no explanatory text. Ensure you import the tested functions properly assuming they live in 'src/'. Include tests for edge cases."),
        ("human", "Here is the raw git diff:\n{diff}\n\nHere is the full context of those files:\n{context}\n\nHere is the exact Test Plan you must execute:\n{plan}")
    ])
    
    coder = prompt | llm
    
    # We pass the full context + diff so the coder knows exactly what the imports should be
    test_code_msg = coder.invoke({
        "diff": state["git_diff_content"], 
        "context": state["full_file_contents"], 
        "plan": plan_text
    })
    
    # Clean the output if it accidentally includes markdown blocks
    raw_code = test_code_msg.content.strip()
    if raw_code.startswith("```python"):
        raw_code = raw_code[9:]
    if raw_code.startswith("```"):
        raw_code = raw_code[3:]
    if raw_code.endswith("```"):
        raw_code = raw_code[:-3]
        
    return {"generated_test_code": raw_code.strip()}
