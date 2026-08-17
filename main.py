import arxiv
from google import genai
import os

# 1. API Initialization
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    print("Error: GEMINI_API_KEY environment variable is not set.")
    exit(1)

client = genai.Client(api_key=api_key)
MODEL_NAME = "gemini-3.5-flash"

# 2. Ingestion: Retrieve Papers from arXiv
def fetch_papers(query, max_results=5):
    print(f"\n[PHASE 1: RETRIEVAL] Querying arXiv for: '{query}'...")
    arxiv_client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance
    )
    
    papers = []
    for result in arxiv_client.results(search):
        paper = {
            "title": result.title,
            "published": result.published.strftime("%Y-%m-%d"),
            "authors": ", ".join([author.name for author in result.authors]), # Added Authors!
            "abstract": result.summary.replace('\n', ' ')[:1500],
            "url": result.entry_id
        }
        papers.append(paper)
        print(f"  + Retrieved: {paper['title']} by {paper['authors'].split(',')[0]} et al. ({paper['published']})")
    return papers

# 3. Reasoning Step 1: Claim Extraction & Relevance Scoring
def analyze_paper_claims(paper):
    print(f"[PHASE 2: REASONING STEP 1] Extracting claims for: {paper['title'][:50]}...")
    prompt = f"""
    You are an AI research assistant analyzing academic papers on AI Code Assistants (e.g. GitHub Copilot, LLM coding) and Software Quality/Productivity.
    
    Paper Details:
    - Title: {paper['title']}
    - Date: {paper['published']}
    - Abstract: {paper['abstract']}
    - Authors: {paper['authors']}
    
    Task:
    1. Summarize the core empirical claim or finding in 2 sentences.
    2. Note the primary methodology (e.g., human developer study, automated benchmark, repository analysis).
    3. Assign an initial Relevance Score (1-10) to the research question: 'Do AI code assistants help or hurt overall software quality?'
    """
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )
    return response.text

# 4. Reasoning Step 2: Conflict Resolution & Judgment Ranking
def rank_and_defend(analyzed_papers):
    print("\n[PHASE 3: REASONING STEP 2] Resolving conflicting claims and ranking top 3...")
    
    context = ""
    for idx, item in enumerate(analyzed_papers, start=1):
        context += f"\n--- PAPER {idx}: {item['paper']['title']} ({item['paper']['published']}) ---\n"
        context += f"Analysis:\n{item['analysis']}\n"

    prompt = f"""
    You are an expert AI research evaluator. Below are analyses of academic papers with potentially conflicting claims about AI code generation impact.

    {context}

    Your Task:
    1. Produce a final ranked list of the TOP 3 most defensible papers.
    2. Primary Criterion: Explicitly state the trade-off decision you made (e.g., did you favor Empirical Bug Measurement over Survey-Based Productivity, or Methodological Rigor over Recency?).
    3. Conflict Resolution: For your #1 and #2 choices, explicitly defend why one won over the other where their claims or methods diverged.
    """
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )
    return response.text

# 5. Main Pipeline Execution
if __name__ == "__main__":
    # Research Query: AI coding tools and code quality
    research_query = 'all:"copilot" OR all:"AI code assistant" AND all:"code quality"'
    
    # Step A: Retrieve
    raw_papers = fetch_papers(research_query, max_results=5)
    
    if not raw_papers:
        print("No papers retrieved. Check your query.")
        exit(1)
        
    # Step B: Pass 1 Analysis
    evaluated_corpus = []
    for p in raw_papers:
        analysis_text = analyze_paper_claims(p)
        evaluated_corpus.append({"paper": p, "analysis": analysis_text})
        
    # Step C: Pass 2 Ranking & Defense
    final_output = rank_and_defend(evaluated_corpus)
    
    print("\n" + "="*70)
    print("           FINAL RANKING AND CONFLICT RESOLUTION REPORT           ")
    print("="*70)
    print(final_output)
    print("="*70 + "\n")