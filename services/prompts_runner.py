import asyncio
from typing import Dict, Optional
from pathlib import Path
from models.llm import async_chat_completion
from services.prompts_catalog import PROMPT_BUILDERS
from api.schemas import AnalyzeRequest
from models.llm import get_max_concurrency

MAX_CONCURRENCY = get_max_concurrency()

async def run_prompt(name: str, req: AnalyzeRequest, previous_results: Optional[Dict[str, str]] = None) -> Dict[str, str]:
    try:
        builder_info = PROMPT_BUILDERS[name]
    except KeyError:
        raise KeyError(f"Unknown prompt name '{name}'. Check PROMPT_BUILDERS keys.")
    prompt_builder = builder_info["builder"]

    # === DEBUG START ===
    print(f"\n=== DEBUG run_prompt: {name} ===")
    if "depends_on" in builder_info:
        print(f"[INFO] Prompt '{name}' depends on: {builder_info['depends_on']}")
    if previous_results:
        print(f"[INFO] Previous results available: {list(previous_results.keys())}")
    else:
        print("[INFO] No previous results passed in")
    # === DEBUG END ===
# if prompt depend
    try:
        prompt_text = prompt_builder (req, previous_results)
        print(f"[PROMPT TEXT for {name}] (first 500 chars):\n{prompt_text[:500]}...\n")
    except Exception as e:
        raise RuntimeError(f"Prompt '{name}' failed: {e}")
    try:
        result_text = await async_chat_completion(prompt_text)
        print(f"[RESULT for {name}] length = {len(result_text)} chars")
    except Exception as e:
        raise RuntimeError(f"LLM call for '{name}' failed: {e}")

    if "save_as_txt" in builder_info and builder_info["save_as_txt"]:
        try:
            Path(builder_info["save_as_txt"]).write_text(result_text, encoding='utf-8')
            print(f"[SAVED] {builder_info['save_as_txt']}")
        except Exception as e:
            print(f"[WARN] Failed to write {builder_info['save_as_txt']}")
    return {name: result_text}

async def run_prompts (req: AnalyzeRequest) -> Dict[str, str]:
    results: Dict[str, str] = {}

    independent_prompts = [
        "keywords",
        "competitor_classification",
        "analyze_menu",
        "analyze_page_templates",
        "analyze_cta",
        "analyze_unique_ux",
        "competitor_text",
        "competitor_visual"
    ]

    semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

    async def sem_run(name: str, prev: Dict[str, str] = None):
        async with semaphore:
            return await run_prompt(name, req, prev)


    indep_tasks = [sem_run(name) for name in independent_prompts]
    indep_results = await asyncio.gather(*indep_tasks, return_exceptions=True)

    errors =[]
    for r in indep_results:
        if isinstance(r, Exception):
            errors.append(r)
            continue
        results.update(r)
    if errors:
        raise RuntimeError(f"Independent prompts failed: {errors[0]}")

    dependent_prompts = [
        "recommendation_menu",
        "recommendation_page_templates",
        "recommendation_cta",
        "recommendation_unique_ux",
        "recommendation_competitor_text",
        "recommendation_competitor_visual"
    ]

    dep_tasks = [sem_run(name, results) for name in dependent_prompts]
    dep_results = await asyncio.gather(*dep_tasks, return_exceptions=True)

    dep_errors = []
    for r in dep_results:
        if isinstance(r, Exception):
            dep_errors.append(r)
            continue
        results.update(r)

    if dep_errors:
        raise RuntimeError(f"Dependent prompts failed: {dep_errors[0]}")

    return results

def run_analyze(req:AnalyzeRequest) -> Dict[str, str]:
    return asyncio.run(run_prompts(req))

