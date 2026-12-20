# Цикл вызова инструментов

import json
import os


def openai_llm(messages, tools):
    from openai import OpenAI
    base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=base_url, timeout=90, max_retries=5)
    result = client.chat.completions.create(model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"), messages=messages, tools=tools)
    return result.choices[0].message.model_dump(exclude_none=True)


def run_agent(question, llm, system, tools, impl, history=None, max_steps=8):
    messages = [{"role": "system", "content": system}, *(history or []), {"role": "user", "content": question}]
    for step in range(1, max_steps + 1):
        m = llm(messages, tools)
        messages.append(m)
        calls = m.get("tool_calls") or []
        if not calls:
            return m.get("content") or "Модель не сформировала ответ."
        for call in calls:
            name = call["function"]["name"]
            try:
                args = json.loads(call["function"].get("arguments") or "{}")
                print(f"[{step}] {name}({args})")
                result = impl[name](**args)
            except Exception as e:
                result = {"error": f"{type(e).__name__}: {e}"}
            text = json.dumps(result, ensure_ascii=False)
            print("    <-", text[:500], "…" if len(text) > 500 else "")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": text})
    return "Лимит шагов исчерпан."
