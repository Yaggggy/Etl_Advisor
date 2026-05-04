from typing import Dict, Any, List
from app.schemas.request import ETLQueryRequest
from app.schemas.agent_schema import RequirementAnalyzerOutput
from app.core.logger import logger
import google.generativeai as genai
from app.core.config import settings
import json

class RequirementAnalyzerAgent:
    """Parse and analyze user requirements"""
    
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = settings.gemini_model
    
    def analyze(self, request: ETLQueryRequest) -> RequirementAnalyzerOutput:
        """Analyze user requirements"""
        logger.info("Requirement Analyzer Agent: Starting analysis")
        
        # Convert request to dict
        requirements_dict = {
            "use_case": request.use_case,
            "scale": request.scale,
            "budget": request.budget,
            "cloud_preference": request.cloud_preference,
            "realtime_needed": request.realtime_needed,
            "ease_vs_flexibility": request.ease_vs_flexibility,
            "additional_requirements": request.additional_requirements or ""
        }
        
        # Generate priority factors using LLM
        priority_factors = self._extract_priority_factors(requirements_dict)
        
        # Extract keywords for document retrieval
        keywords = self._extract_keywords(requirements_dict)
        
        logger.info(f"Extracted {len(keywords)} keywords and {len(priority_factors)} priority factors")
        
        return RequirementAnalyzerOutput(
            parsed_requirements=requirements_dict,
            priority_factors=priority_factors,
            keywords=keywords,
            additional_notes=f"Analyzed requirements for {request.use_case} use case at {request.scale} scale"
        )
    
    def _extract_priority_factors(self, requirements: Dict) -> List[Dict[str, float]]:
        """Extract and weight priority factors"""
        factors = [
            {"name": "use_case_match", "weight": 0.25},
            {"name": "scalability", "weight": 0.20},
            {"name": "realtime_capability", "weight": 0.15 if requirements.get("realtime_needed") else 0.05},
            {"name": "cost_effectiveness", "weight": 0.20 if requirements.get("budget") == "low" else 0.10},
            {"name": "ease_of_use", "weight": 0.15 if requirements.get("ease_vs_flexibility") == "ease" else 0.08},
            {"name": "flexibility", "weight": 0.15 if requirements.get("ease_vs_flexibility") == "flexibility" else 0.08},
            {"name": "cloud_compatibility", "weight": 0.15 if requirements.get("cloud_preference") != "on-premise" else 0.05},
        ]
        
        # Normalize weights
        total_weight = sum(f["weight"] for f in factors)
        for f in factors:
            f["weight"] = f["weight"] / total_weight
        
        return factors
    
    def _extract_keywords(self, requirements: Dict) -> List[str]:
        """Extract keywords for document retrieval"""
        keywords = []
        
        # Use case keywords
        use_case_keywords = {
            "batch": ["batch processing", "scheduled jobs", "data warehouse", "ETL"],
            "streaming": ["real-time", "streaming data", "continuous processing", "Kafka", "Flink"],
            "hybrid": ["batch and streaming", "flexible", "data pipeline"],
        }
        keywords.extend(use_case_keywords.get(requirements["use_case"], []))
        
        # Scale keywords
        if requirements["scale"] == "enterprise":
            keywords.extend(["enterprise", "scalability", "high availability", "fault tolerance"])
        elif requirements["scale"] == "mid-size":
            keywords.extend(["mid-scale", "moderate performance", "cost-effective"])
        else:
            keywords.extend(["lightweight", "easy setup", "startup"])
        
        # Realtime keywords
        if requirements.get("realtime_needed"):
            keywords.extend(["real-time processing", "low latency", "streaming"])
        
        # Cloud keywords
        if requirements["cloud_preference"] != "on-premise":
            keywords.extend(["cloud-native", "managed service", "SaaS"])
        else:
            keywords.extend(["on-premise", "self-hosted", "on-prem"])
        
        # Ease/Flexibility
        if requirements["ease_vs_flexibility"] == "ease":
            keywords.extend(["user-friendly", "easy to learn", "GUI", "no-code"])
        elif requirements["ease_vs_flexibility"] == "flexibility":
            keywords.extend(["flexible", "customizable", "programmable", "API"])
        
        # Add tool-related keywords
        keywords.extend(["ETL tools", "data integration", "pipeline", "connector"])
        
        # Add additional requirements if provided
        if requirements.get("additional_requirements"):
            additional = requirements["additional_requirements"].lower()
            keywords.extend(additional.split())
        
        # Remove duplicates and convert to lowercase
        keywords = list(set(k.lower() for k in keywords))
        
        logger.info(f"Extracted keywords: {keywords}")
        return keywords
