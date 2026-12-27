# PolicyLens

Ask questions about car insurance and compare **HDFC ERGO**, **AIG** and **Digit** side by side. Every answer comes only from the insurers' brochures, and if a brochure doesn't cover the question, the app says so instead of guessing.

Built with RAG, Pinecone, a BGE reranker and Streamlit.

> Demo: [add video link]

## Features

- **Per-insurer retrieval:** each insurer is searched separately using Pinecone metadata filters, so one brochure's chunks never crowd out the others.
- **Reranking:** a cross-encoder (`BAAI/bge-reranker-v2-m3`) re-scores the retrieved chunks and drops weak matches.
- **Grounded answers:** the LLM answers only from the retrieved excerpts and cites the source for each claim.
- **Honest gaps:** if an insurer has no relevant excerpt, the answer says *"No information available in the \<Insurer\> brochure."*
- **Comparison table:** each answer ends with a short table across the three insurers.
- **Source viewer:** expand the excerpts behind every answer to check them.

## How it works

```
Question
   |
   v
Embed query
   |
   v
Pinecone search, once per insurer (metadata filter on source)
   |
   v
BGE reranker: keep top chunks above a score cutoff, per insurer
   |
   v
Prompt: labeled excerpts + strict grounding rules
   |
   v
LLM answer + comparison table  -->  Streamlit UI (with sources)
```

## Tech stack

| Part | Tool |
|---|---|
| Vector database | Pinecone |
| Reranker | `BAAI/bge-reranker-v2-m3` (sentence-transformers) |
| Embeddings | [add embedding model] |
| LLM | [add LLM] |
| UI | Streamlit |
| Language | Python 3.10+ |

## Data

Three car insurance brochures (HDFC ERGO, AIG, Digit), chunked and stored in a single Pinecone index. Each chunk carries this metadata:

| Field | Example |
|---|---|
| `source` | `ergo_car_insurance` |
| `chunk_index` | `1` |
| `text` | chunk text |
| `type` | `prose` |

## Setup

1. Clone the repo and create a virtual environment:

   ```bash
   git clone [repo url]
   cd [repo folder]
   python -m venv myenv
   myenv\Scripts\activate        # Windows
   # source myenv/bin/activate   # macOS / Linux
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root:

   ```
   PINECONE_API_KEY=your_key
   PINECONE_INDEX=your_index_name
   LLM_API_KEY=your_key
   HF_TOKEN=your_token                      # optional, faster model downloads
   HF_HUB_DISABLE_SYMLINKS_WARNING=1        # optional, hides a Windows warning
   ```

3. Ingest the brochures into Pinecone (skip if the index is already populated):

   ```bash
   python [ingest script]
   ```

4. Run the app:

   ```bash
   streamlit run [app file].py
   ```

The first run downloads the reranker model (about 2 GB). Later runs load it from the cache.

## Example questions

- Is theft of the vehicle covered?
- Are floods and earthquakes covered under own damage?
- Is engine protection available?
- Is roadside assistance included?
- How do I make a claim?
- What is not covered under the policy?

**Should return "No information available":**

- What is the premium for a 2020 Honda City?
- Is my policy valid in Nepal?

## Limitations

- Answers reflect the brochures only. Brochures are marketing summaries, not full policy wordings, so a missing answer does not mean something is not covered.
- Premiums, exact limits and terms can differ by plan and change over time. Check the insurer's policy wording before buying.
- The reranker score cutoff needs tuning on real questions.
- This is a learning project, not financial or insurance advice.

## Roadmap

- Evaluation: recall, precision, faithfulness, contextual recall and answer relevancy, using DeepEval and RAGAS
- Query rewriting
- Hybrid search (keyword + semantic)
- Page-level citations and overlapping chunks
- Let users upload and query their own policies

## Disclaimer

HDFC ERGO, AIG and Digit are trademarks of their respective owners. This project is not affiliated with or endorsed by any of them.
