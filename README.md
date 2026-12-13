# free-ai-router

A tiny, dependency-free router for free-tier AI APIs. Pick a task profile
(writing, coding, fast answers, long context, vision) and it tries each
provider in order, automatically falling through on rate limits (429),
server errors, timeouts, and empty replies.

Built for my own daily workflows — content drafting, coding assistance, and
quick questions — where a free model is good enough and uptime matters more
than any single provider. No card required for the providers in the default
config; two of them work with no account and no API key at all.

## Quick start

```bash
python3 router.py --list
python3 router.py writing "写一个关于北京冬天的标题"
python3 router.py coding "Explain what a race condition is"
```

Requires Python 3.9+. No packages to install.

## How it works

`config.json` defines providers (OpenAI-compatible endpoints) and profiles.
Each profile is an ordered fallback chain:

| Profile   | Use case              | Chain (first → last)                                             |
|-----------|-----------------------|------------------------------------------------------------------|
| `writing` | Drafting, titles      | BlockRun Nemotron → BlockRun Step → Kilo → Z.AI GLM → Gemini     |
| `coding`  | Coding assistance     | BlockRun Laguna → Z.AI GLM → Groq GPT-OSS → OpenRouter free      |
| `fast`    | Quick Q&A             | Groq → Kilo → BlockRun                                           |
| `longctx` | Long documents        | Gemini Flash (1M ctx) → BlockRun Nemotron Ultra → OpenRouter     |
| `vision`  | Image understanding   | Z.AI GLM-V → BlockRun Nemotron → Gemini                          |

When a provider fails for any reason, the router prints a `[切换]` (switch)
note to stderr and tries the next one. The answering provider and model are
printed to stderr; the answer itself goes to stdout, so it pipes cleanly.

## Providers

Tested 2026-12-13. Free tiers change often — treat limits as approximate.

| Provider    | Key needed | Notes                                                              |
|-------------|------------|--------------------------------------------------------------------|
| BlockRun    | No         | No signup, no key. Occasional disconnects — hence the fallback.    |
| Kilo        | Optional   | Anonymous access works; occasional timeouts / empty replies.       |
| Groq        | Yes        | Email signup, no card. Very fast.                                  |
| OpenRouter  | Yes        | Email signup, no card. `:free` models, low daily cap.              |
| Google      | Yes        | AI Studio key, no card. Gemini Flash free tier, 1M context.        |
| Z.AI        | Yes        | Email signup, no card. GLM Flash, strong Chinese + coding.         |
| Cloudflare  | Yes        | Workers AI free allowance on an existing account.                  |
| OVH         | Yes        | Anonymous access is rate-limited to the point of unusable.         |

Keys are read from environment variables only — never put them in
`config.json`:

```bash
export GROQ_API_KEY=...            # optional, per provider
export OPENROUTER_API_KEY=...
export GOOGLE_AI_STUDIO_API_KEY=...
export Z_AI_API_KEY=...
```

Providers whose key is missing are skipped automatically, so the router
works out of the box with just the no-key providers.

## Privacy note

Free tiers — especially no-signup endpoints and Google's free tier — may use
prompts to improve their services. Don't send account details, orders, or
customer information through free models. Use a paid/private endpoint for
anything sensitive.

## Customizing

Edit `config.json`: add providers (any OpenAI-compatible `/chat/completions`
endpoint), reorder chains, or add your own profiles. That's the whole
configuration surface, by design.

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
