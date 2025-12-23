from fastapi import FastAPI
from app.schemas import EmailRequest, PredictionResponse
from app.model_loader import model, vectorizer
import numpy as np

app = FastAPI(
    title="Email AI Classifier API",
    description="Spam classification using Naive Bayes",
    version="1.0"
)

@app.get("/")
def health_check():
    return {"status": "API is running"}

@app.post("/predict", response_model=PredictionResponse)
def predict_spam(request: EmailRequest):
    text = request.text

    # Vectorize input
    text_vector = vectorizer.transform([text])

    # Predict
    prediction = model.predict(text_vector)[0]
    probability = model.predict_proba(text_vector)[0]

    label = "spam" if prediction == 1 else "ham"
    confidence = float(np.max(probability))

    return {
        "prediction": label,
        "confidence": round(confidence, 2)
    }
