import json
import pickle
import numpy as np
import pandas as pd
from shl_project.advanced_search import AdvancedRecommender

TRAINING_DATA = "Gen_AI Dataset.xlsx"

def evaluate_on_train():
    rec = AdvancedRecommender("shl_project/data/embeddings.pkl")
    
    # Load Training Data
    print("Loading labeled training data...")
    df_train = pd.read_excel(TRAINING_DATA, sheet_name='Training Data')
    
    ground_truth = {}
    for _, row in df_train.iterrows():
        q = row['Query'].strip()
        url = row['Assessment_url'].strip()
        if q not in ground_truth:
            ground_truth[q] = []
        ground_truth[q].append(url)
        
    recalls = []
    
    print("\n--- Evaluation Results ---")
    for query, relevant_urls in ground_truth.items():
        # Retrieve
        results = rec.search(query, top_k=10)
        retrieved_urls = [r['url'] for r in results]
        
        # Calculate Recall
        relevant_set = set(relevant_urls)
        retrieved_set = set(retrieved_urls)
        
        # Normalize
        rel_norm = {u.rstrip('/') for u in relevant_set}
        ret_norm = {u.rstrip('/') for u in retrieved_set}
        
        matches = len(rel_norm.intersection(ret_norm))
        total_relevant = len(rel_norm)
        
        recall = matches / total_relevant if total_relevant > 0 else 0
        recalls.append(recall)
        
        print(f"Query: {query[:40]}... | Recall: {recall:.2f}")
        
    print(f"\nMean Recall@10: {np.mean(recalls):.4f}")

if __name__ == "__main__":
    evaluate_on_train()
