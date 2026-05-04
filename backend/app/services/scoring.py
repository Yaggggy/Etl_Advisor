from typing import Dict, List
from app.core.logger import logger

class ScoringService:
    """Score ETL tools based on user requirements"""
    
    # Tool capability database (static for MVP)
    TOOL_CAPABILITIES = {
        "apache_airflow": {
            "batch": 0.95,
            "streaming": 0.60,
            "hybrid": 0.85,
            "realtime": 0.50,
            "cloud_friendly": 0.90,
            "ease_of_use": 0.70,
            "flexibility": 0.95,
            "cost": 0.95,  # Free/open-source
            "enterprise_ready": 0.95,
        },
        "aws_glue": {
            "batch": 0.92,
            "streaming": 0.75,
            "hybrid": 0.88,
            "realtime": 0.65,
            "cloud_friendly": 1.00,
            "ease_of_use": 0.75,
            "flexibility": 0.85,
            "cost": 0.60,  # Pay-per-use
            "enterprise_ready": 0.98,
        },
        "talend": {
            "batch": 0.90,
            "streaming": 0.70,
            "hybrid": 0.85,
            "realtime": 0.60,
            "cloud_friendly": 0.85,
            "ease_of_use": 0.80,
            "flexibility": 0.80,
            "cost": 0.40,  # Expensive
            "enterprise_ready": 0.95,
        },
        "fivetran": {
            "batch": 0.88,
            "streaming": 0.65,
            "hybrid": 0.80,
            "realtime": 0.55,
            "cloud_friendly": 0.95,
            "ease_of_use": 0.90,
            "flexibility": 0.70,
            "cost": 0.50,
            "enterprise_ready": 0.85,
        },
        "matillion": {
            "batch": 0.92,
            "streaming": 0.72,
            "hybrid": 0.87,
            "realtime": 0.62,
            "cloud_friendly": 0.98,
            "ease_of_use": 0.85,
            "flexibility": 0.75,
            "cost": 0.55,
            "enterprise_ready": 0.90,
        },
        "informatica": {
            "batch": 0.98,
            "streaming": 0.80,
            "hybrid": 0.95,
            "realtime": 0.75,
            "cloud_friendly": 0.80,
            "ease_of_use": 0.65,
            "flexibility": 0.90,
            "cost": 0.35,  # Very expensive
            "enterprise_ready": 0.98,
        },
    }
    
    def __init__(self):
        self.weights = self._get_default_weights()
    
    def _get_default_weights(self) -> Dict[str, float]:
        """Default weighting for factors"""
        return {
            "use_case": 0.25,
            "realtime": 0.15,
            "cloud_preference": 0.15,
            "scale": 0.15,
            "ease_of_use": 0.12,
            "budget": 0.10,
            "flexibility": 0.08,
        }
    
    def calculate_tool_scores(self, requirements: Dict) -> Dict[str, float]:
        """Calculate match scores for all tools"""
        scores = {}
        
        for tool_name in self.TOOL_CAPABILITIES.keys():
            score = self._score_tool(tool_name, requirements)
            scores[tool_name] = score
        
        return scores
    
    def _score_tool(self, tool_name: str, requirements: Dict) -> float:
        """Calculate score for single tool"""
        if tool_name not in self.TOOL_CAPABILITIES:
            return 0.0
        
        capabilities = self.TOOL_CAPABILITIES[tool_name]
        total_score = 0.0
        
        # Use case score
        use_case = requirements.get("use_case", "hybrid")
        use_case_score = capabilities.get(use_case, 0.7)
        total_score += use_case_score * self.weights["use_case"]
        
        # Realtime requirement
        if requirements.get("realtime_needed", False):
            realtime_score = capabilities.get("realtime", 0.5)
            total_score += realtime_score * self.weights["realtime"]
        else:
            # If not needed, less penalty
            total_score += 0.5 * self.weights["realtime"]
        
        # Cloud preference
        cloud_pref = requirements.get("cloud_preference", "hybrid")
        if cloud_pref == "cloud":
            cloud_score = capabilities.get("cloud_friendly", 0.7)
        elif cloud_pref == "on-premise":
            cloud_score = 1.0 - capabilities.get("cloud_friendly", 0.7)
        else:  # hybrid
            cloud_score = 0.8
        total_score += cloud_score * self.weights["cloud_preference"]
        
        # Scale (enterprise features)
        scale = requirements.get("scale", "mid-size")
        if scale == "enterprise":
            scale_score = capabilities.get("enterprise_ready", 0.8)
        else:
            scale_score = 0.8  # Most tools support mid-size
        total_score += scale_score * self.weights["scale"]
        
        # Ease vs flexibility
        ease_flex = requirements.get("ease_vs_flexibility", "balanced")
        if ease_flex == "ease":
            score = capabilities.get("ease_of_use", 0.7)
        elif ease_flex == "flexibility":
            score = capabilities.get("flexibility", 0.7)
        else:  # balanced
            score = 0.5 * capabilities.get("ease_of_use", 0.7) + \
                    0.5 * capabilities.get("flexibility", 0.7)
        total_score += score * self.weights["ease_of_use"]
        
        # Budget consideration
        budget = requirements.get("budget", "medium")
        cost_score = capabilities.get("cost", 0.5)
        if budget == "low":
            budget_score = cost_score  # Prefer cheap options
        elif budget == "high":
            budget_score = 0.8  # Cost not a factor
        else:  # medium
            budget_score = 0.5 + 0.5 * cost_score
        total_score += budget_score * self.weights["budget"]
        
        # Flexibility weight
        flex_score = capabilities.get("flexibility", 0.7)
        total_score += flex_score * self.weights["flexibility"]
        
        return min(total_score, 1.0)
    
    def get_top_tools(self, scores: Dict[str, float], top_n: int = 3) -> List[str]:
        """Get top N tools by score"""
        sorted_tools = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [tool for tool, score in sorted_tools[:top_n]]
    
    def get_scoring_explanation(self, requirements: Dict, scores: Dict[str, float]) -> str:
        """Generate explanation for scoring"""
        top_tool = max(scores, key=scores.get)
        top_score = scores[top_tool]
        
        explanation = f"""
Based on your requirements:
- Use case: {requirements.get('use_case', 'hybrid')}
- Scale: {requirements.get('scale', 'mid-size')}
- Budget: {requirements.get('budget', 'medium')}
- Cloud preference: {requirements.get('cloud_preference', 'hybrid')}
- Realtime needed: {requirements.get('realtime_needed', False)}
- Ease vs Flexibility: {requirements.get('ease_vs_flexibility', 'balanced')}

Top match: {top_tool.replace('_', ' ').title()} with score {top_score:.2f}

The scoring considers:
- Capability in your use case (25%)
- Real-time processing ability (15%)
- Cloud compatibility (15%)
- Enterprise readiness for your scale (15%)
- Ease of use vs flexibility preference (12%)
- Cost-effectiveness (10%)
- Overall flexibility (8%)
"""
        return explanation.strip()

# Singleton instance
_scoring_service = None

def get_scoring_service() -> ScoringService:
    """Get or create scoring service singleton"""
    global _scoring_service
    if _scoring_service is None:
        _scoring_service = ScoringService()
    return _scoring_service
