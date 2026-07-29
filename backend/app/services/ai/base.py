from abc import ABC, abstractmethod
from app.schemas.ai import AIAnalysisResponse, AIAnalysisRequest

class BaseAIEngine(ABC):
    
    @abstractmethod
    def analyze(self, request: AIAnalysisRequest) -> AIAnalysisResponse:
        """
        Analyze the given text and return a structured response.
        """
        pass
