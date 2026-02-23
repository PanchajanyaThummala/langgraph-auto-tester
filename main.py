import os
import sys
import argparse
from dotenv import load_dotenv
from src.langgraph_tester.graph import create_agent_graph

load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="LangGraph AI Auto-Tester (Production Grade)")
    parser.add_argument("--repo", type=str, required=True, help="GitHub repository name (e.g., 'owner/repo')")
    parser.add_argument("--feature-branch", type=str, required=True, help="Feature branch containing new code")
    parser.add_argument("--base-branch", type=str, default="main", help="Base branch to compare against (default: main)")
    
    args = parser.parse_args()
    
    if not os.getenv("OPENAI_API_KEY") or not os.getenv("GITHUB_TOKEN"):
        print("❌ ERROR: OPENAI_API_KEY and GITHUB_TOKEN must be set in .env")
        sys.exit(1)

    print(f"🚀 Starting LangGraph AI Testing Framework for {args.repo} on branch '{args.feature_branch}'...\n")

    app = create_agent_graph()
    
    # LangGraph requires a specific config format for its Checkpointer memory
    config = {"configurable": {"thread_id": f"{args.repo}-{args.feature_branch}"}}
    
    # Initialize the strict State Object
    initial_state = {
        "repo_name": args.repo,
        "base_branch": args.base_branch,
        "feature_branch": args.feature_branch,
        "retry_count": 0
    }

    # Stream the graph execution with detailed verbosity
    try:
        print("\n" + "="*50)
        print("🤖 LANGGRAPH AGENT TEAM INITIALIZED")
        print("="*50 + "\n")
        
        # stream_mode="updates" yields the output of each node as it completes
        for event in app.stream(initial_state, config, stream_mode="updates"):
            for node_name, node_state in event.items():
                print(f"╭───────────────────────────────── 🤖 Node Finished: {node_name} ─────────────────────────────────╮")
                
                # Print specific outputs based on which node just finished to simulate CrewAI verbosity
                if node_name == "setup_node":
                    print(f"│ Re-initialized sandbox for {node_state.get('repo_name', '')}")
                    
                elif node_name == "analyzer_node":
                    diff = node_state.get('git_diff_content', '')
                    plan = node_state.get('test_plan')
                    diff_len = len(diff.splitlines()) if diff else 0
                    print(f"│ Processed Git Diff ({diff_len} lines).")
                    if plan:
                        print(f"│ Generated Test Plan: {plan.summary}")
                        for idx, test in enumerate(plan.tests, 1):
                            neg_flag = "[Edge Case] " if test.is_negative_case else ""
                            print(f"│  {idx}. {neg_flag}{test.test_name}: {test.description}")
                    else:
                        print("│ No test plan generated.")

                elif node_name == "coder_node":
                    code = node_state.get('generated_test_code', '')
                    code_lines = len(code.splitlines()) if code else 0
                    print(f"│ Wrote Pytest File ({code_lines} lines of python).")

                elif node_name == "runner_node":
                    result = node_state.get('test_results', '')
                    print(f"│ Test Execution Result: {result}")
                    if result != "PASS":
                        print(f"│ Error Details: {node_state.get('error_logs', '').splitlines()[-1]}")

                elif node_name == "releaser_node":
                    print(f"│ Pushed passing tests to GitHub successfully.")
                    
                print("╰" + "─"*81 + "╯\n")

        print(f"\n✅ LangGraph Execution Completed Successfully for {args.repo}!")
    except Exception as e:
        print(f"\n❌ FATAL: Execution halted unexpectedly.\n{str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
