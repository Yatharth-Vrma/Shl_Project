# SHL Assessment Recommendation Engine

A high-performance, hybrid semantic search recommendation system designed to match job descriptions or user queries with the most relevant SHL assessment products.

## 🚀 Overview

This project implements a **Retrieval-Augmented Generation (RAG)** style recommendation system. It goes beyond simple keyword matching by understanding the intent behind a query—specifically distinguishing between **Hard Skills** (technical proficiency) and **Soft Skills** (behavioral traits)—to provide a balanced suite of recommended assessments.

### Key Features
- **Hybrid Intent Detection:** Automatically detects if a query requires technical tests, behavioral assessments, or both.
- **Balanced Retrieval:** Ensures that results aren't dominated by a single category (e.g., providing both a Python coding test and a Personality assessment for a "Python Developer" query).
- **Interactive UI:** Built with Streamlit for easy testing and demonstration.
- **Robust API:** FastAPI backend for seamless integration.

## 🛠️ Architecture

1.  **Scraper:** Extracts product data from the SHL catalog, filtering for individual test solutions.
2.  **Embeddings:** Uses `all-MiniLM-L6-v2` for generating dense vector representations of products.
3.  **Recommender Engine:** A custom `AdvancedRecommender` that handles multi-domain balancing and semantic search.
4.  **Frontend:** Streamlit-based dashboard for real-time recommendations.

## 📦 Installation & Setup

### Prerequisites
- Python 3.8+
- Git

### Setup
1. **Clone the repository:**
   ```bash
   git clone https://github.com/Yatharth-Vrma/Shl_Project.git
   cd Shl_Project
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Prepare Data:**
   *(Ensure you have the catalog data, then run the embedding script)*
   ```bash
   python create_embeddings.py
   ```

## 🖥️ Usage

### Run the API
```bash
python -m app.main
```

### Run the Frontend (Streamlit)
```bash
streamlit run app/frontend.py
```

## 📊 Evaluation
To run the evaluation suite and check Mean Recall@10:
```bash
python evaluate_advanced.py
```

## 📄 Technical Documentation
For a deep dive into the methodology, intent balancing logic, and performance metrics, please refer to [docs/Technical_Report.md](docs/Technical_Report.md).

---
Developed for the SHL AI Research Intern Assessment.
