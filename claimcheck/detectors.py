"""Thin wrappers around the checkers. Load one per process (memory is tight).

lettuce: RAGTruth-trained token classifier -> predicted hallucination spans
hhem:    Vectara HHEM-2.1-Open -> support probability for (premise, hypothesis)
"""
import os

import torch

torch.set_num_threads(int(os.environ.get("CC_THREADS", "8")))

LETTUCE_BASE = "KRLabsOrg/lettucedect-base-modernbert-en-v1"
HHEM = "vectara/hallucination_evaluation_model"


class Lettuce:
    def __init__(self, model_path=LETTUCE_BASE):
        from lettucedetect.models.inference import HallucinationDetector
        self.det = HallucinationDetector(method="transformer", model_path=model_path)

    def spans(self, prompt, answer):
        """[{start, end, confidence, text}] in answer character offsets."""
        return self.det.predict_prompt(prompt, answer, output_format="spans")


class Hhem:
    def __init__(self):
        from transformers import AutoModelForSequenceClassification
        self.model = AutoModelForSequenceClassification.from_pretrained(
            HHEM, trust_remote_code=True).eval()

    def scores(self, pairs):
        """pairs = [(premise, hypothesis)] -> support probabilities in [0, 1]."""
        with torch.no_grad():
            return [float(x) for x in self.model.predict(pairs)]
