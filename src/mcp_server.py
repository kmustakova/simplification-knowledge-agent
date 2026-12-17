# MCP-сервер: локальный граф и поиск научных публикаций в OpenAlex
import os
import requests
from mcp.server.fastmcp import FastMCP
from tools import search_words, get_statement, graph_links

mcp = FastMCP("Text Simplification", host="127.0.0.1", port=8000, stateless_http=True, json_response=True)
mcp.tool()(search_words)
mcp.tool()(get_statement)
mcp.tool()(graph_links)


@mcp.tool()
def search_openalex(query: str, limit: int = 5) -> dict:
    limit = max(1, min(limit, 5))
    params = {"search": query, "per_page": limit, "select": "id,display_name,publication_year,doi"}
    headers = {}
    if os.getenv("OPENALEX_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["OPENALEX_API_KEY"]
    try:
        response = requests.get("https://api.openalex.org/works", params=params, headers=headers, timeout=20)
        if not response.ok:
            return {"error": f"OpenAlex HTTP {response.status_code}. Проверьте ключ и лимиты API."}
        data = response.json()
        results = [{"title": w.get("display_name"), "year": w.get("publication_year"),
                    "url": w.get("doi") or w.get("id")}
                   for w in data.get("results", [])[:limit]]
        return {"source": "OpenAlex", "total_matches": data.get("meta", {}).get("count"),
                "returned": len(results), "results": results}
    except (requests.RequestException, ValueError) as e:
        return {"error": f"OpenAlex: {type(e).__name__}"}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
