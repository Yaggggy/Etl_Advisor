from typing import Dict, Any, List
from app.schemas.agent_schema import ComparisonOutput, FactExtractionOutput, ToolSelectionOutput
from app.core.logger import logger

class ComparisonAgent:
    """Compare tools and rank them"""
    
    def __init__(self):
        pass
    
    def compare_tools(self,
                      tool_selection: ToolSelectionOutput,
                      facts_by_tool: Dict[str, FactExtractionOutput]) -> ComparisonOutput:
        """Compare tools and create comparison matrix"""
        logger.info("Comparison Agent: Starting comparison")
        
        # Get top 3 tools
        top_3 = [t['tool_name'] for t in tool_selection.candidate_tools[:3]]
        
        # Build comparison matrix
        comparison_matrix = {}
        match_scores = {}
        
        for tool_name in top_3:
            if tool_name not in facts_by_tool:
                logger.warning(f"No facts found for {tool_name}")
                continue
            
            facts = facts_by_tool[tool_name]
            comparison_matrix[tool_name] = facts.extracted_facts
            
            # Calculate match score (combine from tool_selection and extraction confidence)
            tool_score = next(
                (t['score'] for t in tool_selection.candidate_tools if t['tool_name'] == tool_name),
                0.5
            )
            extraction_conf = facts.extraction_confidence
            match_score = 0.6 * tool_score + 0.4 * extraction_conf
            match_scores[tool_name] = match_score
        
        # Generate comparison reasoning
        reasoning = self._generate_comparison_reasoning(
            top_3,
            comparison_matrix,
            match_scores,
            tool_selection
        )
        
        logger.info(f"Compared {len(top_3)} tools")
        
        return ComparisonOutput(
            top_3_tools=top_3,
            comparison_matrix=comparison_matrix,
            reasoning=reasoning,
            match_scores=match_scores
        )
    
    def _generate_comparison_reasoning(self,
                                      tools: List[str],
                                      matrix: Dict,
                                      scores: Dict,
                                      selection: ToolSelectionOutput) -> str:
        """Generate comparison reasoning text"""
        reasoning_parts = []
        
        reasoning_parts.append("### Recommendation Analysis\n")
        
        for i, tool_name in enumerate(tools, 1):
            score = scores.get(tool_name, 0)
            display_name = self._format_tool_name(tool_name)
            
            reasoning_parts.append(f"**#{i} - {display_name}** (Score: {score:.2f})")
            reasoning_parts.append(f"- Match Score: {score:.0%}")
            
            # Get tool facts
            if tool_name in matrix and matrix[tool_name]:
                facts = matrix[tool_name]
                reasoning_parts.append(f"- Key Facts: {', '.join(list(facts.keys())[:3])}")
            
            reasoning_parts.append("")
        
        reasoning_parts.append("\n### Comparison Summary\n")
        reasoning_parts.append(selection.scoring_explanation)
        
        return "\n".join(reasoning_parts)
    
    def _format_tool_name(self, tool_name: str) -> str:
        """Format tool name"""
        name_map = {
            "apache_airflow": "Apache Airflow",
            "aws_glue": "AWS Glue",
            "talend": "Talend",
            "fivetran": "Fivetran",
            "matillion": "Matillion",
            "informatica": "Informatica PowerCenter",
        }
        return name_map.get(tool_name, tool_name.title())
