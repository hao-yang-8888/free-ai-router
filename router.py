#!/usr/bin/env python3
"""免费模型路由器：按 profile 顺序尝试，429/5xx/超时/空回复自动切换下一家。
用法: python3 router.py writing "你的问题"   |   python3 router.py --list
Key 从环境变量读（见 config.json 的 key_env），免key的 provider 直接可用。"""
import json, os, sys, urllib.request, urllib.error
CFG = json.load(open(os.path.join(os.path.dirname(__file__), "config.json")))
def call(provider, model, prompt, timeout=90):
    p = CFG["providers"][provider]
    headers = {"Content-Type": "application/json"}
    if p["key_env"]:
        key = os.environ.get(p["key_env"])
        if not key: raise RuntimeError(f"缺 {p['key_env']}")
        headers["Authorization"] = f"Bearer {key}"
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 2000}).encode()
    req = urllib.request.Request(p["base_url"] + "/chat/completions", data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    text = (d["choices"][0]["message"].get("content") or "").strip()
    if not text: raise RuntimeError("空回复")
    return d.get("model", model), text
def ask(profile, prompt):
    errors = []
    for route in CFG["profiles"][profile]:
        try:
            model, text = call(route["provider"], route["model"], prompt)
            return route["provider"], model, text, errors
        except Exception as e:
            errors.append(f"{route['provider']}/{route['model']}: {e}")
    raise RuntimeError("全部失败:\n" + "\n".join(errors))
if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] == "--list":
        print("profiles:", ", ".join(CFG["profiles"])); sys.exit(0)
    provider, model, text, errors = ask(sys.argv[1], " ".join(sys.argv[2:]))
    for e in errors: print(f"[切换] {e}", file=sys.stderr)
    print(f"[{provider} · {model}]", file=sys.stderr); print(text)
