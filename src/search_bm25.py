import math
import re
from collections import Counter


def tokenize(text):
    return re.findall(r"[а-яa-z0-9]+", text.lower().replace("ё", "е"))


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.docs = [tokenize(d) for d in docs]
        self.k1, self.b, self.N = k1, b, len(docs)
        self.avgdl = sum(map(len, self.docs)) / self.N
        self.df = Counter(w for d in self.docs for w in set(d))
        self.tf = [Counter(d) for d in self.docs]

    def score(self, query, i):
        score = 0.0
        for w in tokenize(query):
            f = self.tf[i].get(w, 0)
            if f:
                n = self.df[w]
                idf = math.log(1 + (self.N - n + 0.5) / (n + 0.5))
                norm = 1 - self.b + self.b * len(self.docs[i]) / self.avgdl
                score += idf * f * (self.k1 + 1) / (f + self.k1 * norm)
        return score

    def search(self, query, k=5):
        ranked = sorted(((i, self.score(query, i)) for i in range(self.N)), key=lambda x: -x[1])
        return [(i, s) for i, s in ranked[:k] if s > 0]
