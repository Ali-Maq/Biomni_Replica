# Biomni System Architecture

## High-Level Overview

Biomni is a general-purpose biomedical AI agent from Stanford (SNAP lab). It combines LLM reasoning with a massive library of biomedical tools, a curated data lake, and retrieval-augmented planning to autonomously execute research tasks. This repo is a pure Python library/SDK — no web frontend is included.

```
                        User Code
   agent = A1(path='./data', llm='claude-sonnet-...')
   agent.go("Predict ADMET for compound...")
                           |
            +--------------v--------------+
            |       A1 Agent (a1.py)      |
            |  +------------------------+ |
            |  | LangGraph State Machine| |
            |  | Plan > Execute > Loop  | |
            |  +------------------------+ |
            +--+----------+----------+----+
               |          |          |
      +--------v---+ +---v----+ +--v----------+
      | Tool       | | Data   | | Software    |
      | Retriever  | | Lake   | | Libraries   |
      | (LLM-based)| | (~11GB)| | (100+ pkgs) |
      +------------+ +--------+ +-------------+
```

## Directory Structure

| Path | Purpose |
|------|---------|
| `biomni/` | Core Python package |
| `biomni/agent/` | Agent implementations (A1, ReAct, QA, PaperTaskExtractor) |
| `biomni/tool/` | 18 biomedical domain tool modules (~24,600 lines) |
| `biomni/tool/tool_description/` | API schema definitions for each tool module |
| `biomni/model/` | Retriever for intelligent tool selection |
| `biomni/task/` | Benchmark task definitions (LabBench, HLE) |
| `biomni/biorxiv_scripts/` | Scripts to mine bioRxiv papers for new tool ideas |
| `biomni_env/` | Environment setup (conda, R, CLI tools) |
| `tutorials/` | Jupyter notebook tutorials |

## Core Agent Architecture (`biomni/agent/`)

### A1 Agent (`a1.py`) — Primary Entry Point

The main agent users interact with. Implements a multi-step pipeline:

**Initialization:**
1. Creates/verifies the data directory
2. Downloads the data lake (~11GB zip from S3) if not present
3. Loads all tool API schemas via `read_module2api()` (18 `tool_description/*.py` files)
4. Initializes the LLM (Claude or GPT) via `get_llm()`
5. Creates `ToolRegistry` + `ToolRetriever` for smart tool selection
6. Calls `self.configure()` to build the LangGraph state machine

**State machine flow:**
```
START -> planner -> tool_selector -> executor (loops) -> summarizer -> END
```

**`go(prompt)` method:**
1. If `use_tool_retriever=True`: LLM-based retrieval selects relevant tools, data lake items, and libraries
2. Ensures `run_python_repl` is always available
3. Rebuilds the LangGraph agent with only selected tools
4. Streams execution with `recursion_limit=50`
5. Returns execution log and final answer

### ReAct Agent (`react.py`)

Simpler ReAct (Reason + Act) pattern using LangGraph with two nodes (`agent` and `tools`). Supports configurable modes: plan, reflect, data_lake access, library access, code-only search. Wraps all tools with multiprocessing-based timeouts (default 600s).

### QA LLM Agent (`qa_llm.py`)

Minimal agent that sends the prompt directly to the LLM without tools. Used as a baseline for benchmarks.

### PaperTaskExtractor (`env_collection.py`)

Reads academic papers, chunks them, extracts computational tasks/databases/software, and consolidates into structured JSON for tool discovery.

## LLM Layer (`biomni/llm.py`)

Factory function `get_llm()` returning a LangChain chat model:
- **Anthropic**: `ChatAnthropic` (Claude models) — default, max_tokens=8192
- **OpenAI**: `ChatOpenAI` (GPT models)
- **Azure OpenAI**: `AzureChatOpenAI`

## Tool System (`biomni/tool/`)

18 domain-specific modules with ~24,600 lines of tool code:

| Module | Lines | Domain |
|--------|-------|--------|
| `database.py` | 3,893 | Database queries (NCBI, UniProt, PDB, OpenTargets, etc.) |
| `molecular_biology.py` | 2,220 | Sequence analysis, BLAST, primer design |
| `pharmacology.py` | 1,960 | ADMET prediction, drug-target interaction |
| `immunology.py` | 1,968 | TCR analysis, immune cell profiling |
| `genetics.py` | 1,670 | GWAS, variant annotation, gene-disease |
| `microbiology.py` | 1,618 | Microbial genomics, phylogenetics |
| `genomics.py` | 1,513 | scRNA-seq, cell type annotation, GSEA |
| `bioengineering.py` | 1,387 | Protein engineering, sequence design |
| `physiology.py` | 1,359 | Physiological modeling |
| `synthetic_biology.py` | 1,344 | Gene circuit design, CRISPR |
| `pathology.py` | 1,034 | Pathology image analysis |
| `biochemistry.py` | 1,026 | Protein structure, molecular properties |
| `cancer_biology.py` | 950 | Cancer genomics, COSMIC data |
| `systems_biology.py` | 909 | Network analysis, pathway modeling |
| `cell_biology.py` | 742 | Cell biology assays |
| `biophysics.py` | 513 | Biophysical simulations |
| `literature.py` | 310 | PubMed/literature search |
| `support_tools.py` | 90 | Python REPL, source code reader |

### Tool Registration Architecture

Each domain has two corresponding files:
1. **`tool/<domain>.py`** — Actual function implementations
2. **`tool/tool_description/<domain>.py`** — API schema dicts (name, description, parameters)

`read_module2api()` loads all 18 description modules into a `module2api` dict.

### Tool-to-LangChain Conversion

`api_schema_to_langchain_tool()` converts API schemas into LangChain `StructuredTool` objects by dynamically importing functions, wrapping with error handling, and creating Pydantic input models.

### `run_python_repl` — Always-Available Escape Hatch

A persistent Python REPL in `support_tools.py` that executes arbitrary code in a shared namespace. Always included in the agent's toolset.

## Tool Retrieval System (`biomni/model/retriever.py`)

LLM-based retrieval approach:
1. Formats all tools/data/libraries into a prompt
2. LLM selects relevant resource indices
3. Regex-based parsing of `TOOLS: [0, 3, 5]`, `DATA_LAKE: [1, 2]`, `LIBRARIES: [0, 4]`
4. Returns selected subset

## Data Lake & Environment (`biomni/env_desc.py`)

- **`data_lake_dict`**: ~78 curated biomedical datasets (COSMIC, MSigDB, GTEx, DisGeNET, GWAS, etc.)
- **`library_content_dict`**: 100+ software packages (biopython, scanpy, rdkit, PyMOL, etc.)

Both injected into the agent's system prompt.

## Benchmark System (`biomni/task/`)

- **`base_task`**: Abstract base with `get_example()`, `get_iterator()`, `evaluate()`, `output_class()`
- **`lab_bench`**: LabBench biology multiple-choice (DbQA, SeqQA)
- **`humanity_last_exam`**: Biology/Medicine from HLE dataset

## Key Data Flow

```
User prompt
    |
    v
A1.__init__() --> Downloads data lake (~11GB) from S3
    |              Loads 18 tool description modules
    |              Initializes ToolRegistry + ToolRetriever
    |
    v
A1.go(prompt)
    |
    +-> ToolRetriever.prompt_based_retrieval()
    |       |-- Formats all tools/data/libraries for LLM
    |       |-- LLM selects relevant subset
    |       +-- Returns selected tools + data + libraries
    |
    +-> Builds LangGraph with selected tools
    |
    +-> Streams through StateGraph:
            |-- Planner: Creates research plan
            |-- Tool Selector: Refines tool selection
            |-- Executor: ReAct loop (up to 50 iterations)
            |    |-- LLM reasons about next step
            |    |-- Calls tool (with timeout)
            |    |-- Observes result
            |    +-- Repeats or concludes
            +-- Summarizer: Formats final answer
```

## Key Dependencies

- **LangChain + LangGraph**: Agent orchestration, tool binding, state machines
- **Pydantic**: Input validation for all tools
- **Anthropic/OpenAI SDKs**: LLM access (via LangChain wrappers)
- **Domain Libraries**: scanpy, gget, rdkit, biopython, gseapy, lifelines, etc.

## Design Patterns

1. **Two-tier tool architecture**: Schema definitions separated from implementations for lightweight registration/retrieval
2. **LLM-as-retriever**: LLM selects relevant tools instead of embedding-based retrieval
3. **Always-available code execution**: `run_python_repl` always injected as escape hatch
4. **Timeout protection**: All tools wrapped with process/thread-level timeouts (600s default)
5. **Extensible tool system**: `add_tool()` adds custom functions at runtime with LLM-generated API schemas
6. **Structured output extraction**: Pydantic models parse agent logs for benchmarking
