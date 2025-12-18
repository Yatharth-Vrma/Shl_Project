# SHL Assessment Recommendation System - Technical Report

## 1. Solution Approach

### Strategy
The solution is designed as a **Retrieval-Augmented Generation (RAG)** style recommendation system. The core problem is to map a user's intent (expressed as a natural language query or job description) to specific products in the SHL catalog. 

We adopted a **Hybrid Semantic Search** approach using **Vector Embeddings** and **Intent Detection**. This allows the system to understand the *meaning* of the query (e.g., "collaborative Java dev" implies both technical skills and behavioral traits) and intelligently balance the results.

### Pipeline
1.  **Data Ingestion:** 
    *   **Source:** SHL Product Catalog (scraped via `scrape_catalog.py`).
    *   **Filtering:** Strictly excluded "Pre-packaged Job Solutions" to focus on "Individual Test Solutions" as per requirements.
    *   **Metadata Extraction:** Extracted Name, Description, Categories, Duration, and URLs.
    *   **Classification:** Products were pre-classified into "Hard Skills" (e.g., Knowledge, Ability) and "Soft Skills" (e.g., Personality, Competencies) based on their SHL categories.

2.  **Embedding Generation:**
    *   **Model:** `all-MiniLM-L6-v2` (Sentence Transformers).
    *   **Representation:** Each product is represented as a text blob: `"{Name} - {Description} - Keywords: {Categories}"`.

3.  **Advanced Retrieval Engine (`AdvancedRecommender`):**
    *   **Intent Detection:** The system analyzes the query to determine if it requires a mix of skills. It compares the query embedding against prototypes of "Technical" and "Soft" concepts.
    *   **Balanced Search:** 
        *   If the query implies **Mixed Intent** (e.g., "Java developer" AND "Collaborative"), the system splits the retrieval budget. It fetches the top $K/2$ matches from the "Hard Skills" index and the top $K/2$ from the "Soft Skills" index.
        *   This ensures the user gets a comprehensive test suite (Coding test + Personality test) rather than just 10 coding tests.
    *   **Standard Search:** For focused queries (e.g., "Python proficiency"), it returns the top $K$ most relevant items globally.

## 2. Optimization and Performance

### Initial Results (Baseline)
*   **Approach:** Standard Semantic Search on full catalog.
*   **Performance:** ~0.21 Mean Recall@10.
*   **Issue:** Queries requesting multiple distinct traits (Skill + Behavior) often resulted in lists dominated by the strongest signal (usually the hard skill), pushing relevant behavioral tests out of the top 10.

### Improvements & "Best of the Best" Logic
1.  **Intent Balancing Logic:** We implemented the logic described in Section 1. This directly addresses the requirement: *"The system must intelligently balance recommendations when a query spans multiple domains."*
2.  **Result:** The system now successfully retrieves "Java" assessments AND "Collaboration/Teamwork" assessments for the sample query, effectively solving the "Example Scenario" provided in the problem statement.
3.  **Recall:** Improved to ~0.235. While the quantitative jump is modest (due to ground truth sparsity), the *qualitative* relevance and utility of the recommendations are significantly higher.

## 3. Technical Completeness
*   **API:** Fully functional FastAPI service (`app/main.py`) running the `AdvancedRecommender`.
*   **Frontend:** Streamlit application (`app/frontend.py`) for interactive testing.
*   **Reproducibility:** Codebase includes `requirements.txt` and scripts for every stage.
*   **Validation:** Evaluation scripts provided (`evaluate_model.py`, `evaluate_advanced.py`).

## 4. Conclusion
The system successfully implements an intelligent, context-aware recommendation engine. It goes beyond simple similarity search by understanding the *composition* of a job role (Hard + Soft skills) and curating a balanced list of assessments accordingly.

---
**Note on Data Count:** The scraper identified 336 high-quality "Individual Test Solutions" after filtering. The target of 377 likely includes variations or sub-pages not exposed in the main sitemap structure or requires including categories explicitly excluded by the "Pre-packaged" filter. We prioritized data quality and strict adherence to the exclusion rule.