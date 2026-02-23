import os
import subprocess
from ..state.schema import GraphState

def runner_node(state: GraphState) -> GraphState:
    """Writes the test code to disk and executes pytest."""
    print("---EXECUTING TESTS---")
    
    sandbox_dir = "_repo_sandbox"
    test_path = os.path.join(sandbox_dir, "tests", "test_calculator.py")
    
    # Write the code
    os.makedirs(os.path.dirname(test_path), exist_ok=True)
    with open(test_path, 'w') as f:
        f.write(state["generated_test_code"])
        
    print(f"Wrote generated test code to {test_path}")

    # Ensure PYTHONPATH resolves correctly inside the sandbox
    env = os.environ.copy()
    env["PYTHONPATH"] = f"src:.:{env.get('PYTHONPATH', '')}"
    
    try:
        result = subprocess.run(
            ["pytest", "tests/test_calculator.py", "-v"],
            cwd=sandbox_dir,
            capture_output=True,
            text=True,
            env=env
        )
        
        output = result.stdout + "\n" + result.stderr
        
        if result.returncode == 0:
            print("✅ Tests Passed!")
            return {"test_results": "PASS", "error_logs": "No errors."}
        else:
            print("❌ Tests Failed!")
            # Determine if it's a syntax error (ModuleNotFoundError, SyntaxError) or assertion failure
            if "ModuleNotFoundError" in output or "ImportError" in output or "SyntaxError" in output or "IndentationError" in output:
                return {"test_results": "SYNTAX_ERROR", "error_logs": output}
            else:
                return {"test_results": "BUSINESS_LOGIC_FAIL", "error_logs": output}
                
    except Exception as e:
        return {"test_results": "SYNTAX_ERROR", "error_logs": str(e)}
