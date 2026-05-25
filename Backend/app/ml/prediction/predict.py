import joblib

model = joblib.load("app/ml/model/sentiment_model.pkl")
vectorizer = joblib.load("app/ml/model/vectorizer.pkl")
label_encoder = joblib.load("app/ml/model/label_encoder.pkl")

def predict_sentiment(text: str):
    transformed = vectorizer.transform([text])

    prediction = model.predict(transformed)[0]

    probabilities = model.predict_proba(transformed)[0]

    confidence = max(probabilities)

    sentiment = label_encoder.inverse_transform([prediction])[0]

    return {
        "sentiment": sentiment,
        "confidence": round(float(confidence) * 100, 2)
    }