# Production-Grade AI Testing Wrapper (LangGraph Architecture)

This repository contains an enterprise-level, multi-agent AI framework for automating software testing. Driven by **LangGraph**, it triggers on new feature branches, performs Git Diff delta analysis, writes highly-targeted unit tests, and automatically submits Pull Requests—all while utilizing strict state management and conditional Human-In-The-Loop (HITL) error recovery.

## Why LangGraph? (V2 Architecture)
Initially prototyped in CrewAI, this system was migrated to LangGraph to solve critical production challenges:
1. **Deterministic State Management:** Instead of agents passing hallucinated strings, LangGraph passes a strict Pydantic `GraphState` object containing the `git_diff_content` and `test_plan`.
2. **Conditional Retry Routing:** If the AI writes a test with a syntax error, LangGraph natively routes back to the `CoderNode` to self-correct up to 3 times before failing gracefully.
3. **Resiliency:** Built-in `tenacity` decorators handle transient GitHub API rate limits. 

## Workflow Logic (The Graph)
1. **Setup Node**: Clones the repository locally and checks out the `--feature-branch` into an isolated `_repo_sandbox`.
2. **Analyzer Node**: Computes the exact `git diff` against `--base-branch`. Uses `gpt-4o-mini` with `with_structured_output` to generate a strict JSON `TestPlan`. (If no diffs, it terminates early to save tokens).
3. **Coder Node**: Uses `gpt-4o` to write `pytest` code executing the `TestPlan`. 
4. **Runner Node**: Executes `pytest` natively inside the sandbox.
   - *Condition 1 (Pass):* Routes to Releaser.
   - *Condition 2 (Syntax Error):* Routes back to Coder (Self-Correction loop).
   - *Condition 3 (Logic Error):* Halts execution for Human Intervention (HITL).
5. **Releaser Node**: Commits the passing test file and automatically requests a Pull Request against `main`.

## Prerequisites
- **Python 3.11+**
- **uv** package manager
- **GitHub PAT** (Personal Access Token) with Repo permissions
- **OpenAI API Key**

## Local Execution
1. Clone the project and initialize the environment:
```bash
uv init
uv sync
```
2. Create a `.env` file from the example:
```bash
cp .env.example .env
# Add your OPENAI_API_KEY and GITHUB_TOKEN
```
3. Run the LangGraph Wrapper:
```bash
python main.py --repo "Owner/Repository_Name" --feature-branch "feature/awesome-new-logic"
```
