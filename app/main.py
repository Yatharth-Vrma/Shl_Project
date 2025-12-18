from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from shl_project.advanced_search import AdvancedRecommender
import os

app = FastAPI()

# Global variables
recommender = None

# Schemas
class RecommendationRequest(BaseModel):
    query: str

class AssessmentResponse(BaseModel):
    url: str
    name: str
    adaptive_support: str
    description: str
    duration: int
    remote_support: str
    test_type: List[str]

class RecommendationResponse(BaseModel):
    recommended_assessments: List[AssessmentResponse]

# Startup Event
@app.on_event("startup")
async def load_model():
    global recommender
    try:
        recommender = AdvancedRecommender()
        print("Recommender initialized.")
    except Exception as e:
        print(f"Error loading recommender: {e}")

# Helper functions
def parse_duration(duration_str):
    try:
        import re
        match = re.search(r'\d+', str(duration_str))
        if match:
            return int(match.group(0))
        return 0
    except:
        return 0

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/recommend", response_model=RecommendationResponse)
async def recommend(request: RecommendationRequest):
    if not recommender:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    query = request.query
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
        
    results_raw = recommender.search(query, top_k=10)
    
    results = []
    for item in results_raw:
        duration_int = parse_duration(item.get('duration', '0'))
        
        results.append(AssessmentResponse(
            url=item['url'],
            name=item['name'],
            adaptive_support="No", 
            description=item['description'][:200] + "..." if len(item['description']) > 200 else item['description'],
            duration=duration_int,
            remote_support="Yes", 
            test_type=item['categories']
        ))
        
    return RecommendationResponse(recommended_assessments=results)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)