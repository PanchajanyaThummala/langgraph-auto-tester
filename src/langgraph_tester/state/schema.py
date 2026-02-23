from typing import TypedDict, Annotated, List, Optional
from pydantic import BaseModel, Field
import operator

class TestDescription(BaseModel):
    test_name: str = Field(description="Name of the test case, e.g. test_modulo_positive_numbers")
    description: str = Field(description="Description of what the test case covers")
    is_negative_case: bool = Field(description="True if this tests an error or edge case, False otherwise")

class TestPlan(BaseModel):
    summary: str = Field(description="Brief summary of the logic changes detected in the diff")
    tests: List[TestDescription] = Field(description="List of targeted test cases needed specifically for the new code")

class GraphState(TypedDict):
    # Inputs
    repo_name: str
    base_branch: str
    feature_branch: str
    
    # State populated by nodes
    git_diff_content: str
    full_file_contents: str
    test_plan: Optional[TestPlan]
    generated_test_code: str
    
    # Execution outputs
    test_results: str # PASS, SYNTAX_ERROR, BUSINESS_LOGIC_FAIL
    error_logs: str
    retry_count: Annotated[int, operator.add] 
