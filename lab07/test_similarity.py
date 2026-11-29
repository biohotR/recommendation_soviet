import math
import unittest
from similarity import clean_html, cosine_similarity, similarity_matrix, tfidf_vectors, tokenize


class SimilarityTests(unittest.TestCase):
    def test_laboratory_example(self):
        a = dict.fromkeys("artificial intelligence improves education".split(), 1)
        b = dict.fromkeys("artificial intelligence transforms education".split(), 1)
        self.assertAlmostEqual(cosine_similarity(a, b), 0.75)

    def test_html(self):
        self.assertEqual(clean_html("<p>Tea &amp; milk</p><p>Drink</p>"
                                    "<script>ignore()</script><style>hidden</style>"),
                         "Tea & milk Drink")

    def test_tokenization(self):
        self.assertEqual(tokenize("The MILK, with 25% cocoa!"), ["milk", "cocoa"])

    def test_known_tfidf_values(self):
        vectors, idf = tfidf_vectors(["apple apple pear", "pear"])
        weight = 2 * (math.log(3 / 2) + 1)
        self.assertAlmostEqual(idf["pear"], 1)
        self.assertAlmostEqual(vectors[0]["apple"], weight / math.sqrt(weight**2 + 1))
        self.assertAlmostEqual(cosine_similarity(vectors[0], vectors[1]),
                               1 / math.sqrt(weight**2 + 1))

    def test_identical_disjoint_and_empty(self):
        vectors, _ = tfidf_vectors(["apple pear", "apple pear", "cocoa", ""])
        matrix = similarity_matrix(vectors)
        self.assertAlmostEqual(matrix[0][1], 1)
        self.assertEqual(matrix[0][2], 0)
        self.assertEqual(matrix[3][3], 0)
        self.assertEqual(matrix, [list(row) for row in zip(*matrix)])

    def test_empty_vocabulary(self):
        with self.assertRaises(ValueError):
            tfidf_vectors(["the and", "123"])


if __name__ == "__main__":
    unittest.main()
