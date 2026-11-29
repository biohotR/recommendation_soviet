"""TF-IDF and cosine similarity for Tesco descriptions; Python 3.9+, no dependencies."""

import argparse
import csv
import json
import math
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOPWORDS = frozenset("""
a an and are as at be been being but by can could did do does doing for from
had has have having he her here hers him his how i if in into is it its itself
just me more most my no nor not of on once only or other our ours out over own
same she should so some such than that the their theirs them themselves then
there these they this those through to too under until up us very was we were
what when where which while who why will with would you your yours yourself
""".split())


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data):
        if not self.hidden_depth:
            self.parts.append(data)


def clean_html(text):
    parser = TextExtractor()
    parser.feed(text or "")
    parser.close()
    return " ".join(" ".join(parser.parts).split())


def tokenize(text):
    return [word for word in re.findall(r"\b[a-z]{2,}\b", text.lower())
            if word not in STOPWORDS]


def tfidf_vectors(documents):
    """Raw TF * smoothed IDF, followed by L2 normalization; sparse dictionaries."""
    counts = [Counter(tokenize(document)) for document in documents]
    frequencies = Counter()
    for count in counts:
        frequencies.update(count.keys())
    if not frequencies:
        raise ValueError("No usable words remain after preprocessing.")
    idf = {word: math.log((1 + len(documents)) / (1 + df)) + 1
           for word, df in frequencies.items()}
    vectors = []
    for count in counts:
        vector = {word: frequency * idf[word] for word, frequency in count.items()}
        norm = math.sqrt(sum(weight**2 for weight in vector.values()))
        vectors.append({word: weight / norm for word, weight in vector.items()}
                       if norm else {})
    return vectors, idf


def cosine_similarity(a, b):
    norm_a = math.sqrt(sum(weight**2 for weight in a.values()))
    norm_b = math.sqrt(sum(weight**2 for weight in b.values()))
    if not norm_a or not norm_b:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    dot = sum(weight * b.get(word, 0) for word, weight in a.items())
    return max(-1.0, min(1.0, dot / (norm_a * norm_b)))


def similarity_matrix(vectors):
    matrix = [[0.0] * len(vectors) for _ in vectors]
    for i, vector in enumerate(vectors):
        matrix[i][i] = 1.0 if vector else 0.0
        for j in range(i):
            matrix[i][j] = matrix[j][i] = cosine_similarity(vector, vectors[j])
    return matrix


def load_products(path):
    with path.open(encoding="utf-8") as source:
        products = json.load(source)
    if not isinstance(products, list) or len(products) < 2:
        raise ValueError("Dataset must be a JSON array with at least two products.")
    if any(not isinstance(p, dict) or not isinstance(p.get("description"), str)
           for p in products):
        raise ValueError("Every product must have a string description.")
    return products


def export_results(products, documents, vectors, idf, matrix, output, top_k):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "similarity_matrix.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["product_index"] + list(range(len(products))))
        for i, row in enumerate(matrix):
            writer.writerow([i] + [f"{score:.8f}" for score in row])
    cleaned = [dict(index=i, sku=p.get("sku"), name=p.get("name", ""),
                    description=documents[i], token_count=len(tokenize(documents[i])))
               for i, p in enumerate(products)]
    ranked = sorted(((matrix[i][j], i, j) for i in range(len(products))
                     for j in range(i + 1, len(products))),
                    key=lambda pair: (-pair[0], pair[1], pair[2]))
    pairs = []
    for score, i, j in ranked[:top_k]:
        shared = vectors[i].keys() & vectors[j].keys()
        terms = sorted(shared, key=lambda term: (-vectors[i][term] * vectors[j][term], term))
        pairs.append(dict(index_a=i, index_b=j, name_a=products[i].get("name", ""),
                          name_b=products[j].get("name", ""), similarity=round(score, 8),
                          shared_terms=terms[:12]))
    summary = dict(products=len(products), vocabulary_size=len(idf),
                   matrix_shape=[len(products), len(products)],
                   unique_pairs=len(ranked), zero_vectors=sum(not v for v in vectors))
    for filename, data in [("products_cleaned.json", cleaned), ("top_pairs.json", pairs),
                           ("summary.json", summary)]:
        (output / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2)
                                       + "\n", encoding="utf-8")
    return pairs, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "data/tesco_sample.json")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be at least 1")
    try:
        products = load_products(args.input)
        documents = [clean_html(p["description"]) for p in products]
        vectors, idf = tfidf_vectors(documents)
        matrix = similarity_matrix(vectors)
        pairs, summary = export_results(products, documents, vectors, idf, matrix,
                                        args.output, args.top)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(json.dumps(summary, indent=2))
    for pair in pairs:
        print(f"{pair['similarity']:.6f} | [{pair['index_a']}] {pair['name_a']}"
              f" <-> [{pair['index_b']}] {pair['name_b']}")
    print(f"Results: {args.output.resolve()}")


if __name__ == "__main__":
    main()
