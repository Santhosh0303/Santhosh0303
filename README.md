# Hi, I'm Sai Santhosh Bellam

**AI / LLM engineer.** I build AI systems you can check: tools that measure when a model contradicts itself, repair inference memory mid-generation, and give coding agents verified context instead of guesses. I also build the secure backends that put this kind of work in front of real users.

My projects ship with tests, CI and clear statements of what each one does and does not claim.

> 🔒 **Some of my most significant work is in private repositories**, kept private for client and privacy reasons. Those projects are listed below alongside the public ones, marked 🔒. I'm happy to walk through any of them on a call.

---

## Now shipping

**🔒 PRS backend: client backend being deployed on-site**
Go backend for a client's office portal: local TLS 1.3, SQLite through a single writer, an atomic command executor and a six-role access-control matrix. Built phase by phase against 32 acceptance gates and tested end to end in a client demo. It goes live on the office's own server once that server is set up.
`Go` `SQLite` `TLS 1.3` `RBAC` `TypeScript` `Playwright` `Python tooling`

---

## AI reliability and verification

| Project | What it does | Stack |
|---|---|---|
| [**prism**](https://github.com/Santhosh0303/prism) | Reasoning preflight for AI harnesses. Picks the review perspectives a task needs, then measures contradictions between a model's claims offline, on CPU. **Published on PyPI** (`pip install prism-preflight`), with a CLI and an MCP server. | Python, MCP |
| 🔒 **Verified Code Context Fabric (VCCF)** | Local, evidence-tracked code context for AI coding agents. Builds the smallest verified context pack a task needs, tracking provenance and freshness, so the agent works from checked facts rather than a context dump. Native runtimes for Windows, Linux and macOS (x64 and arm64), packaged for npm. | Python, JavaScript / npm, cross-platform native builds, GitHub Actions |
| [**AEPK-Paging**](https://github.com/Santhosh0303/AEPK-PAGING) | Self-healing KV cache for transformers. Reed–Solomon parity plus anomaly fingerprints repair silent cache corruption bit-exactly mid-generation, **2.4× faster than recomputing** the prefix at 25% storage overhead. Run on Qwen and TinyLlama on a 4 GB GPU; 355+ tests. | Python, PyTorch |
| 🔒 **AI Swarm Firewall** | Five-layer design for a firewall in which a swarm of detectors votes on every packet under a 1 GbE line-rate deadline. Includes a quorum-safety proof, and every equation is verified in a reference model. | Python, systems design |

## AI agents and LLM tooling

| Project | What it does | Stack |
|---|---|---|
| [**cv-forge**](https://github.com/Santhosh0303/cv-forge) | Scores a CV against one job description: two numbers that are never blended, 12 parser-fidelity gates, evidence-regression checks between versions, and a hard refusal to invent experience. | Python |
| [**enterprise-deep-research**](https://github.com/Santhosh0303/enterprise-deep-research) | Agent skill for Claude Code and Antigravity: six dependency-ordered research layers, two human approval gates, a ten-metric weighted self-audit and Markdown-to-Word export. | Python, LLM agents |

## Secure backends

| Project | What it does | Stack |
|---|---|---|
| 🔒 **PRS backend** | See *Now shipping* above. | Go, SQLite, TLS 1.3, TypeScript, Playwright |
| 🔒 **VigilU** | SaaS backend: Supabase JWT auth with role-based access, Stripe subscription webhooks, sentence-transformer embeddings with fallback, Redis caching, Sentry monitoring, Docker deployment. | Python, FastAPI, Supabase (PostgreSQL), SQLAlchemy, Redis, Stripe, Hugging Face, Docker |
| 🔒 **EPX** *(in development)* | Encrypted byte container stored as lossless pixels, with Windows Hello / TPM key binding, hybrid post-quantum cipher suites and a 131-probe assurance registry. | Rust, Python, TPM 2.0 |

## Data and analytics

| Project | What it does | Stack |
|---|---|---|
| [**DUSTPAN**](https://github.com/Santhosh0303/DUSTPAN) | Finds duplicate and unused measures in Power BI estates. Parses exported models, normalises DAX, separates proven duplicates from candidates. CI on Linux and Windows, reproducible builds. | Python |
| [**rural-financial-access-scotland**](https://github.com/Santhosh0303/rural-financial-access-scotland) | Geospatial analysis, machine learning and scenario simulation over 7,392 Scottish Data Zones to find rural areas with weak access to banks, ATMs and post offices. Four-page Power BI dashboard; 71/71 QA checks pass. | Python, ML, Power BI |
| [**uk-sme-regex-data-quality-pipeline**](https://github.com/Santhosh0303/uk-sme-regex-data-quality-pipeline) | Local-first CSV cleaning and validation pipeline with quarantined rows, named failure reasons and a Streamlit scorecard. | Python, Streamlit |

---

## Tools I use

Python · Go · TypeScript · Rust · PyTorch · FastAPI · PostgreSQL / SQLite · Power BI · Claude Code · MCP · GitHub Actions

## Contact

[LinkedIn](https://www.linkedin.com/in/saisanthosh0303)
