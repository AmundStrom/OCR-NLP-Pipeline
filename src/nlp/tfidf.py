from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT) 

import settings
import utils

def _build_saft_vectorizer(saf_t_accounts):
    corpus = [
        f"{acc['Name']} {acc['Report Item']} {acc['SAF-T Standard Account']}"
        for acc in saf_t_accounts
    ]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    X_accounts = vectorizer.fit_transform(corpus)
    return vectorizer, X_accounts


def _categorize_receipt_saft(rec_text, saf_t_accounts, vectorizer, X_accounts,
                            min_sim: float = 0.1, top_k: int = 3) -> list | None:
    """
    rec_text: string of OCR lines from the receipt
    saf_t_accounts: list of account dicts
    vectorizer, X_accounts: from build_saft_vectorizer
    min_sim: minimum cosine similarity for accepting a match
    top_k: how many suggestions to return
    """

    x = vectorizer.transform([rec_text])
    sims = cosine_similarity(x, X_accounts)[0]

    # Get top-k indices
    idx_sorted = np.argsort(sims)[::-1]  # descending
    top_idx = idx_sorted[:top_k]

    results = []
    for idx in top_idx:
        acc = saf_t_accounts[idx]
        results.append({
            "account": acc,
            "similarity": float(sims[idx]),
        })

    # Optionally, pick a “best” one if above threshold
    best = results[0]
    if best["similarity"] < min_sim:
        # No confident match
        return None

    return results


def run_tfidf_classification(rec_text: str, saf_t_accounts: list[dict], min_sim=0.15, top_k=3) -> list | None:

    vectorizer, X_accounts = _build_saft_vectorizer(saf_t_accounts)

    suggestions = _categorize_receipt_saft(
        rec_text,
        saf_t_accounts,
        vectorizer,
        X_accounts,
        min_sim=min_sim,
        top_k=top_k,
    )

    return suggestions

if __name__ == "__main__":
    s = sys.stdin.read()
    s_list = s.split()
    rec_text = " ".join(s_list)

    acc = utils.load_accounts()
    result = run_tfidf_classification(rec_text, acc, min_sim=0.15, top_k=3)
    
    if result is None:
        print("Could not confidently map to a SAF-T account.")
    else:
        for s in result:
            a = s["account"]
            print(f"{s['similarity']:.3f} -> {a['Name']}")