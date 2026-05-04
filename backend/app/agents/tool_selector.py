from typing import Dict, Any, List
from app.schemas.agent_schema import ToolSelectionOutput, RequirementAnalyzerOutput
from app.services.scoring import get_scoring_service
from app.core.logger import logger

class ToolSelectionAgent:
    """Select most relevant ETL tools based on scoring"""
    
    def __init__(self):
        self.scoring_service = get_scoring_service()
        self.min_candidates = 5  # Minimum candidate tools
    
    def select_tools(self, analyzer_output: RequirementAnalyzerOutput) -> ToolSelectionOutput:
        """Select candidate tools"""
        logger.info("Tool Selection Agent: Starting tool selection")
        
        requirements = analyzer_output.parsed_requirements
        
        # Calculate scores for all tools
        scores = self.scoring_service.calculate_tool_scores(requirements)
        
        # Get explanation
        explanation = self.scoring_service.get_scoring_explanation(requirements, scores)
        
        # Create candidate list
        candidate_tools = []
        for tool_name, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
            candidate_tools.append({
                "tool_name": tool_name,
                "score": score,
                "display_name": self._format_tool_name(tool_name),
                "rank": len(candidate_tools) + 1
            })
        
        logger.info(f"Selected {len(candidate_tools)} candidate tools")
        logger.info(f"Top 3: {', '.join([t['tool_name'] for t in candidate_tools[:3]])}")
        
        return ToolSelectionOutput(
            candidate_tools=candidate_tools,
            scoring_explanation=explanation
        )
    
    def _format_tool_name(self, tool_name: str) -> str:
        """Format tool name for display"""
        name_map = {
            "apache_airflow": "Apache Airflow",
            "aws_glue": "AWS Glue",
            "talend": "Talend",
            "fivetran": "Fivetran",
            "matillion": "Matillion",
            "informatica": "Informatica PowerCenter",
        }
        return name_map.get(tool_name, tool_name.title())
