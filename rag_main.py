from openai import OpenAI
from pinecone import Pinecone
from dotenv import load_dotenv

from re_ranker import rerank_docs

#config 
INDEX_NAME = "car-insurance"
NAMESPACE = "__default__"       
TOP_K = 5
OPENAI_MODEL = "gpt-4o-mini"

load_dotenv()

llm = OpenAI()                      
client = Pinecone()
index = client.Index(INDEX_NAME)

def insurer_from_id(doc_id: str) -> str:
    name = doc_id.rsplit("-", 1)[0].replace("_car_insurance", "")
    return name.replace("_", " ").title()


def retrieve(query: str):
    resp = index.documents.search(
        namespace=NAMESPACE,
        top_k=TOP_K,
        score_by=[{"type": "embed", "fields": ["text"], "query": query}],
        include_fields=["*"],
    )
    return resp.matches


def answer(query: str) -> str:
    matches = retrieve(query)
    reranked_matches = rerank_docs(query, matches, 3)
    context_parts = []
    for rank, m in enumerate(reranked_matches, start=1):
        insurer = insurer_from_id(m.id)
        text = getattr(m, "text", "")
        print(f"#{rank} {insurer} | {m.id} | score={m.score:.4f}")
        context_parts.append(f"[{m.id}] INSURER: {insurer}\n{text}")
    context = "\n\n".join(context_parts)

    system = ("""
        You are an assistant that answers questions about car insurance using ONLY the
excerpts provided from three insurer brochures: HDFC ERGO, AIG and Digit.

Each excerpt is labeled like [Insurer: Digit | Section: 4].

Rules:
1. Use only the excerpts below. Never use outside knowledge, and never guess or assume.
2. Answer for each insurer separately, using only that insurer's excerpts. Never mix them.
3. If an insurer has no relevant excerpt, write exactly:
   "No information available in the <Insurer> brochure."
4. If an excerpt only partly answers the question, give what it says and state what is missing.
   Excerpts may end mid-sentence, so do not complete cut-off text.
5. Quote numbers, limits and conditions exactly as written.
6. Cite after each claim, like (Digit, section 4).
7. If the question is unrelated to these brochures, say you can only answer from them.
8. Format: one short section per insurer, then a closing table:

| Aspect | HDFC ERGO | AIG | Digit |
|---|---|---|---|

Use "No information available" in any cell with no data."""
    )

    resp = llm.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Question: {query}\n\nExcerpts:\n{context}"},
        ],
    )
    return resp.choices[0].message.content

if __name__ == "__main__":
    q = input("Enter your question: ").strip()
    print("\n--- Retrieved ---")
    result = answer(q)
    print("\n--- Answer ---")
    print(result)