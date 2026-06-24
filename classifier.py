import re
import pickle
import math
from collections import defaultdict, Counter

class TextPreprocessor:
    """Simple text preprocessing without NLTK"""

    STOPWORDS = {
        'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
        'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers',
        'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves',
        'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are',
        'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does',
        'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until',
        'while', 'of', 'at', 'by', 'for', 'with', 'through', 'during', 'before', 'after',
        'above', 'below', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again',
        'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all',
        'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
        'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will',
        'just', 'don', 'should', 'now', 'to', 'from'
    }

    def preprocess(self, text):
        text = text.lower()
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        words = text.split()
        words = [w for w in words if w not in self.STOPWORDS and len(w) > 2]
        return words

class NaiveBayesClassifier:
    """Custom Naive Bayes classifier in pure Python"""

    def __init__(self):
        self.class_word_counts = defaultdict(Counter)
        self.class_counts = Counter()
        self.vocab = set()
        self.total_words = 0
        self.classes = []

    def fit(self, texts, labels):
        for text, label in zip(texts, labels):
            self.class_counts[label] += 1
            for word in text:
                self.class_word_counts[label][word] += 1
                self.vocab.add(word)
                self.total_words += 1

        self.classes = list(self.class_counts.keys())

    def predict(self, text):
        scores = {}
        total_docs = sum(self.class_counts.values())

        for cls in self.classes:
            log_prob = math.log(self.class_counts[cls] / total_docs)
            class_word_count = sum(self.class_word_counts[cls].values())
            vocab_size = len(self.vocab)

            for word in text:
                word_count = self.class_word_counts[cls].get(word, 0)
                word_prob = (word_count + 1) / (class_word_count + vocab_size)
                log_prob += math.log(word_prob)

            scores[cls] = log_prob

        predicted = max(scores, key=scores.get)

        max_score = max(scores.values())
        exp_scores = {cls: math.exp(score - max_score) for cls, score in scores.items()}
        total_exp = sum(exp_scores.values())
        probabilities = {cls: round((exp / total_exp) * 100, 2) for cls, exp in exp_scores.items()}

        return predicted, probabilities

class TicketClassifier:
    """Main ticket classification system"""

    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.category_classifier = NaiveBayesClassifier()
        self.priority_classifier = NaiveBayesClassifier()

    def train(self, df):
        processed_texts = df['text'].apply(self.preprocessor.preprocess).tolist()

        self.category_classifier.fit(processed_texts, df['category'].tolist())
        self.priority_classifier.fit(processed_texts, df['priority'].tolist())

        cat_correct = sum(
            1 for text, true_cat in zip(processed_texts, df['category'])
            if self.category_classifier.predict(text)[0] == true_cat
        )
        pri_correct = sum(
            1 for text, true_pri in zip(processed_texts, df['priority'])
            if self.priority_classifier.predict(text)[0] == true_pri
        )

        cat_acc = cat_correct / len(df)
        pri_acc = pri_correct / len(df)

        print("=" * 50)
        print("CATEGORY CLASSIFICATION REPORT")
        print("=" * 50)
        print(f"Training Accuracy: {cat_acc:.2%}")

        print("\n" + "=" * 50)
        print("PRIORITY CLASSIFICATION REPORT")
        print("=" * 50)
        print(f"Training Accuracy: {pri_acc:.2%}")

        return {
            'category_accuracy': cat_acc,
            'priority_accuracy': pri_acc
        }

    def predict(self, text):
        processed = self.preprocessor.preprocess(text)

        category, cat_probs = self.category_classifier.predict(processed)
        priority, pri_probs = self.priority_classifier.predict(processed)

        return {
            'category': category,
            'priority': priority,
            'category_confidence': cat_probs[category],
            'priority_confidence': pri_probs[priority],
            'all_categories': cat_probs,
            'all_priorities': pri_probs
        }

    def save(self, path='.'):
        with open(f'{path}/classifier_models.pkl', 'wb') as f:
            pickle.dump({
                'category': self.category_classifier,
                'priority': self.priority_classifier,
                'preprocessor': self.preprocessor
            }, f)
        print("Models saved successfully!")

    def load(self, path='.'):
        with open(f'{path}/classifier_models.pkl', 'rb') as f:
            models = pickle.load(f)
            self.category_classifier = models['category']
            self.priority_classifier = models['priority']
            self.preprocessor = models['preprocessor']
        print("Models loaded successfully!")

if __name__ == "__main__":
    import pandas as pd
    df = pd.read_csv('../dataset/support_tickets.csv')
    clf = TicketClassifier()
    clf.train(df)
    clf.save()

    test = "Server is crashing every 2 hours with 500 errors"
    result = clf.predict(test)
    print(f"\nTest: {test}")
    print(f"Category: {result['category']} ({result['category_confidence']}%)")
    print(f"Priority: {result['priority']} ({result['priority_confidence']}%)")
