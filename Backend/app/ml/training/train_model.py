import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

data = pd.read_csv("app/ml/training/dataset.csv")

X = data["review"]
y = data["sentiment"]

vectorizer = TfidfVectorizer()

X_vectorized = vectorizer.fit_transform(X)

label_encoder = LabelEncoder()

y_encoded = label_encoder.fit_transform(y)

model = LogisticRegression()

model.fit(X_vectorized, y_encoded)

joblib.dump(model, "app/ml/model/sentiment_model.pkl")
joblib.dump(vectorizer, "app/ml/model/vectorizer.pkl")
joblib.dump(label_encoder, "app/ml/model/label_encoder.pkl")

print("Model Trained Successfully")