import logging
from transformers import pipeline
from app.schemas.ai import SummarizationRequest, SummarizationResponse

logger = logging.getLogger(__name__)

class ThreatSummarizerEngine:
    def __init__(self):
        self.summarizer_pipeline = None

    def _get_pipeline(self):
        if not self.summarizer_pipeline:
            logger.info("Loading Flan-T5 pipeline into memory for summarization...")
            # We use flan-t5-base because it's good at following instructions
            # and is relatively lightweight compared to larger variants.
            self.summarizer_pipeline = pipeline("text2text-generation", model="google/flan-t5-base")
        return self.summarizer_pipeline

    def _generate(self, pipe, prompt: str, text: str, max_length: int) -> str:
        # Flan-t5 handles about 512 tokens natively well.
        # We slice text naively by characters to prevent massive token overruns.
        # 1 token ~ 4 chars on average.
        truncated_text = text[:1500] 
        full_prompt = f"{prompt}\n\n{truncated_text}"
        
        result = pipe(full_prompt, max_length=max_length, do_sample=False)
        return result[0]['generated_text']

    def summarize(self, request: SummarizationRequest) -> SummarizationResponse:
        pipe = self._get_pipeline()
        
        logger.info("Generating Short Summary...")
        short_summary = self._generate(pipe, "Briefly summarize the following threat report:", request.text, request.max_length)
        
        logger.info("Generating Executive Summary...")
        executive_summary = self._generate(pipe, "Write a high-level executive summary for business leaders regarding this threat:", request.text, request.max_length)
        
        logger.info("Generating Risk Summary...")
        risk_summary = self._generate(pipe, "Identify and summarize the core security risks and business impacts detailed in this text:", request.text, request.max_length)
        
        logger.info("Generating Key Findings...")
        key_findings = self._generate(pipe, "Extract the most important key findings and technical indicators from this report as a bulleted list:", request.text, request.max_length)
        
        logger.info("Generating Recommended Actions...")
        recommended_actions = self._generate(pipe, "List the recommended defensive actions and mitigations described in this text:", request.text, request.max_length)
        
        return SummarizationResponse(
            short_summary=short_summary,
            executive_summary=executive_summary,
            risk_summary=risk_summary,
            key_findings=key_findings,
            recommended_actions=recommended_actions
        )

threat_summarizer = ThreatSummarizerEngine()
