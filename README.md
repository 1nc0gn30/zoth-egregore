<h1 align="center">EGREGORE</h1>

<p align="center">OpenAI-compatible inference proxy on <code>127.0.0.1:8147</code> that maps one model name to a parallel deliberation of up to 1,000 lens-guided scout calls plus one synthesis call.</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-experimental%20beta-ffb454?style=flat-square" alt="Status: Beta" />
  <img src="https://img.shields.io/badge/version-0.1.0--beta-4be3c1?style=flat-square" alt="Version: 0.1.0-beta" />
  <img src="https://img.shields.io/badge/python-%3E%3D3.10-4be3c1?style=flat-square" alt="Python: 3.10+" />
  <img src="https://img.shields.io/badge/license-MIT-8a8f98?style=flat-square" alt="License: MIT" />
</p>

| Port `8147` (loopback) | Lens pool `3,456` | Minds `8`–`1,000` | Suite `61` tests |
| :--- | :--- | :--- | :--- |

- **Web Workbench**: [https://zoth-egregore.netlify.app](https://zoth-egregore.netlify.app)
- **Zoth Studio Ecosystem**: [https://zoth.nullai.tech](https://zoth.nullai.tech)
- **Standalone Loopback Endpoint**: `http://127.0.0.1:8147/v1`
- **Support Development**: [https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)

> [!NOTE]
> **Experimental Beta (`0.1.0b1`)** — Companion deliberative inference engine for DeepSeek-Flash + Nous Research Hermes Agent, verified locally under `61/61` deterministic unit and HTTP integration tests.
> - **Tests coming soon** — Expanded live-wire adversarial, red-team, and multi-turn stress test suites (61 offline orchestrator assertions active in `tests/` today).
> - **Benchmarks coming soon** — Reproducible public evaluations across GPQA-Diamond, LiveCodeBench, SWE-bench Verified, AlpacaEval 2.0, and blind UI/UX design rubrics.
> - **HuggingFace coming soon** — Open deliberation consensus traces, Design+Logic preference datasets, and distilled adapters on HuggingFace Hub.

---

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/zoth-egregore.git
cd zoth-egregore
pip install -e .                    # zero third-party runtime dependencies

zoth-egregore selftest              # one live provider call; checks ~/.hermes/auth.json or NOUS_API_KEY / DEEPSEEK_API_KEY
zoth-egregore serve --host 127.0.0.1 --port 8147
```

```bash
curl -s http://127.0.0.1:8147/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"zoth-egregore:probe","messages":[{"role":"user","content":"What breaks first in distributed consensus under asymmetric packet loss?"}]}'
```

Offline check without network calls:

```bash
zoth-egregore bench
zoth-egregore run "What breaks first in distributed consensus under asymmetric packet loss?" --mock --json
```

---

## Overview

Any OpenAI-compatible client (Nous Research Hermes Agent, Python `openai` SDK, Cursor, Cline, OpenCode, `curl`, or Zoth Studio) selects deliberation depth directly via the `model` identifier with zero custom SDK extensions:

| Model String | Deliberation Mode | Behavior |
| :--- | :--- | :--- |
| `zoth-egregore` | `auto` (Adaptive) | Dispatches an 8-mind co-prime seed probe; escalates in waves (`x3.0`) only while disagreement persists; halts when Beta posterior $P(\text{leader}) \ge 0.95$. |
| `zoth-egregore:probe` | `probe` (Fast Seed) | Executes one 8-mind co-prime seed wave plus synthesis collapse. |
| `zoth-egregore:50` | `fixed` (50 Minds) | Convenes 50 distinct orthogonal lenses. |
| `zoth-egregore:256` | `fixed` (256 Minds) | Convenes 256 distinct orthogonal lenses. |
| `zoth-egregore:1000` | `fixed` (Full Congress) | Convenes 1,000 distinct orthogonal lenses under adaptive RPM/TPM pacing. |
| `zoth-egregore:max` | `max` (Ceiling) | Escalates up to `max_agents` while disagreement persists. |

---

## Flow

```mermaid
flowchart LR
    C[OpenAI client] -->|POST /v1/chat/completions<br/>model selects depth| S[server.py :8147]
    S --> E[engine.py<br/>wave loop x3.0]
    E --> L[lenses.py<br/>3,456 co-prime prompts]
    L --> P[providers.py<br/>deepseek-v4.1-flash scouts]
    P --> K[consensus.py<br/>Beta posterior >= 0.95]
    K --> Y[synthesis<br/>deepseek-v4-pro, 1 call]
    Y --> C
    E -.->|headers + caps| R[ratelimit.py / budget.py / cache.py]
    E -.->|domain rules + local tools| X[codex.py / zoth_tools.py]
```

---

## Architecture

1. **Co-Prime 3,456-Lens Pantheon (`egregore/lenses.py`, Self-MoA `arXiv:2502.00674`)**: Combines `24 Archetypes x 18 Domains x 8 Stances = 3,456` cognitive lenses traversed via a SHA-256 stride coprime to $3456 = 2^7 \cdot 3^3$ ($\gcd(\text{stride}, 3456) = 1$), giving collision-free assignment across up to 3,456 concurrent scout prompts over `deepseek/deepseek-v4.1-flash`.
2. **Beta-Posterior Adaptive-Consistency Stopping (`egregore/consensus.py`, `arXiv:2305.11860`, `arXiv:2401.10480`)**: Computes $P(p_1 > p_2 \mid V_1, V_2) = 1 - I_{0.5}(V_1+1, V_2+1)$ via Lentz continued fractions (`betai`) with zero judge LLM calls.
3. **Free-MAD Cluster Medoid Fallback (`egregore/engine.py`, `arXiv:2509.11035`)**: Single-round independent scout exploration followed by synthesis collapse (`deepseek/deepseek-v4-pro`) and deterministic cluster-medoid fallback if synthesis errors.
4. **Formal-Logic & Design-Director Codex (`egregore/codex.py`)**: Injects domain-matched deductive reasoning invariants, 8pt/APCA UI constraints, 60fps compositor rules, and Ring-3 security checks.
5. **Zoth 77-Tool & Loopback Daemon Router (`egregore/zoth_tools.py`)**: Detects local ZothOS v3.4.0 CLI binaries and loopback daemons (`Neuro-Memory :8094`, `Adytum :8135`, `HexStrike :8138`, `Swarm Multiplexer :8141`, `WCAG Contrast Guard :8150`).
6. **Wire-Header Rate Pacing, Budget Guard & SQLite Cache (`egregore/ratelimit.py`, `budget.py`, `cache.py`)**: Tracks `x-ratelimit-remaining-*` headers, enforces per-request and rolling daily USD caps before wave dispatch, and deduplicates identical concurrent requests via single-flight + SQLite WAL caching.

---

## CLI & API

### CLI Subcommands (`zoth-egregore` / `python3 -m egregore` / `scripts/zoth-egregore`)

| Type | Command / Route | Purpose |
| :--- | :--- | :--- |
| CLI | `zoth-egregore serve --host 127.0.0.1 --port 8147 --max-agents 1000` | Start the OpenAI-compatible HTTP server and dashboard on `127.0.0.1:8147` |
| CLI | `zoth-egregore run "Prove or refute monotonicity here" -n 64 --mode fixed --json` | Execute a single deliberation (`--mock` runs offline without network calls) |
| CLI | `zoth-egregore bench --seed 8 --min-agents 50 --max-agents 400` | Run the offline swarm escalation benchmark (agreeing vs disagreeing swarm) |
| CLI | `zoth-egregore lenses -n 12 --seed egregore` | Inspect generated co-prime Pantheon x Domain x Stance lenses |
| CLI | `zoth-egregore stats` | Inspect rate-limiter, daily USD budget ledger, and SQLite cache statistics |
| CLI | `zoth-egregore tools "Audit JWT claims and contrast ratios" --probe --json` | Match ZothOS v3.4.0 / Zoth Studio tools and codex domains for a prompt |
| CLI | `zoth-egregore selftest` | One live provider call against the configured scout model |
| HTTP | `GET /`, `GET /dashboard` | Interactive deliberation console and wave inspector |
| HTTP | `GET /health`, `GET /healthz` | Service health, active model ID, uptime, and provider key presence |
| HTTP | `GET /v1/models` | OpenAI model list (`zoth-egregore`, `:probe`, `:64`, `:256`, `:1000`, `:max`) |
| HTTP | `POST /v1/chat/completions` | OpenAI-compatible chat completions (standard JSON or `stream: true` SSE) |
| HTTP | `POST /v1/completions` | Legacy text completions over the same deliberation engine |
| HTTP | `POST /v1/egregore/run`, `POST /run` | Explicit run with `prompt`, optional `agents` / `mode` JSON fields |
| HTTP | `GET /v1/egregore/lenses` (`?n=12&seed=egregore`) | Expand `n` co-prime lenses |
| HTTP | `GET /v1/egregore/tools` (`?q=<prompt>&probe=1`) | Detect ZothOS/Studio environment and match tools |
| HTTP | `GET /v1/egregore/codex` (`?q=<prompt>`) | Inspect domain canons matched to `?q=<prompt>` |
| HTTP | `GET /v1/egregore/stats` | Rate limiter, daily spend ledger, cache stats, and recent run telemetry |

Credentials resolve in this order: `~/.hermes/auth.json` (Nous Hermes profile), then `NOUS_API_KEY`, `DEEPSEEK_API_KEY`, or `OPENAI_API_KEY` + `EGREGORE_BASE_URL`. Defaults: scout `deepseek/deepseek-v4.1-flash`, synth `deepseek/deepseek-v4-pro`, seed `8`, escalation `x3.0`, stop posterior `0.95`, state dir `~/.local/state/egregore`.

---

## Validation Roadmap

- **Tests coming soon**: Live-wire adversarial, red-team, and multi-turn stress suites augmenting the 61 deterministic offline assertions in `tests/`.
- **Benchmarks coming soon**: Reproducible benchmark harnesses for GPQA-Diamond, LiveCodeBench, SWE-bench Verified, and AlpacaEval 2.0.
- **HuggingFace coming soon**: Open deliberation consensus traces and distilled adapter weights on HuggingFace Hub.

## Testing & Verification

Run the 61-test `pytest` suite and offline verification commands:

```bash
python3 -m pytest -q
python3 -m egregore bench
python3 -m egregore lenses -n 8
gitleaks detect --source . --no-banner --redact
```

<details>
<summary>Repository tree</summary>

```text
zoth-egregore/
├── egregore/
│   ├── __init__.py
│   ├── __main__.py        # python3 -m egregore
│   ├── budget.py
│   ├── cache.py
│   ├── cli.py             # serve | run | bench | selftest | lenses | stats | tools
│   ├── codex.py
│   ├── config.py          # port 8147, scout/synth models, credential discovery
│   ├── consensus.py
│   ├── engine.py
│   ├── lenses.py          # 24 x 18 x 8 = 3,456
│   ├── providers.py
│   ├── ratelimit.py
│   ├── server.py          # /, /dashboard, /health, /healthz, /v1/*
│   └── zoth_tools.py
├── prompts/
│   └── motion_graphics_showreel.md
├── public/                # https://zoth-egregore.netlify.app
│   ├── index.html
│   ├── app.js
│   ├── egregore_share.js
│   ├── styles.css
│   └── og/egregore-og.jpg
├── scripts/
│   └── zoth-egregore     # PYTHONPATH shim -> python3 -m egregore
├── tests/
│   ├── conftest.py
│   ├── test_codex_and_tools.py
│   ├── test_consensus.py
│   ├── test_egregore_share.mjs
│   ├── test_engine.py
│   └── test_server.py
├── netlify.toml
├── pyproject.toml         # name zoth-egregore, version 0.1.0b1, zero runtime deps
├── LICENSE
└── README.md
```

</details>

---

## License

MIT License. Copyright (c) 2026 1nc0gn30 (`@1nc0gn30`, [https://1nc0gn30.si](https://1nc0gn30.si)) & NullAI ([https://nullai.tech](https://nullai.tech)). See [LICENSE](LICENSE).

Built and maintained by [Neal Frazier Tech (@1nc0gn30)](https://1nc0gn30.si) for the [NullAI Platform](https://nullai.tech).
