import logging
from transformers import pipeline
from app.services.ai.base import BaseAIEngine
from app.schemas.ai import AIAnalysisRequest, AIAnalysisResponse, ThreatCategory, ModelType

logger = logging.getLogger(__name__)

class TransformerEngine(BaseAIEngine):
    def __init__(self):
        # We use a singleton pattern for the pipelines to avoid reloading large models on every request.
        # Note: In production, consider lazy loading these only when requested or keeping them in memory 
        # depending on your RAM constraints.
        self.sentiment_pipeline = None
        self.classification_pipeline = None
        
        # We map the requested ModelType to specific huggingface models.
        # For simplicity, we use the default models provided by HF pipelines.
        self.model_configs = {
            ModelType.distilbert: "distilbert-base-uncased-finetuned-sst-2-english",
            ModelType.bert: "nlptown/bert-base-multilingual-uncased-sentiment",
            ModelType.roberta: "cardiffnlp/twitter-roberta-base-sentiment"
        }

    def _get_sentiment_pipeline(self, model_type: ModelType):
        # In a real heavy-duty app, we'd cache pipelines per model_type. 
        # For this PoC, we will just load a generic sentiment pipeline.
        if not self.sentiment_pipeline:
            logger.info("Loading Sentiment Pipeline into memory...")
            model_name = self.model_configs.get(model_type, "distilbert-base-uncased-finetuned-sst-2-english")
            self.sentiment_pipeline = pipeline("sentiment-analysis", model=model_name)
        return self.sentiment_pipeline

    def _get_classification_pipeline(self):
        if not self.classification_pipeline:
            logger.info("Loading Zero-Shot Classification Pipeline into memory...")
            # We use zero-shot classification to map text to our custom threat categories
            self.classification_pipeline = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
        return self.classification_pipeline

    def _map_sentiment(self, label: str) -> str:
        label = label.lower()
        if "positive" in label or "5 stars" in label:
            return "Positive"
        elif "negative" in label or "1 star" in label or "2 stars" in label:
            return "Negative"
        return "Neutral"

    def _calculate_severity(self, sentiment_label: str, categories: dict) -> str:
        # A simple heuristic: if it's a negative sentiment about malware/ransomware -> High/Critical
        top_category = categories['labels'][0]
        if top_category in ["Ransomware", "Vulnerability"] and sentiment_label == "Negative":
            return "Critical"
        elif top_category in ["Malware", "Phishing"]:
            return "High"
        elif top_category == "DDoS":
            return "Medium"
        return "Low"
        
    def _calculate_urgency(self, severity: str) -> str:
        if severity == "Critical":
            return "High"
        elif severity == "High":
            return "Medium"
        return "Low"

    def analyze(self, request: AIAnalysisRequest) -> AIAnalysisResponse:
        logger.info(f"Analyzing text with model {request.model_type.value}")
        
        # 1. Sentiment Analysis
        sentiment_pipe = self._get_sentiment_pipeline(request.model_type)
        sentiment_result = sentiment_pipe(request.text[:512])[0] # Truncate to 512 chars for safety
        
        mapped_sentiment = self._map_sentiment(sentiment_result['label'])
        
        # 2. Threat Classification (Zero Shot)
        classifier = self._get_classification_pipeline()
        candidate_labels = [cat.value for cat in ThreatCategory]
        class_result = classifier(request.text[:512], candidate_labels)
        
        top_category = class_result['labels'][0]
        
        # 3. Severity & Urgency derived heuristically (in a real ML pipeline, this would be a custom trained model)
        severity = self._calculate_severity(mapped_sentiment, class_result)
        urgency = self._calculate_urgency(severity)
        
        # 4. Confidence Score (using the top category score from zero-shot)
        confidence = class_result['scores'][0]

        return AIAnalysisResponse(
            sentiment=mapped_sentiment,
            severity=severity,
            category=ThreatCategory(top_category),
            urgency=urgency,
            confidence_score=confidence
        )

# Instantiate the engine
ai_engine = TransformerEngine()
