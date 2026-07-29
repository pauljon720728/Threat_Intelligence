import logging
from transformers import pipeline
from app.schemas.ai import RecommendationRequest, RecommendationResponse, ThreatCategory
from app.services.ai.transformer_engine import ai_engine

logger = logging.getLogger(__name__)

class ThreatRecommendationEngine:
    def __init__(self):
        self.generative_pipeline = None
        
        # Rule-based mappings for deterministic outputs based on Threat Category
        self.rules = {
            ThreatCategory.malware: {
                "risk_level": "High",
                "priority": "Critical",
                "controls": ["Endpoint Detection and Response (EDR)", "Antivirus", "Network Segmentation"]
            },
            ThreatCategory.ransomware: {
                "risk_level": "Critical",
                "priority": "Critical",
                "controls": ["Offline Backups", "EDR", "Application Whitelisting"]
            },
            ThreatCategory.phishing: {
                "risk_level": "High",
                "priority": "High",
                "controls": ["Email Security Gateway", "Multi-Factor Authentication (MFA)", "User Training"]
            },
            ThreatCategory.vulnerability: {
                "risk_level": "High",
                "priority": "High",
                "controls": ["Patch Management", "Vulnerability Scanner", "Web Application Firewall (WAF)"]
            },
            ThreatCategory.ddos: {
                "risk_level": "Medium",
                "priority": "High",
                "controls": ["Anti-DDoS Service", "Rate Limiting", "CDN"]
            },
            ThreatCategory.other: {
                "risk_level": "Medium",
                "priority": "Medium",
                "controls": ["Intrusion Detection System (IDS)", "SIEM"]
            }
        }

    def _get_generative_pipeline(self):
        if not self.generative_pipeline:
            logger.info("Loading generative pipeline for recommendations...")
            # We reuse the same flan-t5-base model for generation
            self.generative_pipeline = pipeline("text2text-generation", model="google/flan-t5-base")
        return self.generative_pipeline

    def _generate(self, pipe, prompt: str, text: str) -> str:
        truncated_text = text[:1000] # Safe truncation for generation
        full_prompt = f"{prompt}\n\n{truncated_text}"
        # Setting max_length sufficiently high for answers
        result = pipe(full_prompt, max_length=150, do_sample=False)
        return result[0]['generated_text']

    def recommend(self, request: RecommendationRequest) -> RecommendationResponse:
        category = request.category
        
        # If category is not provided, we auto-detect it using our existing AI Engine
        if not category:
            logger.info("Category not provided. Auto-detecting via AI Engine...")
            # We create a dummy analysis request to get the category
            from app.schemas.ai import AIAnalysisRequest
            analysis = ai_engine.analyze(AIAnalysisRequest(text=request.text))
            category = analysis.category
            
        rule_set = self.rules.get(category, self.rules[ThreatCategory.other])
        
        pipe = self._get_generative_pipeline()
        
        immediate_actions = self._generate(pipe, "Given this threat context, list the immediate actions a security team should take:", request.text)
        mitigation_steps = self._generate(pipe, "Describe the long-term mitigation steps for this threat:", request.text)
        patch_rec = self._generate(pipe, "What are the specific patch recommendations or software updates needed for this threat?", request.text)
        firewall_rules = self._generate(pipe, "Suggest firewall rules, port blocking, or network mitigations for this threat:", request.text)
        awareness = self._generate(pipe, "Provide a brief security awareness tip for employees regarding this threat:", request.text)
        
        return RecommendationResponse(
            immediate_actions=immediate_actions,
            mitigation_steps=mitigation_steps,
            security_controls=rule_set["controls"],
            patch_recommendations=patch_rec,
            firewall_rules=firewall_rules,
            awareness_tips=awareness,
            risk_level=rule_set["risk_level"],
            priority=rule_set["priority"],
            confidence_score=0.85 # Static estimation for hybrid rule + generative approach
        )

threat_recommender = ThreatRecommendationEngine()
