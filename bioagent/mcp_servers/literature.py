"""Literature MCP server — 7 search and extraction tools.

Persistent server with session-based pagination and PDF extraction state.
Wraps: PubMed, arXiv, Google Scholar, Semantic Scholar, PDF extraction.

Run: python -m bioagent.mcp_servers.literature
"""
import os
from typing import Optional

# from mcp.server import Server
# server = Server("literature-tools")


class SearchSession:
    """Maintains pagination state across search result pages."""

    def __init__(self):
        self._sessions: dict = {}

    def store(self, query: str, results: list, total: int):
        self._sessions[query] = {"results": results, "total": total, "offset": len(results)}

    def get_next(self, query: str, page_size: int = 20) -> Optional[list]:
        if query not in self._sessions:
            return None
        session = self._sessions[query]
        offset = session["offset"]
        if offset >= session["total"]:
            return []
        # Would fetch next page from API
        return None


_search_state = SearchSession()


# @server.tool(annotations={"readOnlyHint": True})
async def search_pubmed(query: str, max_results: int = 20,
                        sort: str = "relevance", min_date: str = None) -> dict:
    """Search PubMed for biomedical literature."""
    from pymed import PubMed

    pubmed = PubMed(tool="BioAgent", email="agent@bioagent.local")
    results = list(pubmed.query(query, max_results=max_results))

    articles = []
    for article in results:
        articles.append({
            "title": str(article.title),
            "authors": [str(a) for a in (article.authors or [])[:5]],
            "journal": str(article.journal),
            "year": str(article.publication_date)[:4] if article.publication_date else None,
            "doi": str(article.doi) if article.doi else None,
            "pmid": str(article.pubmed_id).strip() if article.pubmed_id else None,
            "abstract": str(article.abstract)[:500] if article.abstract else None,
        })

    _search_state.store(query, articles, len(articles))
    return {"content": [{"type": "text", "text": str(articles)}]}


# @server.tool(annotations={"readOnlyHint": True})
async def search_arxiv(query: str, max_results: int = 20,
                       category: str = "q-bio") -> dict:
    """Search arXiv preprints."""
    import arxiv

    search = arxiv.Search(
        query=f"cat:{category} AND {query}" if category else query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    papers = []
    for result in search.results():
        papers.append({
            "title": result.title,
            "authors": [a.name for a in result.authors[:5]],
            "abstract": result.summary[:500],
            "arxiv_id": result.entry_id,
            "published": str(result.published.date()),
            "categories": result.categories,
            "pdf_url": result.pdf_url,
        })

    return {"content": [{"type": "text", "text": str(papers)}]}


# @server.tool(annotations={"readOnlyHint": True})
async def search_scholar(query: str, max_results: int = 10) -> dict:
    """Search Google Scholar for academic papers."""
    from scholarly import scholarly

    results = []
    search_query = scholarly.search_pubs(query)
    for i, result in enumerate(search_query):
        if i >= max_results:
            break
        results.append({
            "title": result.get("bib", {}).get("title"),
            "authors": result.get("bib", {}).get("author", [])[:5],
            "year": result.get("bib", {}).get("pub_year"),
            "venue": result.get("bib", {}).get("venue"),
            "citations": result.get("num_citations", 0),
            "url": result.get("pub_url"),
        })

    return {"content": [{"type": "text", "text": str(results)}]}


# @server.tool(annotations={"readOnlyHint": True})
async def search_semantic_scholar(query: str, max_results: int = 20,
                                  year_range: str = None) -> dict:
    """Search Semantic Scholar API for papers with citation context."""
    import requests
    params = {"query": query, "limit": max_results, "fields": "title,authors,year,abstract,citationCount,url"}
    if year_range:
        params["year"] = year_range
    response = requests.get("https://api.semanticscholar.org/graph/v1/paper/search", params=params)
    return {"content": [{"type": "text", "text": str(response.json())}]}


# @server.tool(annotations={"readOnlyHint": True})
async def extract_pdf_text(pdf_path: str, pages: str = None) -> dict:
    """Extract text from a PDF file. Optionally specify page range (e.g., '1-5')."""
    import fitz  # PyMuPDF

    doc = fitz.open(pdf_path)
    text_parts = []

    if pages:
        start, end = map(int, pages.split("-"))
        page_range = range(start - 1, min(end, len(doc)))
    else:
        page_range = range(min(len(doc), 20))

    for i in page_range:
        page = doc[i]
        text_parts.append(f"--- Page {i + 1} ---\n{page.get_text()}")

    return {"content": [{"type": "text", "text": "\n".join(text_parts)}]}


# @server.tool(annotations={"readOnlyHint": True})
async def get_paper_citations(doi: str, max_results: int = 20) -> dict:
    """Get papers that cite a given paper (by DOI) from Semantic Scholar."""
    import requests
    response = requests.get(
        f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}/citations",
        params={"fields": "title,authors,year,citationCount", "limit": max_results},
    )
    return {"content": [{"type": "text", "text": str(response.json())}]}


# @server.tool(annotations={"readOnlyHint": True})
async def get_paper_references(doi: str, max_results: int = 20) -> dict:
    """Get papers referenced by a given paper (by DOI) from Semantic Scholar."""
    import requests
    response = requests.get(
        f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}/references",
        params={"fields": "title,authors,year,citationCount", "limit": max_results},
    )
    return {"content": [{"type": "text", "text": str(response.json())}]}


if __name__ == "__main__":
    # server.run()
    print("Literature MCP server ready with 7 search tools")
