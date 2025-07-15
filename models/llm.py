import os
from typing import Optional, List, Dict
from dotenv import load_dotenv
from googleapiclient.discovery import build
from openai import AsyncOpenAI
import re

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CX = os.getenv("GOOGLE_CX")
OPEANAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_CONCURRENCY = int(os.getenv("LLM_MAX_CONCURRENCY", "10"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def get_max_concurrency():
    return MAX_CONCURRENCY

#step 1
def google_search(query: str, num: int = 10) -> List[Dict[str, str]]:
    """
    Perform a search using Google Custom Search API.
    :param query: search query string
    :param num: number of results to return (max 10 per request)
    :return: list of search results [{title, snippet, link}, ...]
    """
    if not GOOGLE_API_KEY or not GOOGLE_CX:
        raise RuntimeError("GOOGLE_API_KEY or GOOGLE_CX not found in .env")

    service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)
    res = service.cse().list(q=query, cx=GOOGLE_CX, num=num).execute()

    results = []
    for item in res.get("items", []):
        results.append({
            "title": item.get("title"),
            "snippet": item.get("snippet"),
            "link": item.get("link"),
        })
    return results
#step 2
def get_async_client() -> AsyncOpenAI:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY not found in .env")
    return AsyncOpenAI(api_key=OPENAI_API_KEY)

async def async_chat_completion(prompt: str, model: str = None) -> str:
    keywords= re.findall(r'\b[a-zA-Z]{4,}\b', prompt)
    query = " ".join(keywords[:10])

    print(f"Query: {query}")
    results = google_search(query, num=5)
    if not results:
        return "No requests results."

    search_text = "\n\n".join(
        [f"{r['title']} ({r['link']})\n{r['snippet']}" for r in results]
    )

    print("\n[DEBUG] Google search results:")
    for r in results:
        print(f"- {r['title']} ({r['link']})")

    client = get_async_client()
    model_name = model or OPEANAI_MODEL

    response = await client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": "You are an assistant that summarizers and analyzes Google search results for the user."},
            {"role": "user", "content": f"Summarize and analyze the following search results:\n\n{search_text}"}
        ],
        temperature=0.7,
        max_tokens=2000
    )
    return response.choices[0].message.content