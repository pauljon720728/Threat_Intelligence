import logging
import html
from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
from transformers_interpret import SequenceClassificationExplainer
from app.schemas.ai import XAIExplanationRequest, XAIExplanationResponse
from app.services.ai.transformer_engine import ai_engine

logger = logging.getLogger(__name__)

class ThreatExplainerEngine:
    def __init__(self):
        self.generative_pipeline = None
        self.sentiment_explainer = None
        self.sentiment_model_name = "distilbert-base-uncased-finetuned-sst-2-english"

    def _get_generative_pipeline(self):
        if not self.generative_pipeline:
            logger.info("Loading generative pipeline for XAI reasoning...")
            self.generative_pipeline = pipeline("text2text-generation", model="google/flan-t5-base")
        return self.generative_pipeline

    def _get_sentiment_explainer(self):
        if not self.sentiment_explainer:
            logger.info("Loading Token Attribution Explainer (Captum)...")
            model = AutoModelForSequenceClassification.from_pretrained(self.sentiment_model_name)
            tokenizer = AutoTokenizer.from_pretrained(self.sentiment_model_name)
            # Create explainer for sentiment model
            self.sentiment_explainer = SequenceClassificationExplainer(model, tokenizer)
        return self.sentiment_explainer

    def _generate_reasoning(self, prompt: str, text: str) -> str:
        pipe = self._get_generative_pipeline()
        truncated = text[:1000]
        full_prompt = f"{prompt}\n\nText: {truncated}"
        res = pipe(full_prompt, max_length=150, do_sample=False)
        return res[0]['generated_text']

    def _generate_heatmap_html(self, word_attributions: list) -> str:
        """
        Converts [(word, score), ...] into an HTML string with opacity-based highlighting.
        Positive scores -> Red (Threat), Negative scores -> Blue (Safe)
        """
        html_parts = []
        # Find max absolute score for normalization
        max_val = max([abs(score) for word, score in word_attributions if word not in ['[CLS]', '[SEP]']], default=1.0)
        if max_val == 0: max_val = 1.0

        for word, score in word_attributions:
            if word in ['[CLS]', '[SEP]']:
                continue
                
            clean_word = html.escape(word.replace('##', ''))
            
            # Normalize opacity
            opacity = min(abs(score) / max_val, 1.0)
            
            if score > 0:
                # Red highlight for positive sentiment/threat words
                color = f"rgba(255, 99, 132, {opacity:.2f})"
            else:
                # Blue highlight for negative/safe words
                color = f"rgba(54, 162, 235, {opacity:.2f})"
                
            span = f'<span style="background-color: {color}; padding: 0 2px; border-radius: 2px;" title="Weight: {score:.3f}">{clean_word}</span>'
            html_parts.append(span)

        return " ".join(html_parts)

    def explain(self, request: XAIExplanationRequest) -> XAIExplanationResponse:
        # 1. Ensure we have the base analysis (severity, sentiment)
        severity = request.severity
        sentiment = request.sentiment
        category = request.category
        
        if not severity or not sentiment:
            from app.schemas.ai import AIAnalysisRequest
            analysis = ai_engine.analyze(AIAnalysisRequest(text=request.text))
            severity = analysis.severity
            sentiment = analysis.sentiment
            category = analysis.category

        # 2. Generative Reasoning
        sev_prompt = f"Explain step-by-step why the following text was classified as a {severity} severity {category} threat:"
        severity_explanation = self._generate_reasoning(sev_prompt, request.text)
        
        sent_prompt = f"Explain why the sentiment of the following threat report is considered {sentiment}:"
        sentiment_explanation = self._generate_reasoning(sent_prompt, request.text)

        # 3. Mathematical Attribution (Captum via transformers-interpret)
        # We only run this on the first ~512 chars to prevent OOM / massive compute latency on long texts
        truncated_for_attribution = request.text[:512]
        explainer = self._get_sentiment_explainer()
        word_attributions = explainer(truncated_for_attribution)
        
        # Filter and sort keywords by magnitude
        influential_keywords = {
            word.replace('##', ''): float(score)
            for word, score in sorted(word_attributions, key=lambda x: abs(x[1]), reverse=True)
            if word not in ['[CLS]', '[SEP]']
        }
        
        # Take top 10 for the dictionary
        top_keywords = dict(list(influential_keywords.items())[:10])

        # 4. Generate Visual Heatmap
        visual_highlight_html = self._generate_heatmap_html(word_attributions)

        return XAIExplanationResponse(
            severity_explanation=severity_explanation,
            sentiment_explanation=sentiment_explanation,
            influential_keywords=top_keywords,
            visual_highlight_html=visual_highlight_html,
            confidence_score=0.92
        )

xai_engine = ThreatExplainerEngine()
