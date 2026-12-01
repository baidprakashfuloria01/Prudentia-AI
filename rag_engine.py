import numpy as np
import re

storage = {}

def index_chunks(session_id, chunks):
    storage[session_id] = chunks

def query(session_id, user_query, n=3):
    
    chunks = storage.get(session_id, [])
    if not chunks: return []
    
    # Simple keyword scoring
    q_words = set(re.findall(r'\w+', user_query.lower()))
    scores = []
    for c in chunks:
        c_words = set(re.findall(r'\w+', c.lower()))
        scores.append(len(q_words.intersection(c_words)))
    
    best_indices = np.argsort(scores)[-n:][::-1]
    return [chunks[i] for i in best_indices]
