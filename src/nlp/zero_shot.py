from transformers import pipeline

import sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT) 

import settings
import utils

def run_zero_shot_classification(rec_text: str, high_level_labels: list[str]) -> tuple[str, float]:
    # Load zero-shot classification pipeline with a multilingual NLI model
    classifier = pipeline("zero-shot-classification", 
                        model="joeddav/xlm-roberta-large-xnli")  # XLM-R large model

    result = classifier(rec_text, candidate_labels=high_level_labels)
    return result
    return result["scores"][0], result["labels"][0]

if __name__ == "__main__":
    s = sys.stdin.read()
    s_list = s.split()
    rec_text = " ".join(s_list)

    acc_saft = utils.load_account_saft()
    result = run_zero_shot_classification(rec_text, acc_saft)

    if result is None:
        print("Could not confidently map to a SAF-T account.")
    else:
        for i in range(3):
            print(f"{result['scores'][i]:.3f} -> {result['labels'][i]}")
