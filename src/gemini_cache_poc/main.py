from rich.console import Console
from rich.table import Table
from gemini_cache_poc.handbook import get_hr_handbook
from gemini_cache_poc.llm_service import (
    ask_with_explicit_cache,
    ask_with_implicit_cache,
    create_explicit_cache,
    delete_explicit_cache,
)
from gemini_cache_poc.models import CacheResult

console = Console()


def show_results(results: list[CacheResult]) -> None:
    table = Table(title="Gemini Prompt Caching Benchmark (Live)")
    table.add_column("Call", style="cyan")
    table.add_column("Latency (s)", justify="right", style="yellow")
    table.add_column("Total Input Tokens", justify="right")
    table.add_column("Cached Tokens", justify="right", style="green")
    table.add_column("Cache Hit %", justify="right", style="bold green")

    for r in results:
        table.add_row(
            r.label,
            f"{r.latency_sec:.2f}s",
            str(r.prompt_tokens),
            str(r.cached_tokens),
            f"{r.cache_hit_percent}%",
        )
    console.print(table)

def main() -> None:
    handbook = get_hr_handbook()
    results: list[CacheResult] = []

    console.print("\n[bold magenta]1. Testing Implicit Caching (Zero Setup)...[/bold magenta]")
    r1 = ask_with_implicit_cache(handbook, "WFH policy kya hai?", "Implicit #1 (Cold)")
    r2 = ask_with_implicit_cache(handbook, "Diwali bonus kab milta hai?", "Implicit #2 (Warm)")
    results.extend([r1, r2])

    console.print("[bold magenta]2. Testing Explicit Caching (Guaranteed Lock)...[/bold magenta]")
    cache_name = create_explicit_cache(handbook, ttl="300s")
    try:
        r3 = ask_with_explicit_cache(cache_name, "Health insurance limit kitni hai?", "Explicit #1 (Hit)")
        r4 = ask_with_explicit_cache(cache_name, "Meal allowance per day kitna hai?", "Explicit #2 (Hit)")
        results.extend([r3, r4])
    finally:
        # Production rule: Error aaye ya success, cache hamesha cleanup karo!
        delete_explicit_cache(cache_name)
        console.print("[dim]✔ Explicit cache cleanly deleted.[/dim]\n")

    show_results(results)

if __name__ == "__main__":
    main()

