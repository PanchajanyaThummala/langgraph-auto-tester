import os
from github import Github
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3))
def commit_and_create_pr(repo_name: str, feature_branch: str, base_branch: str, file_path: str, file_content: str, commit_message: str, pr_title: str, pr_body: str) -> str:
    """Commits test file and opens a remote PR, handling existing files and PRs natively."""
    g = Github(os.getenv("GITHUB_TOKEN"))
    repo = g.get_repo(repo_name)
    
    # Handle create or update
    try:
        contents = repo.get_contents(file_path, ref=feature_branch)
        repo.update_file(contents.path, commit_message, file_content, contents.sha, branch=feature_branch)
        action = "Updated"
    except Exception:
        repo.create_file(file_path, commit_message, file_content, branch=feature_branch)
        action = "Created"
        
    # Check for existing PR
    pulls = repo.get_pulls(state='open', head=f"{repo.owner.login}:{feature_branch}", base=base_branch)
    if pulls.totalCount > 0:
        return f"✅ {action} test file. PR already exists at {pulls[0].html_url}"
        
    # Create PR
    pr = repo.create_pull(
        title=pr_title,
        body=pr_body,
        head=feature_branch,
        base=base_branch
    )
    return f"✅ {action} test file. Created New Pull Request: {pr.html_url}"
