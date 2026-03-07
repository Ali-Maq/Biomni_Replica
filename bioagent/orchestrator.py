"""GPU-Accelerated Biomedical Agent — Claude Agent SDK Orchestrator.

Entry point for running the biomedical research agent.
Uses 15 Skills (progressive disclosure) + 3 MCP Servers (persistent state).

Usage:
    python -m bioagent.orchestrator "Annotate cell types in /data/pbmc.h5ad"
    python -m bioagent.orchestrator --resume <session_id> "Continue the analysis"
"""
import asyncio
import sys
from typing import Optional, Tuple

from claude_agent_sdk import (
    AgentDefinition,
    ClaudeAgentOptions,
    ResultMessage,
    SystemMessage,
    query,
)

SYSTEM_PROMPT = """
You are a GPU-accelerated biomedical research agent.

You have access to:
- 15 SKILLS (progressive disclosure) covering: genomics, pharmacology,
  immunology, genetics, molecular biology, cell biology, cancer biology,
  microbiology, biochemistry, biophysics, bioengineering, pathology,
  physiology, synthetic biology, systems biology. Each skill bundles
  GPU-accelerated scripts and reference data.
- 3 MCP SERVERS (always-on) for: database queries (45 APIs), literature
  search (7 tools), and GPU inference services (DiffDock, ESMFold, etc.)
- Subagents for parallel exploration.

WORKFLOW:
1. Analyze the user's research question
2. Create a numbered plan with checkboxes
3. Use Skills for domain-specific analysis (scripts run via Bash)
4. Use MCP tools for database queries and literature search
5. Read Skill reference/ files when you need dataset schemas or examples
6. Synthesize results and provide a final answer

IMPORTANT:
- Skill scripts auto-detect GPU availability and use rapids/CUDA when present.
- Script code stays out of context — only JSON output enters your context.
- For DL inference (docking, folding, segmentation), scripts call the
  persistent gpu-services MCP server via HTTP.
- Read Skill reference/ files for dataset column names and example queries.
- If a script fails with ImportError, install with: uv pip install <pkg>
"""


def _mcp_server(domain: str) -> dict:
    """Return MCP server config for a biomedical domain."""
    return {
        "command": "uv",
        "args": ["run", "python", "-m", f"bioagent.mcp_servers.{domain}"],
        "env": {
            "DATA_LAKE_PATH": "./data/data_lake",
            "MODEL_DIR": "./data/models",
            "CACHE_DIR": "./data/cache",
            "GPU_BACKEND": "auto",
        },
    }


async def run_biomedical_agent(
    user_query: str,
    data_dir: str = "./data",
    resume_session: Optional[str] = None,
    effort: str = "high",
    max_budget: float = 10.0,
) -> Tuple[Optional[str], Optional[str]]:
    """Run the biomedical research agent.

    Args:
        user_query: The research question or task
        data_dir: Working directory for data files
        resume_session: Session ID to resume (optional)
        effort: Reasoning effort level (low/medium/high/max)
        max_budget: Maximum API cost in USD

    Returns:
        Tuple of (result_text, session_id)
    """
    session_id = None

    options_kwargs = dict(
        cwd=data_dir,
        system_prompt=SYSTEM_PROMPT,
        model="claude-opus-4-6",
        thinking={"type": "adaptive"},

        # --- Tools ---
        allowed_tools=[
            "Read", "Write", "Bash", "Glob", "Grep",
            "Task", "ToolSearch", "TodoWrite", "Skill",
        ],
        setting_sources=["project"],  # Loads CLAUDE.md + .claude/skills/
        effort=effort,

        # --- MCP Servers (3 persistent-state services) ---
        mcp_servers={
            "database": _mcp_server("database"),
            "literature": _mcp_server("literature"),
            "gpu-services": _mcp_server("gpu_services"),
        },

        # --- Subagents ---
        agents={
            "data-explorer": AgentDefinition(
                description="Explores datasets in the data lake. Use for "
                            "understanding data schemas, column names, "
                            "and basic statistics before analysis.",
                prompt="You are a data exploration specialist. "
                       "Examine the requested dataset and report its "
                       "schema, shape, sample rows, and relevant columns.",
                tools=["Read", "Bash", "Glob", "Grep"],
            ),
            "literature-reviewer": AgentDefinition(
                description="Searches biomedical literature for context. "
                            "Use when the user needs background on a gene, "
                            "disease, pathway, or drug.",
                prompt="You are a biomedical literature specialist. "
                       "Search PubMed, arXiv, and Google Scholar for "
                       "relevant papers and summarize findings.",
                tools=["Bash", "WebSearch", "WebFetch"],
            ),
            "gpu-compute": AgentDefinition(
                description="Runs GPU-accelerated analysis tasks. Use for "
                            "single-cell analysis, molecular docking, "
                            "variant calling, or protein folding.",
                prompt="You are a GPU compute specialist. Execute the "
                       "requested analysis using GPU-accelerated tools. "
                       "Report results with timings.",
                tools=["Bash", "Read", "Write", "Skill"],
            ),
        },

        # --- Safety ---
        permission_mode="acceptEdits",
        max_turns=50,
        max_budget_usd=max_budget,
    )

    if resume_session:
        options_kwargs["resume"] = resume_session

    async for message in query(
        prompt=user_query,
        options=ClaudeAgentOptions(**options_kwargs),
    ):
        if isinstance(message, SystemMessage) and message.subtype == "init":
            session_id = message.session_id

        if isinstance(message, ResultMessage):
            if message.subtype == "success":
                return message.result, session_id
            elif message.subtype == "error_max_turns":
                print(f"Hit turn limit. Resume with session {session_id}.")
                return None, session_id
            elif message.subtype == "error_max_budget_usd":
                if message.total_cost_usd is not None:
                    print(f"Hit budget. Cost: ${message.total_cost_usd:.4f}")
                return None, session_id
            else:
                print(f"Stopped: {message.subtype}")
                return None, session_id

    return None, session_id


def main():
    import argparse

    parser = argparse.ArgumentParser(description="GPU-Accelerated Biomedical Agent")
    parser.add_argument("query", help="Research question or task")
    parser.add_argument("--data-dir", default="./data", help="Working directory")
    parser.add_argument("--resume", default=None, help="Session ID to resume")
    parser.add_argument("--effort", default="high",
                        choices=["low", "medium", "high", "max"])
    parser.add_argument("--budget", type=float, default=10.0,
                        help="Max API cost in USD")
    args = parser.parse_args()

    result, session_id = asyncio.run(
        run_biomedical_agent(
            args.query,
            data_dir=args.data_dir,
            resume_session=args.resume,
            effort=args.effort,
            max_budget=args.budget,
        )
    )

    if result:
        print("\n--- RESULT ---")
        print(result)
    print(f"\nSession ID: {session_id}")


if __name__ == "__main__":
    main()
