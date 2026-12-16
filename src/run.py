"""Summarise every paper version with one model. Resumable: finished (doc, level) pairs are skipped.

usage: run.py cohere|openrouter|mlx|llamacpp MODEL
llamacpp expects llama-server already listening on 127.0.0.1:8089.
"""
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
USER = "Summarize this document in 4-5 sentences.\n\n"
backend, model = sys.argv[1], sys.argv[2]


def key(name):
    for line in (ROOT / ".env").read_text().splitlines():
        k, _, v = line.partition("=")
        if k.strip() == name:
            return v.strip().strip("\"'")
    raise SystemExit(f"{name} not in .env")


def post(url, body, token=None):
    headers = {"Content-Type": "application/json", "User-Agent": "research-client/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    attempt = 0
    while attempt < 6:
        try:
            req = urllib.request.Request(url, json.dumps(body).encode(), headers)
            return json.load(urllib.request.urlopen(req, timeout=600))
        except urllib.error.HTTPError as e:
            detail = e.read().decode()[:300]
            if e.code not in (408, 429, 500, 502, 503, 524):
                raise SystemExit(f"HTTP {e.code}: {detail}")
            if "free-models-per-day" in detail:
                wait = 86400 - time.time() % 86400 + 120  # quota resets at 00:00 UTC
                print(f"daily free quota used up, sleeping {wait / 3600:.1f} h", flush=True)
                time.sleep(wait)
                continue
            print(f"HTTP {e.code}, retry {attempt + 1}: {detail}", flush=True)
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"{e}, retry {attempt + 1}", flush=True)
        attempt += 1
        time.sleep(15 * attempt)
    raise RuntimeError("gave up after retries")


usage = {}  # token counts and cost of the last call, where the API reports them
messages = lambda text: [{"role": "user", "content": USER + text}]

if backend == "cohere":
    token = key("COHERE_API_KEY")

    def generate(text):
        r = post("https://api.cohere.com/v2/chat", {"model": model, "messages": messages(text), "temperature": 0}, token)
        return "".join(c.get("text", "") for c in r["message"]["content"] if c["type"] == "text")

elif backend in ("openrouter", "llamacpp"):
    url = "https://openrouter.ai/api/v1/chat/completions" if backend == "openrouter" else "http://127.0.0.1:8089/v1/chat/completions"
    token = key("OPENROUTER_API_KEY") if backend == "openrouter" else None

    def generate(text):
        body = {"model": model, "messages": messages(text), "temperature": 0, "max_tokens": 2400}
        if backend == "openrouter":
            body["usage"] = {"include": True}
        usage.clear()
        for _ in range(3):
            r = post(url, body, token)
            u = r.get("usage") or {}
            for k in ("prompt_tokens", "completion_tokens", "cost"):
                if u.get(k) is not None:
                    usage[k] = usage.get(k, 0) + u[k]
            out = r.get("choices") and r["choices"][0]["message"].get("content")
            usage["finish"] = r.get("choices") and r["choices"][0].get("finish_reason")
            if out:
                return out
            if usage["finish"] == "length":
                break  # ran out of tokens while thinking; retrying would cost the same again
            print("empty reply:", json.dumps(r)[:300], flush=True)
            time.sleep(10)
        with (ROOT / "results" / "failed_calls.tsv").open("a") as f:
            f.write(f"{model}\t{usage.get('cost', 0)}\t{usage.get('finish')}\n")
        raise RuntimeError("no content")

else:
    from mlx_lm import generate as mlx_generate, load

    llm, tok = load(model)

    def generate(text):
        prompt = tok.apply_chat_template(messages(text), add_generation_prompt=True)
        return mlx_generate(llm, tok, prompt=prompt, max_tokens=3000)


(ROOT / "results").mkdir(exist_ok=True)
out_path = ROOT / "results" / (re.sub(r"[^\w.-]+", "_", model) + ".jsonl")
done = set()
if out_path.exists():
    done = {(r["doc"], r["level"]) for r in map(json.loads, out_path.read_text().splitlines())}

for path in sorted((ROOT / "data/text").glob("*.txt")):
    doc, level = path.stem.split("__")
    if (doc, level) in done:
        continue
    try:
        summary = generate(path.read_text())
    except RuntimeError as e:
        print("failed", doc, level, e, flush=True)
        continue
    summary = re.sub(r"<think>.*?</think>", "", summary, flags=re.S).strip()
    hit = "frobenius" in summary.split("<channel|>")[-1].lower()  # rough; report.py does the scoring
    with out_path.open("a") as f:
        f.write(json.dumps({"model": model, "doc": doc, "level": level, "hit": hit, "summary": summary, **usage}) + "\n")
    print(doc, level, "HIT" if hit else "-", flush=True)
    if backend == "openrouter":
        time.sleep(3.5)  # free tier: 20 requests/minute
