import streamlit as st
import requests
import json
import pandas as pd

# Page config
st.set_page_config(
    page_title="SHL Assessment Recommender",
    page_icon="🎯",
    layout="wide"
)

# Title and Description
st.title("🎯 SHL Assessment Recommendation System")
st.markdown("""
This tool helps you find the most relevant **Individual Test Solutions** from the SHL catalog based on your job description or search query.
""")

# API Endpoint
API_URL = "http://localhost:8000/recommend"

# Input Area
with st.container():
    col1, col2 = st.columns([2, 1])
    with col1:
        query = st.text_area("Enter Job Description or Search Query:", height=100, 
                           placeholder="e.g. I need a Java developer who is good in collaborating with external teams and stakeholders.")
    with col2:
        st.write("### Tips")
        st.info("Try searching for specific roles (e.g., 'Project Manager'), skills (e.g., 'Python'), or soft skills (e.g., 'Leadership', 'Communication').")

    if st.button("Get Recommendations", type="primary"):
        if query:
            with st.spinner("Analyzing query and finding assessments..."):
                try:
                    response = requests.post(API_URL, json={"query": query})
                    if response.status_code == 200:
                        results = response.json().get("recommended_assessments", [])
                        
                        if results:
                            st.success(f"Found {len(results)} relevant assessments:")
                            
                            # Display Results
                            for item in results:
                                with st.expander(f"**{item['name']}** (Duration: {item['duration']} min)", expanded=True):
                                    st.markdown(f"**Description:** {item['description']}")
                                    st.markdown(f"**Test Types:** {', '.join(item['test_type'])}")
                                    st.markdown(f"**Link:** [View on SHL]({item['url']})")
                                    
                        else:
                            st.warning("No recommendations found.")
                    else:
                        st.error(f"Error communicating with API: {response.status_code}")
                except Exception as e:
                    st.error(f"Failed to connect to backend: {e}")
                    st.markdown("*Make sure the FastAPI server is running!*")
        else:
            st.warning("Please enter a query.")

# Footer
st.markdown("---")
st.caption("Powered by SHL Data & Semantic Embeddings")
