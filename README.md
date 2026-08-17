# LEC AI Build Assessment: Multi-Step Academic Reasoning Agent

This is a lightweight, two-step autonomous agent designed to retrieve, analyze, and rank academic papers based on conflicting methodological claims.

## The Research Question
**"Do AI Code Assistants (like GitHub Copilot) improve overall software quality, or do they introduce subtle security vulnerabilities and code churn?"**

I chose this topic because the academic claims are highly conflicting: self-reported developer surveys claim massive productivity boosts, while objective codebase analyses often show increased code churn and security flaws. The agent must resolve these conflicting data types.

## Architecture (Two-Step Reasoning)
1. **Phase 1 (Extraction):** The agent queries the arXiv API, parses structured metadata (Title, Authors, Date, Abstract), and uses Gemini to extract the core methodological claim and assign a baseline relevance score.
2. **Phase 2 (Conflict Resolution):** The agent reviews the Pass 1 analyses collectively. It is prompted to act as a Senior AI Architect, forcing it to weigh *empirical security analysis* against *survey-based productivity*. It ranks the top 3 and explicitly defends its judgment call.

## How to Run
1. Clone the repository.
2. Install dependencies: `pip install arxiv google-genai`
3. Export your free Gemini API key: `export GEMINI_API_KEY="your_key"`
4. Run the agent: `python main.py`

## What I Would Do With More Time
If I had another week to build this out for production at LEC AI, I would:
1. **Implement Pydantic Structured Outputs:** I would force the LLM to return strict JSON using `response_schema` to ensure the ranking could be parsed programmatically into a database, rather than just outputting raw text.
2. **Citation Graph Integration:** I would query Semantic Scholar's API to weigh the paper's citation count as a proxy for peer trust, penalizing highly controversial papers with low citations.
3. **Full-Text RAG:** Currently, the agent only reads abstracts to save time and context windows. I would implement a PDF parser to chunk and vectorize the full paper methodology sections.
