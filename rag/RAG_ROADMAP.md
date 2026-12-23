# RAG Mastery Roadmap (Pareto 80/20)

> Learn the 20% of RAG that drives 80% of quality first. Everything else waits until your evaluations show you need it.

**Status key:** ⬜ Not started · 🟡 In progress · ✅ Done
To update: change the emoji in the table, and tick boxes by changing `- [ ]` to `- [x]`.

---

## Progress Overview

| Phase | Topic | Est. Time | Status |
|---|---|---|---|
| 1 | Embeddings from scratch | 1–2 days | ⬜ |
| 2 | Naive RAG end to end | 2–3 days | ⬜ |
| 3 | Chunking experiments ⭐ | 2 days | ⬜ |
| 4 | Evaluation ⭐ | 2–3 days | ⬜ |
| 5 | Better retrieval (hybrid + rerank) | 3–4 days | ⬜ |
| 6 | Agentic RAG with LangGraph | 3–4 days | ⬜ |
| 7 | Production basics | ongoing | ⬜ |
| 🏆 | Capstone project | 1–2 weeks | ⬜ |

---

## The Mental Model (memorize this)

```
INDEXING (done once, offline)
  Documents → Load → Split into chunks → Embed (text → vector) → Store in vector DB

QUERYING (every question)
  Question → Embed → Find similar chunks → Put them in the prompt → LLM answers
```

Mastering RAG = making each arrow better, and **measuring** whether it got better.

---

## The Vital 20%

| # | Topic | Why it matters |
|---|---|---|
| 1 | **Chunking** | Bad chunks mean the answer can never be found. The #1 cause of bad RAG. |
| 2 | **Embeddings + similarity search** | The "search engine" of RAG: vectors, cosine similarity, top-k. |
| 3 | **Grounding prompt** | "Answer only from the context, otherwise say I don't know" stops made-up answers. |
| 4 | **Retrieval evaluation** | Without measurement you're guessing. Measure retrieval and answers separately. |
| 5 | **Hybrid search + reranking** | The biggest quality jump after the basics. |
| 6 | **Metadata + citations** | Filtering by source or date, and showing where an answer came from, builds trust. |

**Rule for the whole journey:** use **one set of documents** (5–20 PDFs you understand well), so you can tell when an answer is right or wrong.

---

## Phase 1: Embeddings from Scratch — ⬜

**Learn**
- [ ] What an embedding is (text → list of numbers that captures meaning)
- [ ] Cosine similarity and why "car" is close to "vehicle"
- [ ] Finding the current Gemini embedding model (list models that support `embedContent`)

**Practice project: Semantic FAQ Matcher**
- [ ] Write 15–20 FAQ questions and answers about any topic
- [ ] Embed them with Gemini (no LangChain, just the SDK)
- [ ] For a user question, compute cosine similarity in **numpy** and return the best-matching FAQ
- [ ] Try a question that uses *different words* but the *same meaning*, and check that it still matches

**Done when:** you can explain why vector search finds meaning, not just keywords.

---

## Phase 2: Naive RAG End to End — ⬜

**Learn**
- [ ] Document loaders (PDF → text)
- [ ] `RecursiveCharacterTextSplitter` (chunk size, overlap)
- [ ] Vector store: **Chroma** (local and simple)
- [ ] Retriever (`as_retriever`, top-k)
- [ ] The grounding prompt template

**Practice project: Chat with My PDFs (CLI)**
- [ ] Load → split → embed → store your PDFs in Chroma (persisted to disk)
- [ ] Ask loop: question → retrieve top-k → prompt → Gemini answer
- [ ] **Print the retrieved chunks** before every answer
- [ ] Answers "I don't know" for questions outside the documents

**Done when:** it answers correctly from your documents and refuses questions outside them.

---

## Phase 3: Chunking Experiments ⭐ — ⬜

**Learn**
- [ ] Effect of chunk size (too small = missing context, too big = diluted meaning)
- [ ] Overlap, and why it helps
- [ ] Structure-aware splitting (by headings or pages) vs fixed size

**Practice project: Chunking Lab**
- [ ] Write 10 fixed test questions
- [ ] Run them with chunk sizes **300 / 800 / 1500** (and 2 overlap values)
- [ ] Record in a table whether the correct chunk was retrieved for each setting
- [ ] Write 3–5 lines of conclusions in `rag_info.txt`

**Done when:** you can predict what goes wrong with a given chunking setup.

---

## Phase 4: Evaluation ⭐ — ⬜

**Learn**
- [ ] Golden dataset = question + expected answer + source chunk/page
- [ ] **Retrieval metrics:** hit rate, recall@k (did the right chunk show up?)
- [ ] **Answer metrics:** faithfulness (no made-up facts), correctness (LLM as judge)
- [ ] LangSmith datasets + `client.evaluate()`

**Practice project: RAG Eval Harness**
- [ ] Create 20–30 golden questions as a LangSmith dataset
- [ ] Code evaluator: hit rate / recall@k
- [ ] LLM-as-judge evaluator: faithfulness and correctness
- [ ] Run a baseline experiment (`v1-naive`) and save the scores

**Done when:** every later change comes with a score ("v2 beats v1 by X").

---

## Phase 5: Better Retrieval — ⬜

**Learn**
- [ ] Hybrid search: BM25 (keyword) + vector, combined
- [ ] Reranking: retrieve the top 20, rerank with a cross-encoder, keep the top 5
- [ ] Metadata filters (source, page, date)
- [ ] Query rewriting (rephrase vague questions before searching)

**Practice project: Retrieval Upgrade with Proof**
- [ ] Add hybrid search, then run the eval
- [ ] Add reranking, then run the eval
- [ ] Add metadata filtering, then run the eval
- [ ] Results table: technique → retrieval score → answer score. Keep only what helped.

**Done when:** your score has clearly improved, and you know which technique caused it.

---

## Phase 6: Agentic RAG with LangGraph — ⬜

**Learn**
- [ ] Retrieval as a **tool** (like the ReAct agent)
- [ ] Deciding whether to retrieve (small talk doesn't need search)
- [ ] Checking relevance, and rewriting the query and searching again if results are poor
- [ ] Citations (source file + page in every answer)
- [ ] Memory via checkpointer (follow-up questions)

**Practice project: Research Assistant Agent**
- [ ] LangGraph agent: `agent → retrieve tool → grade relevance → answer` (or retry)
- [ ] Every answer cites `[file, page]`
- [ ] Follow-ups work ("and what about the second one?")
- [ ] Run your Phase 4 eval on it and compare with the Phase 5 pipeline

**Done when:** it handles follow-up and multi-part questions correctly, with citations.

---

## Phase 7: Production Basics — ⬜

**Learn**
- [ ] Updating the index when documents change (add, delete, re-index)
- [ ] PDFs with tables and messy layouts
- [ ] Caching, cost and latency tracking
- [ ] Tracing and debugging bad answers in LangSmith

**Practice project: Doc Q&A Service**
- [ ] FastAPI endpoint (`/ask`) or a Streamlit UI
- [ ] Upload a new PDF, which gets indexed automatically
- [ ] Shows the answer, its sources and the time taken
- [ ] Find one bad answer from a trace, fix it, and add it to the eval set

**Done when:** someone else can use it, and you can debug any bad answer from its trace.

---

## 🏆 Capstone Projects (pick 1–2 to master RAG)

Each capstone must have: **an eval set (30+ questions), citations, hybrid retrieval + reranking, a LangGraph agent, and before/after scores.**

### Option A: Tender / RFP Q&A Assistant — ⬜
- [ ] Index a few RFP PDFs you already have (no scraping)
- [ ] Answer: eligibility criteria, EMD, PBG, deadlines, penalties, scope
- [ ] Metadata filter by tender
- [ ] Compare two tenders side by side
- [ ] Handle tables (EMD/fee tables) correctly

### Option B: Personal ML Knowledge Base — ⬜
- [ ] Index your Python/ML notes, notebooks and docs
- [ ] Answers with links back to the exact notebook or section
- [ ] Re-indexes automatically when notes change

### Option C: Codebase Q&A — ⬜
- [ ] Index this repo (code-aware chunking by function or class)
- [ ] "Where is X implemented?" and "How does Y work?" with file:line citations
- [ ] Compare code-aware chunking with plain text chunking in your eval

---

## Skip for Now (the low-yield 80%)

GraphRAG · fine-tuning embedding models · comparing many vector DBs · multimodal RAG · custom frameworks.
Come back only when your eval shows a problem one of these solves.

---

## Principal Engineer Rules

1. **Debug retrieval first.** Most wrong answers mean the right chunk was never retrieved. Always print the retrieved chunks.
2. **Change one thing at a time**, then measure.
3. **Keep it simple until the eval says otherwise.**
4. **The eval set is your most valuable asset.** Add every bad answer you find to it.

---

## ✅ Mastery Checklist

- [ ] I can explain the full RAG flow without notes
- [ ] I can choose chunking settings and justify them with eval results
- [ ] I can measure retrieval and answer quality separately
- [ ] I can improve a RAG system and prove the improvement with numbers
- [ ] I can build agentic RAG with citations and memory
- [ ] I can debug any bad answer from its trace
- [ ] I have completed at least one capstone project
