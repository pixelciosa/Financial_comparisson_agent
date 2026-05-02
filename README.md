# Financial Comparison Agent 🇦🇷

A conversational AI agent that receives a user's financial situation in natural language, compares credit card products available in the Argentine market, and recommends the top 3 options with explicit reasoning.

Built as a portfolio piece demonstrating LLM-powered agents, product thinking, and real deployment.

---

## What it does

1. **Profiles the user** — asks about income, employment type, spending habits, and preferences through natural conversation
2. **Reasons transparently** — applies hard filters (eligibility), scoring, and justification visible to the user in real time
3. **Recommends top 3** — with explicit "why this card for you" reasoning, not just a ranked list

## Architecture

```
User input (natural language)
        │
        ▼
┌─────────────────────┐
│   Profiling Agent   │  Extracts: income, employment, preferences
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Tool Calling      │  search_products · get_product_details · calculate_monthly_cost
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Reasoning Engine   │  Hard filters → scoring → selection → justification
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Streamlit UI      │  Chat panel + live reasoning sidebar
└─────────────────────┘
```

## Stack

| Layer | Technology |
|---|---|
| LLM | Gemini (Google AI SDK) |
| Data | JSON static snapshot (→ Supabase) |
| Frontend | Streamlit (→ Next.js + shadcn/ui) |
| Deploy | HuggingFace Spaces / Vercel |

## MVP Scope

- **Category**: Credit cards only
- **Market**: Argentina
- **Products**: 15–25 cards (manual snapshot with date)
- **Output**: Top 3 recommendations with visible reasoning chain

## Setup

```bash
# Clone
git clone https://github.com/pixelciosa/Financial_comparisson_agent.git
cd Financial_comparisson_agent

# Virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt

# API key
cp .env.example .env
# Add your GEMINI_API_KEY to .env

# Run
streamlit run app/streamlit_app.py
```

## Project Status

| Week | Goal | Status |
|---|---|---|
| 1 | Data schema + base architecture + baseline (no tools) | 🔄 In progress |
| 2 | Agent with tool calling (3 tools) | ⏳ Pending |
| 3 | Streamlit UI + live reasoning panel | ⏳ Pending |
| 4 | Polish, deploy, README, demo video | ⏳ Pending |

---

> **Disclaimer**: This tool provides informational comparisons only. Always consult official bank sources before making financial decisions. Product data reflects a manual snapshot and may not reflect current offers.
