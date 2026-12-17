import argparse
import asyncio
import json
import os
from pathlib import Path
from agent_core import openai_llm, run_agent
from tools import search_words, graph_links, get_statement

MEMORY = Path(__file__).resolve().parents[1] / "memory.json"
SYSTEM = """
Ты научный ассистент по автоматическому упрощению текстов.
Отвечай на вопросы, используя базу знаний и доступные инструменты.
Самостоятельно выбирай инструменты в зависимости от задачи. Для BM25 используй короткие ключевые слова и k=3.
Обращайся к графу для анализа связей и зависимостей, к OpenAlex -- для поиска внешних публикаций (не более 5).
Учитывай историю диалога и результаты предыдущих вызовов. Избегай повторных и избыточных действий.
Отвечай кратко, на русском языке, СТРОГО на основании результатов инструментов. Указывай ID утверждений и URL
источников. Не делай выводы о содержании утверждений только по их названиям.
Если данных недостаточно, сообщи об этом. Если полученных сведений достаточно, сразу формируй ответ.
"""


def tool(name, description, properties, required):
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": properties, "required": required}}}


TOOLS = [
    tool("search_words", "BM25: поиск утверждений по ключевым словам. Возвращает ID и названия.",
         {"query": {"type": "string"}, "k": {"type": "integer"}}, ["query"]),
    tool("graph_links", "Связи в RDF-графе: входящие, исходящие и транзитивные зависимости. ID Fxxx, Pxx или другой ID сущности.",
         {"entity_id": {"type": "string"}}, ["entity_id"]),
    tool("get_statement", "Полный текст научного утверждения и источник по ID Fxxx.",
         {"doc_id": {"type": "string"}}, ["doc_id"]),
    tool("search_openalex", "Поиск внешних публикаций через MCP. До 5 результатов. Запрос на английском.",
         {"query": {"type": "string"}, "limit": {"type": "integer"}}, ["query"]),
]


async def call_mcp(query, limit):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client
    url = os.getenv("MCP_URL", "http://127.0.0.1:8000/mcp")
    async with streamablehttp_client(url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("search_openalex", {"query": query, "limit": limit})
            if result.isError:
                return {"error": [c.text for c in result.content if c.type == "text"]}
            return result.structuredContent or [c.text for c in result.content if c.type == "text"]


def search_openalex(query: str, limit: int = 5):
    return asyncio.run(call_mcp(query, max(1, min(limit, 5))))


IMPL = {"search_words": search_words, "graph_links": graph_links, "get_statement": get_statement, "search_openalex": search_openalex}


def check():
    """Быстрая проверка инструментов"""
    results = search_words("PPO")
    assert any(r["id"] == "F020" for r in results), results
    links = graph_links("F026")
    assert "F030" in links["direct_dependencies"], links
    assert "F028" in links["indirect_dependencies"], links
    statement = get_statement("F028")
    assert statement["источник"].startswith("P09"), statement
    for name, result in [("search_words", results), ("graph_links", links), ("get_statement", statement)]:
        print(name, json.dumps(result, ensure_ascii=False))
    print("Все три локальных инструмента работают.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="проверить локальные инструменты")
    parser.add_argument("--mcp-check", action="store_true", help="проверить MCP и OpenAlex")
    args = parser.parse_args()
    if args.check:
        check()
        return
    if args.mcp_check:
        print(json.dumps(search_openalex("controlled text simplification", 3), ensure_ascii=False, indent=2))
        return
    history = json.loads(MEMORY.read_text(encoding="utf-8")) if MEMORY.exists() else []
    history = history[-8:]
    print("Введите вопрос. /reset - очистить память, /exit - завершить.")
    while True:
        try:
            question = input("\nПользователь: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question == "/exit":
            break
        if question == "/reset":
            history = []
            MEMORY.unlink(missing_ok=True)
            print("Память очищена.")
            continue
        if not question:
            continue
        try:
            answer = run_agent(question, openai_llm, SYSTEM, TOOLS, IMPL, history)
        except Exception as e:
            print(f"Ошибка LLM: {type(e).__name__}: {e}")
            continue
        print("\nАгент:", answer)
        history = (history + [{"role": "user", "content": question}, {"role": "assistant", "content": answer}])[-8:]
        MEMORY.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
