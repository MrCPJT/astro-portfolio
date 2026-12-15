"""Refit the ten validation-set classifiers from MrCPJT/Student-Success-Predictor
and save their predictions, so the figure script needs no training.

Usage: python student_success_predictor_prepare.py PATH_TO_REPO
"""

import sys
import warnings
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import BernoulliNB, GaussianNB, MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import SVC, LinearSVC
from sklearn.tree import DecisionTreeClassifier

OUT = Path(__file__).resolve().parents[1] / "data/student-success-predictor/val_predictions.csv"

# Same models, settings and order as the original notebook.

MODELS = {
    "Logistic regression": LogisticRegression(random_state=42),
    "Random forest": RandomForestClassifier(random_state=42),
    "Decision tree": DecisionTreeClassifier(random_state=42),
    "KNN": KNeighborsClassifier(),
    "SGD": SGDClassifier(random_state=42),
    "SVC": SVC(random_state=42),
    "Linear SVC": LinearSVC(dual=False, random_state=42),
    "Multinomial NB": MultinomialNB(),
    "Bernoulli NB": BernoulliNB(),
    "Gaussian NB": GaussianNB(),
}


def main(repo: Path) -> None:
    train = pd.read_csv(repo / "Data/train.csv")
    val = pd.read_csv(repo / "Data/val.csv")
    y_train, y_val = train.pop("target"), val.pop("target")

    dv = DictVectorizer(sparse=False)
    scaler = MinMaxScaler()
    X_train = scaler.fit_transform(dv.fit_transform(train.to_dict("records")))
    X_val = scaler.transform(dv.transform(val.to_dict("records")))

    out = pd.DataFrame({"target": y_val})
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for name, model in MODELS.items():
            out[name] = model.fit(X_train, y_train).predict(X_val)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
