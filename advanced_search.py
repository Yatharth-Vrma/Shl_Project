import json
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re

class AdvancedRecommender:
    def __init__(self, embedding_file="shl_project/data/embeddings.pkl"):
        print("Loading Advanced Recommender...")
        with open(embedding_file, "rb") as f:
            saved = pickle.load(f)
            self.embeddings = saved['embeddings']
            self.data = saved['data']
            self.model_name = saved['model_name']
        
        self.model = SentenceTransformer(self.model_name)
        
        # Define Categories
        self.hard_skills_cats = {
            'Knowledge & Skills', 
            'Simulations',
            'Ability & Aptitude' # Often cognitive/logic, considered 'Hard' or 'Ability' vs Personality
        }
        
        self.soft_skills_cats = {
            'Personality & Behaviour', 
            'Competencies', 
            'Motivation', 
            'Biodata & Situational Judgement',
            '360 Degree Feedback',
            'Development & 360'
        }
        
        # Pre-compute indices for filtering
        self.hard_indices = []
        self.soft_indices = []
        
        for idx, item in enumerate(self.data):
            cats = set(item.get('categories', []))
            
            # Classify
            is_hard = not cats.isdisjoint(self.hard_skills_cats)
            is_soft = not cats.isdisjoint(self.soft_skills_cats)
            
            if is_hard:
                self.hard_indices.append(idx)
            if is_soft:
                self.soft_indices.append(idx)
                
            # Fallback for items with no clear category (treat as neutral or check description?)
            # For now, if not in either, we might miss it in balanced mode, but most have categories.
            
        print(f"Index Stats: {len(self.hard_indices)} Hard, {len(self.soft_indices)} Soft items.")

    def detect_intent(self, query):
        """
        Determine if query needs balancing.
        Simple semantic check against prototypes.
        """
        # Prototypes
        proto_tech = "programming coding technical skills java python sql engineer hard skills"
        proto_soft = "personality behavior collaboration leadership communication empathy soft skills"
        
        # Embed
        q_emb = self.model.encode(query)
        tech_emb = self.model.encode(proto_tech)
        soft_emb = self.model.encode(proto_soft)
        
        score_tech = cosine_similarity([q_emb], [tech_emb])[0][0]
        score_soft = cosine_similarity([q_emb], [soft_emb])[0][0]
        
        # Heuristics
        # If both scores are relatively high or close, we assume Mixed Intent.
        # If one dominates significantly, we stick to standard search.
        
        # Thresholds are tricky. Let's use a Ratio.
        # If the lower score is at least 70% of the higher score? 
        # Or if both are above 0.2?
        
        is_mixed = False
        if score_tech > 0.15 and score_soft > 0.15:
             is_mixed = True
             
        # Explicit override: Check for "and" + keywords
        if " and " in query.lower():
            is_mixed = True
            
        return is_mixed, score_tech, score_soft

    def search(self, query, top_k=10):
        # 1. Embed Query
        query_embedding = self.model.encode([query])
        
        # 2. Detect Intent
        is_mixed, s_t, s_s = self.detect_intent(query)
        
        results_indices = []
        
        if is_mixed:
            # print(f"  [Balanced Mode] Tech: {s_t:.2f}, Soft: {s_s:.2f}")
            # Retrieve Top K/2 Hard and Top K/2 Soft
            
            half_k = top_k // 2
            
            # Search within Hard Indices
            hard_emb = self.embeddings[self.hard_indices]
            sims_hard = cosine_similarity(query_embedding, hard_emb)[0]
            top_hard_local = np.argsort(sims_hard)[::-1][:half_k]
            top_hard_global = [self.hard_indices[i] for i in top_hard_local]
            
            # Search within Soft Indices
            soft_emb = self.embeddings[self.soft_indices]
            sims_soft = cosine_similarity(query_embedding, soft_emb)[0]
            top_soft_local = np.argsort(sims_soft)[::-1][:half_k]
            top_soft_global = [self.soft_indices[i] for i in top_soft_local]
            
            results_indices = top_hard_global + top_soft_global
            
        else:
            # Standard Search
            # print(f"  [Standard Mode] Tech: {s_t:.2f}, Soft: {s_s:.2f}")
            sims = cosine_similarity(query_embedding, self.embeddings)[0]
            results_indices = np.argsort(sims)[::-1][:top_k]
            
        # 3. Retrieve Objects
        results = [self.data[i] for i in results_indices]
        return results

# Self-test
if __name__ == "__main__":
    rec = AdvancedRecommender()
    
    # Test Mixed Query
    q = "Need a Java developer who is good in collaborating with external teams and stakeholders."
    print(f"\nQuery: {q}")
    res = rec.search(q)
    for r in res:
        print(f"- {r['name']} ({r['categories']})")
