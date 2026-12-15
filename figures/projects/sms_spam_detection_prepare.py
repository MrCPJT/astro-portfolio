"""Rebuild the SMS spam validation predictions and message lengths from
MrCPJT/SMS-Spam-Detection, following the notebook's preprocessing and split.

Usage: NLTK_DATA=DIR python sms_spam_detection_prepare.py PATH_TO_REPO

DIR must hold tokenizers/punkt_tab from nltk_data.

Models the notebook left unseeded are seeded here, so scores can differ from
the notebook's by a point or so.
"""

import re
import string
import sys
from pathlib import Path

import nltk
import pandas as pd
from nltk.stem import WordNetLemmatizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC

OUT = Path(__file__).resolve().parents[1] / "data/sms-spam-detection"

MODELS = {
    "Random forest": RandomForestClassifier(random_state=42),
    "Naive Bayes": MultinomialNB(),
    "Logistic reg.": LogisticRegression(),
    "SVM": SVC(random_state=42),
    "SGD": SGDClassifier(random_state=42),
    "KNN": KNeighborsClassifier(),
}

EXTRA_STOPWORDS = ["u", "im", "c", "ü", "ur", "4", "2", "dont", "doin", "ure"]


def identity(doc):
    return doc


def clean(text: str) -> str:
    for p in string.punctuation:
        text = text.replace(p, "")
    text = re.sub(r"\d+", "", text)
    text = re.sub(r"http\S+", "", text)
    return re.sub(r"\n", "", text).lower()


def main(repo: Path) -> None:
    nltk.data.path.insert(0, str(repo / "nltk_data"))
    df = pd.read_csv(repo / "data/spam.csv", encoding="latin-1").dropna(how="any", axis=1)
    df.columns = ["type", "text"]
    df["target"] = df["type"].map({"ham": 0, "spam": 1})
    df[["target"]].assign(chars=df["text"].str.len()).to_csv(OUT / "lengths.csv", index=False)

    # The repo nests the stopword list one folder deeper than NLTK expects.

    words = next((repo / "nltk_data/corpora/stopwords").rglob("english")).read_text().split()
    stop = set(words + EXTRA_STOPWORDS)
    lemma = WordNetLemmatizer()
    # Same token pipeline as the notebook, including its join-then-split steps,
    # which can leave empty-string tokens that some models are sensitive to.

    tokens = df["text"].map(clean).map(nltk.word_tokenize)
    tokens = tokens.map(lambda ws: " ".join(w for w in ws if w not in stop).split(" "))
    tokens = tokens.map(lambda ws: " ".join(lemma.lemmatize(w) for w in ws).split(" "))

    X_full, _, y_full, _ = train_test_split(tokens, df["target"], test_size=0.2, random_state=42)
    X_train, X_val, y_train, y_val = train_test_split(X_full, y_full, test_size=0.25, random_state=42)

    out = pd.DataFrame({"target": y_val.to_numpy()})
    for name, model in MODELS.items():
        pipe = Pipeline([
            ("vect", CountVectorizer(tokenizer=identity, preprocessor=identity, token_pattern=None)),
            ("tfidf", TfidfTransformer()),
            ("model", model),
        ])
        out[name] = pipe.fit(X_train, y_train).predict(X_val)
    out.to_csv(OUT / "val_predictions.csv", index=False)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
