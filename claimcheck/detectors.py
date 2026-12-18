"""Thin wrappers around the checkers. Load one per process (memory is tight).

lettuce: RAGTruth-trained token classifier -> predicted hallucination spans
hhem:    Vectara HHEM-2.1-Open -> support probability for (premise, hypothesis)
minicheck: MiniCheck-Flan-T5-Large (no RAGTruth in training) -> support probability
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


class MiniCheckFT5:
    def __init__(self):
        from minicheck.minicheck import MiniCheck
        self.model = MiniCheck(model_name="flan-t5-large", cache_dir=None)

    def scores(self, pairs):
        """pairs = [(document, claim)] -> support probabilities (max over 500-word chunks)."""
        pred_label, raw_prob, _, _ = self.model.score(docs=[d for d, _ in pairs],
                                                      claims=[c for _, c in pairs])
        return [float(x) for x in raw_prob]


class FactCG:
    """FactCG-DeBERTa-v3-Large (NAACL 2025; not trained on RAGTruth).

    Re-implements the authors' inference (github.com/derenlei/FactCG,
    factcg/inference.py) instead of importing it: split the document into
    nltk sentences, pack them into chunks of <= 550 nltk word tokens, wrap each
    (chunk, claim) in their yes/no prompt, take softmax(logits)[:, 1] as the
    support probability, and keep the max over chunks.
    """
    TEMPLATE = ("{text_a}\n\nChoose your answer: based on the paragraph above can we conclude "
                "that \"{text_b}\"?\n\nOPTIONS:\n- Yes\n- No\nI think the answer is ")

    def __init__(self, path="yaxili96/FactCG-DeBERTa-v3-Large"):
        # torch 2.16 dropped torch.jit.script, which transformers 4.57's DeBERTa code
        # still uses as a decorator. A no-op decorator keeps the maths identical.
        if not hasattr(torch.jit, "script"):
            torch.jit.script = lambda fn: fn
        from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer
        config = AutoConfig.from_pretrained(path, num_labels=2, finetuning_task="text-classification")
        config.problem_type = "single_label_classification"
        self.tok = AutoTokenizer.from_pretrained(path, use_fast=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(path, config=config).eval()

    @staticmethod
    def chunks(doc, max_tokens=550):
        from nltk.tokenize import sent_tokenize, word_tokenize
        out, cur, n = [], [], 0
        for s in sent_tokenize(doc):
            k = len(word_tokenize(s))
            if cur and n + k > max_tokens:
                out.append("\n".join(cur))
                cur, n = [], 0
            cur.append(s)
            n += k
        if cur:
            out.append("\n".join(cur))
        return out

    def scores(self, pairs):
        res = []
        for doc, claim in pairs:
            texts = [self.TEMPLATE.format(text_a=c, text_b=claim) for c in self.chunks(doc)]
            enc = self.tok(texts, truncation=True, max_length=2048, padding="longest",
                           return_tensors="pt")
            with torch.no_grad():
                probs = torch.softmax(self.model(**enc).logits, dim=-1)[:, 1]
            res.append(float(probs.max()))
        return res
