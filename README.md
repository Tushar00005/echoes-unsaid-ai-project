# Echoes of the Unsaid

An AI-powered conversational analysis application that surfaces **observable**
linguistic and emotional patterns in chat exports, and generates **evidence-linked,
confidence-scored hypotheses** about what may have been left unsaid — never
claims of fact, never a diagnosis, never a claim to know anyone's actual thoughts.

---

## Problem Statement

Most "chat analysis" tools stop at sentiment scores or a one-line AI summary.
Neither answers the question people actually have after a hard conversation:
*"Did they mean what they said? What might they not have said?"*

That question can't be answered with certainty — and a tool that pretends
otherwise is dangerous. **Echoes of the Unsaid** takes the opposite approach:
it shows its work. Every interpretation is traceable to specific messages,
scored by confidence, and always paired with an alternative, non-judgmental
explanation for the same evidence.

## Why This Is Different

| Typical chat-analysis tool | Echoes of the Unsaid |
|---|---|
| "Send everything to an LLM, get a summary" | Multi-stage pipeline: parse → segment → detect signals → estimate emotion → reason → link evidence |
| Single sentiment score | Multiple competing hypotheses per segment, each with confidence + counter-explanation |
| Claims like "she was upset" | "The conversation contains moderate evidence consistent with hesitation" |
| Black-box output | Every inference links back to specific message IDs you can click to inspect |
| Works only with an LLM API key | Ships with a deterministic heuristic fallback — fully functional offline |

---

## Features

- **Chat import** for TXT (WhatsApp-style), CSV, and JSON, with a parser
  architecture designed for adding new formats later.
- **Conversation segmentation** by time gaps, topic shifts, and turn-taking —
  never one giant prompt.
- **Linguistic signal detection**: hesitation, incomplete thoughts, topic
  avoidance, unanswered questions, short-response shifts, contradictions.
- **Emotional undercurrent analysis**: probabilistic states (neutral, engaged,
  hesitant, tense, avoidant, withdrawn, positive, negative, uncertain) per segment.
- **LLM reasoning layer** that proposes multiple hypotheses per segment, each
  with supporting evidence, an alternative explanation, and a confidence level
  — with a deterministic non-LLM fallback so the app works without an API key.
- **Explainable evidence**: click any evidence reference to jump straight to
  the source message in the conversation viewer.
- **Interactive dashboard, conversation viewer, emotional timeline, and
  "unspoken hypotheses" pages**, built with React, Vite, Tailwind, and Recharts.
- **JWT authentication** with per-user data isolation.
- **MySQL-only** normalized schema with foreign keys and indexes.
- **Audit logging** of actions (never raw conversation content).

---

## Architecture

```
frontend/   React + Vite + Tailwind + Recharts SPA
backend/    FastAPI, modular services, MySQL via SQLAlchemy, JWT auth
```

Backend is organized so **no analysis logic lives inside API routes**:

```
app/
  api/routes/          # thin HTTP layer only
  services/
    parsing/           # txt / csv / json parsers + factory
    segmentation/       # time-gap / topic-shift / turn-taking segmentation
    linguistic/          # regex/heuristic signal detectors
    emotion/             # probabilistic emotional-state estimator
    llm/                  # LLM client, context builder, hypothesis generator
    evidence/             # persists hypotheses + evidence links
    analysis_pipeline.py  # orchestrates all of the above
    audit_service.py
  models/                 # SQLAlchemy models (MySQL)
  schemas/                # Pydantic request/response models
  core/                    # config, database session, JWT/security
```

## AI / NLP Pipeline

```
Chat Upload
  → Parser (txt/csv/json)
  → Message Normalization
  → Conversation Segmentation (time gaps, topic shift, turn-taking)
  → Linguistic Signal Detection (hesitation, avoidance, contradictions, ...)
  → Emotional / Conversation Analysis (probabilistic state estimate)
  → Conversation Context Construction
  → LLM Reasoning (or deterministic heuristic fallback)
  → Multiple Unspoken Hypotheses (each hedged, each with confidence)
  → Evidence Linking (hypothesis → specific message IDs)
  → Confidence / Uncertainty Assessment
  → Interactive Visualization (dashboard, viewer, timeline, hypotheses page)
```

The LLM reasoning layer (`app/services/llm/`) is provider-agnostic. If
`LLM_PROVIDER`/`LLM_API_KEY` aren't configured, `HypothesisGenerator` falls
back to a deterministic, fully-explainable heuristic generator built directly
from detected signals — the app never silently does nothing, and never needs
network access to produce a complete, evidence-linked analysis.

---

## Database Schema (MySQL only)

See [`backend/app/db/init_db.sql`](backend/app/db/init_db.sql) for the full
DDL. Tables: `users`, `conversations`, `participants`, `messages`,
`conversation_segments`, `linguistic_signals`, `emotional_analysis`,
`hypotheses`, `evidence`, `audit_logs` — all normalized, with foreign keys
and indexes on the columns queries actually filter by.

Running the FastAPI app once in development mode (`ENVIRONMENT=development`)
will also auto-create these tables via SQLAlchemy against an existing MySQL
database, if you'd rather not run the SQL file manually.

---

## Technology Stack

**Frontend:** React 18, Vite, Tailwind CSS, Recharts, React Router, Axios
**Backend:** Python, FastAPI, SQLAlchemy, PyMySQL, python-jose (JWT), passlib (bcrypt)
**Database:** MySQL only
**AI:** Pluggable LLM reasoning layer (Anthropic or OpenAI), with an offline heuristic fallback

---

## API Documentation

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get a JWT access token |
| POST | `/conversations/upload` | Upload + parse a chat file (multipart form: `title`, `source`, `file`) |
| GET | `/conversations` | List your conversations |
| GET | `/conversations/{id}` | Conversation detail |
| DELETE | `/conversations/{id}` | Delete a conversation |
| GET | `/conversations/{id}/messages` | Normalized messages |
| POST | `/conversations/{id}/analyze` | Kick off the analysis pipeline (background task) |
| GET | `/conversations/{id}/analysis` | Full segment/signal/hypothesis/timeline result |
| GET | `/conversations/{id}/signals` | Filterable linguistic signals |
| GET | `/conversations/{id}/hypotheses` | All hypotheses + evidence |
| GET | `/dashboard/stats` | Aggregate stats for the current user |
| GET | `/search` | Search by keyword / participant / signal type / conversation |

All routes except `/auth/*` require `Authorization: Bearer <token>` and are
scoped to the authenticated user. Interactive Swagger docs are available at
`/docs` once the backend is running.

---

## Setup Instructions

### 1. Database
```bash
mysql -u root -p < backend/app/db/init_db.sql
```
(Or skip this — the app auto-creates tables in development mode.)

### 2. Backend
```bash
cd backend
cp .env.example .env      # fill in DB credentials, SECRET_KEY, and optionally an LLM key
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
npm run dev
```
The Vite dev server proxies `/api/*` to `http://localhost:8000`.

## Environment Variables

See [`backend/.env.example`](backend/.env.example) — covers `SECRET_KEY`,
MySQL connection settings, and `LLM_PROVIDER` / `LLM_API_KEY` / `LLM_MODEL`
(leave `LLM_PROVIDER=none` to run in fully offline heuristic mode).

---

## Example Conversation → Example Analysis

**Input (excerpt):**
```
Person A: Are you coming tomorrow?
Person B: Hmm... I don't know. Maybe.
```

**What Was Said:** shown verbatim in the conversation viewer, with detected
signals tagged inline (`hesitation` on B's reply).

**What May Have Been Left Unsaid:**
> **Avoidance** *(moderate confidence)* — "B may have wanted to decline but
> avoided giving a direct answer."
> Evidence: msg — hesitation marker "Hmm...", msg — uncertain word "Maybe",
> no direct yes/no answer.
> Alternative explanation: "B may genuinely have been unsure about attending."

**Emotional Undercurrent:** segment tagged `hesitant`, confidence 0.55,
explanation citing the specific signal counts that produced the estimate.

---

## Limitations

- Linguistic/emotional signal detection is heuristic and English-oriented;
  it will under- or over-fire on sarcasm, non-English text, and domain slang.
- The heuristic fallback hypothesis generator is intentionally conservative
  and less nuanced than an LLM-backed run — it exists for availability, not
  as a claim of equivalent quality.
- Topic segmentation uses lightweight lexical overlap, not true topic modeling.
- None of this is validated against real psychological ground truth. It is a
  pattern-recognition and explainability tool, not a measurement instrument.

## Ethical Considerations

- The system **never** claims to know a person's actual private thoughts.
- Every interpretation is presented as a hedged hypothesis with evidence and
  an alternative explanation — never as a fact or diagnosis.
- Conversations are private to the uploading user; nothing is exposed publicly.
- Audit logs record actions and status, not raw conversation content.
- This tool is not a substitute for direct communication, therapy, or
  professional relationship counseling — and shouldn't be used to build a
  case against someone in a dispute. Treat every hypothesis as a prompt for
  a real conversation, not a verdict.

---

## Screenshots

*(Run the app locally and add screenshots of the Dashboard, Conversation
Viewer, Emotional Timeline, and Unspoken Hypotheses pages here.)*
