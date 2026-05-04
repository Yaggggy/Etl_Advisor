from typing import Dict, Any, List
from app.schemas.agent_schema import FormattedOutput, ComparisonOutput, DocumentRetrievalOutput
from app.schemas.response import ToolComparisonCell, ToolComparison
from app.core.logger import logger

class OutputFormatterAgent:
    """Format comparison output for frontend display"""
    
    def __init__(self):
        self.retrieval_output = None
    
    def format_output(self,
                      comparison_output: ComparisonOutput,
                      retrieval_output: DocumentRetrievalOutput) -> Dict[str, ToolComparison]:
        """Format final output with hyperlinks"""
        logger.info("Output Formatter Agent: Formatting output")
        
        self.retrieval_output = retrieval_output
        formatted_tools = []
        
        for i, tool_name in enumerate(comparison_output.top_3_tools, 1):
            facts = comparison_output.comparison_matrix.get(tool_name, {})
            match_score = comparison_output.match_scores.get(tool_name, 0.5)
            
            # Create comparison cells with hyperlinks
            comparison_data = {}
            for feature, value in facts.items():
                source_url = self._find_source_url(tool_name, feature)
                comparison_data[feature] = ToolComparisonCell(
                    value=str(value),
                    source_url=source_url,
                    confidence_score=min(0.9, 0.85 + (match_score * 0.1))
                )
            
            # Create tool comparison
            tool_comparison = ToolComparison(
                tool_name=self._format_tool_name(tool_name),
                rank=i,
                match_score=match_score,
                comparison_data=comparison_data
            )
            formatted_tools.append(tool_comparison)
        
        logger.info(f"Formatted {len(formatted_tools)} tools for output")
        return formatted_tools
    
    def _find_source_url(self, tool_name: str, feature: str) -> str:
        """Find source URL for feature"""
        if not self.retrieval_output:
            return f"https://{tool_name}.example.com/docs"
        
        # Search for chunk related to this tool and feature
        for chunk in self.retrieval_output.relevant_chunks:
            if chunk['tool_name'] == tool_name:
                # Check if feature mentioned in chunk
                if feature.lower() in chunk['text'].lower():
                    return chunk['url']
        
        # Default fallback
        return f"https://{tool_name}.example.com/docs"
    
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
