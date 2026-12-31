import asyncio
import json
from pathlib import Path

from banking_agent.agents.coordinator import build_coordinator
from banking_agent.memory.session_store import SessionStore


def check(case, answer, called):
    plain = answer.replace(",", "")
    errors = []
    if "tools" in case and called != set(case["tools"]):
        errors.append(f"tools {sorted(called)}")
    errors += [f"missing {x}" for x in case.get("contains", []) if x not in plain]
    errors += [f"leaked {x}" for x in case.get("excludes", [])
               if x.replace(",", "") in plain]
    return errors


async def main():
    lines = Path("evals/dataset.jsonl").read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines if line.strip()]
    passed = 0
    for case in cases:
        coordinator = await build_coordinator(case["customer"], case["id"],
                                              SessionStore(":memory:"))
        result = await coordinator.ainvoke({"messages": [("user", case["input"])]})
        messages = result["messages"]
        called = {c["name"] for m in messages for c in getattr(m, "tool_calls", [])}
        answer = messages[-1].content
        errors = check(case, answer, called)
        passed += not errors
        print("PASS" if not errors else "FAIL", case["id"], errors or "")
        if errors:
            print("   answer:", answer)
        await asyncio.sleep(10)  # eases Groq rate limits
    print(f"\n{passed}/{len(cases)} passed")


asyncio.run(main())