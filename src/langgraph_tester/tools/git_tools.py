import os
import subprocess
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3))
def clone_and_checkout_sandbox(repo_name: str, branch: str) -> str:
    """Clones repo into isolated sandbox and checks out branch."""
    repo_url = f"https://github.com/{repo_name}.git"
    sandbox_dir = "_repo_sandbox"
    
    if os.path.exists(sandbox_dir):
        subprocess.run(["rm", "-rf", sandbox_dir], check=True)
        
    subprocess.run(["git", "clone", repo_url, sandbox_dir], check=True, capture_output=True, text=True)
    subprocess.run(["git", "checkout", branch], cwd=sandbox_dir, check=True, capture_output=True, text=True)
    return sandbox_dir

@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3))
def get_git_diff(base_branch: str, feature_branch: str) -> str:
    """Gets raw git diff inside sandbox."""
    sandbox_dir = "_repo_sandbox"
    subprocess.run(["git", "fetch", "origin", base_branch], cwd=sandbox_dir, check=True, capture_output=True)
    
    result = subprocess.run(
        ["git", "diff", f"origin/{base_branch}...{feature_branch}"],
        cwd=sandbox_dir,
        capture_output=True,
        text=True,
        check=True
    )
    return result.stdout if result.stdout else "No differences found."

def read_sandbox_file(file_path: str) -> str:
    sandbox_path = os.path.join("_repo_sandbox", file_path)
    try:
        with open(sandbox_path, 'r') as f:
            return f.read()
    except FileNotFoundError:
        return ""
