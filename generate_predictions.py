import pandas as pd
from shl_project.advanced_search import AdvancedRecommender
import time

DATA_FILE = "shl_project/data/assessments.json"
EMBEDDING_FILE = "shl_project/data/embeddings.pkl"
INPUT_EXCEL = "Gen_AI Dataset.xlsx"
OUTPUT_CSV = "shl_project/submission.csv"

def generate_predictions():
    rec = AdvancedRecommender(EMBEDDING_FILE)
    
    print("Reading Test Data...")
    df_test = pd.read_excel(INPUT_EXCEL, sheet_name='Test Data')
    queries = df_test['Query'].tolist()
    
    results_list = []
    
    print(f"Processing {len(queries)} queries...")
    for query in queries:
        print(f"Query: {query[:50]}...")
        
        # Search
        results = rec.search(query, top_k=10)
        
        for item in results:
            results_list.append({
                "Query": query,
                "Assessment_url": item['url']
            })
            
    # Create DataFrame
    submission_df = pd.DataFrame(results_list)
    
    # Save
    submission_df.to_csv(OUTPUT_CSV, index=False)
    print(f"Saved predictions to {OUTPUT_CSV}")

if __name__ == "__main__":
    generate_predictions()