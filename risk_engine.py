import random

def calculate_risk(text):

    # Rule-based logic: look for "penalty", "overdue", "high interest"
    score = 40 # Base score
    text_lower = text.lower()
    
    if "penalty" in text_lower: score += 20
    if "high" in text_lower: score += 15
    if "overdue" in text_lower: score += 20
    return min(score, 100)
