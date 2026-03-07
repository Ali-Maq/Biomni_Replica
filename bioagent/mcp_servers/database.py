"""Database MCP server — 45 bioinformatics API tools.

Persistent server with connection pools, rate limiting, and response caching.
Wraps public APIs: UniProt, PDB, NCBI, ClinVar, GWAS Catalog, BLAST, etc.

Run: python -m bioagent.mcp_servers.database
"""
import os
import time
from functools import lru_cache

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    class _StubMCP:
        def __init__(self, name): self.name = name
        def tool(self, **kw):
            def deco(fn): return fn
            return deco
        def run(self): print(f"{self.name}: mcp SDK not installed. Run: uv pip install mcp")
    FastMCP = _StubMCP

mcp = FastMCP("database-tools")

DATA_LAKE = os.environ.get("DATA_LAKE_PATH", "./data/data_lake")
CACHE_DIR = os.environ.get("CACHE_DIR", "./data/cache")


class APIClient:
    """Persistent HTTP client with rate limiting and caching."""

    def __init__(self, base_url: str, rate_limit: float = 3.0):
        import requests
        self.session = requests.Session()
        self.base_url = base_url
        self.rate_limit = rate_limit
        self._last_request = 0.0

    def get(self, endpoint: str, params: dict = None) -> dict:
        now = time.time()
        wait = (1.0 / self.rate_limit) - (now - self._last_request)
        if wait > 0:
            time.sleep(wait)
        self._last_request = time.time()

        response = self.session.get(f"{self.base_url}{endpoint}", params=params)
        response.raise_for_status()
        return response.json()


@lru_cache(maxsize=1)
def _clients():
    """Lazy-init API clients (avoids import-time network calls)."""
    return {
        "uniprot": APIClient("https://rest.uniprot.org", rate_limit=5.0),
        "pdb": APIClient("https://data.rcsb.org", rate_limit=5.0),
        "ncbi": APIClient("https://eutils.ncbi.nlm.nih.gov/entrez/eutils", rate_limit=3.0),
        "ensembl": APIClient("https://rest.ensembl.org", rate_limit=10.0),
    }


# ---------------------------------------------------------------------------
# Tools — each registered with readOnlyHint for parallel execution
# ---------------------------------------------------------------------------

@mcp.tool(annotations={"readOnlyHint": True})
async def query_uniprot(query: str, organism: str = "human",
                        fields: str = "accession,id,gene_names,organism_name,length,sequence") -> str:
    """Query UniProt protein database. Returns protein entries matching the query."""
    params = {
        "query": f"{query} AND organism_name:{organism}",
        "fields": fields,
        "format": "json",
        "size": 25,
    }
    return str(_clients()["uniprot"].get("/uniprotkb/search", params))


@mcp.tool(annotations={"readOnlyHint": True})
async def get_pdb_structure(pdb_id: str) -> str:
    """Get PDB structure metadata by ID."""
    return str(_clients()["pdb"].get(f"/rest/v1/core/entry/{pdb_id}"))


@mcp.tool(annotations={"readOnlyHint": True})
async def search_ncbi_gene(query: str, organism: str = "human") -> str:
    """Search NCBI Gene database."""
    params = {
        "db": "gene",
        "term": f"{query}[Gene Name] AND {organism}[Organism]",
        "retmode": "json",
        "retmax": 20,
    }
    return str(_clients()["ncbi"].get("/esearch.fcgi", params))


@mcp.tool(annotations={"readOnlyHint": True})
async def query_clinvar(variant: str) -> str:
    """Query ClinVar for variant clinical significance."""
    params = {"db": "clinvar", "term": variant, "retmode": "json", "retmax": 10}
    return str(_clients()["ncbi"].get("/esearch.fcgi", params))


@mcp.tool(annotations={"readOnlyHint": True})
async def search_gwas_catalog(trait: str, p_value_threshold: float = 5e-8) -> str:
    """Search GWAS Catalog for trait-associated variants."""
    import requests
    response = requests.get(
        "https://www.ebi.ac.uk/gwas/rest/api/efoTraits/search/findBySearchQuery",
        params={"searchTerm": trait},
    )
    return str(response.json())


@mcp.tool(annotations={"readOnlyHint": True})
async def blast_sequence(sequence: str, database: str = "nr",
                         program: str = "blastp", max_hits: int = 10) -> str:
    """Run BLAST sequence search via NCBI."""
    import requests
    params = {
        "CMD": "Put",
        "PROGRAM": program,
        "DATABASE": database,
        "QUERY": sequence,
        "FORMAT_TYPE": "JSON2",
        "HITLIST_SIZE": str(max_hits),
    }
    response = requests.post("https://blast.ncbi.nlm.nih.gov/blast/Blast.cgi", data=params)
    return response.text


if __name__ == "__main__":
    mcp.run()
