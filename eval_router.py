import time
from dotenv import load_dotenv
load_dotenv()
from router import build_router

ALL = {"faq", "tickets", "telecom_pdf"}

# (question, sources that really contain the answer)
TESTS = [
    ("What are the roaming charges?", {"faq"}),
    ("How do I check my data balance?", {"faq"}),
    ("When does a plan change take effect?", {"faq"}),
    ("How do I enable VoLTE on my phone?", {"faq"}),
    ("How do I activate roaming before travelling?", {"faq"}),
    ("My mobile data is not working, what should I do?", {"tickets"}),
    ("I can't make calls but my data works.", {"tickets"}),
    ("My phone shows No service after a software update.", {"tickets"}),
    ("I am not receiving text messages.", {"tickets"}),
    ("What is a PUK code and when do I need it?", {"telecom_pdf"}),
    ("What is SIM swap fraud?", {"telecom_pdf"}),
    ("What are the different SIM sizes?", {"telecom_pdf"}),
    ("My data stopped working after I changed my plan.", {"tickets", "faq"}),
]

router = build_router()
exact = hit = fallbacks = docs_total = 0
times = []

for q, expected in TESTS:
    start = time.time()
    try:
        picked = set(router.invoke(q)["sources"]) & ALL
    except Exception:
        picked = set()
    times.append(time.time() - start)

    if not picked:          # same fallback as retriever.py
        fallbacks += 1
        picked = ALL

    exact += picked == expected
    hit += expected <= picked
    docs_total += 3 * len(picked)
    print(f"{'OK ' if expected <= picked else 'BAD'} {sorted(picked)}  <-  {q}")

n = len(TESTS)
print("\n--- Results ---")
print(f"Questions tested:            {n}")
print(f"Exact source match:          {exact}/{n}")
print(f"Right source included:       {hit}/{n}")
print(f"Fallbacks used:              {fallbacks}")
print(f"Avg docs retrieved:          {docs_total / n:.1f} (without router: 9)")
print(f"Avg router time per question: {sum(times) / n:.2f} s")