from typing import Dict, Any, List
import google.generativeai as genai
import json
from app.schemas.agent_schema import FactExtractionOutput, DocumentRetrievalOutput
from app.core.logger import logger
from app.core.config import settings

class FactExtractionAgent:
    """Extract structured facts from documents using LLM"""
    
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = settings.gemini_model
        
        self.feature_categories = [
            "Deployment",
            "Pricing",
            "Learning Curve",
            "Scalability",
            "Real-time Processing",
            "Data Connectors",
            "Cloud Support",
            "On-premise Support",
            "Community Support",
            "Enterprise Features",
        ]
    
    def extract_facts(self,
                      retrieval_output: DocumentRetrievalOutput,
                      candidate_tools: List[Dict]) -> Dict[str, FactExtractionOutput]:
        """Extract facts for each tool"""
        logger.info("Fact Extraction Agent: Starting extraction")
        
        results = {}
        
        # Group chunks by tool
        chunks_by_tool = {}
        for chunk in retrieval_output.relevant_chunks:
            tool_name = chunk['tool_name']
            if tool_name not in chunks_by_tool:
                chunks_by_tool[tool_name] = []
            chunks_by_tool[tool_name].append(chunk)
        
        # Extract facts for each tool
        for tool in candidate_tools:
            tool_name = tool['tool_name']
            chunks = chunks_by_tool.get(tool_name, [])
            
            if not chunks:
                logger.warning(f"No chunks found for {tool_name}")
                continue
            
            # Combine chunks into context
            context = "\n".join([f"[{c['url']}]\n{c['text']}" for c in chunks])
            
            # Extract facts
            facts_output = self._extract_facts_with_llm(tool_name, context)
            results[tool_name] = facts_output
        
        logger.info(f"Extracted facts for {len(results)} tools")
        return results
    
    def _extract_facts_with_llm(self, tool_name: str, context: str) -> FactExtractionOutput:
        """Use LLM to extract facts from context"""
        try:
            prompt = f"""
Based on the following documentation excerpts about {tool_name}, extract key facts in JSON format.

Extract ONLY facts that are explicitly mentioned in the documentation. DO NOT make up any information.

Categories to extract (if information is available):
- Deployment: How it can be deployed
- Pricing: Cost information
- Learning Curve: Ease of learning
- Scalability: Can it handle scale
- Real-time Processing: Does it support real-time
- Data Connectors: What data sources it connects to
- Cloud Support: Cloud compatibility
- On-premise Support: Self-hosted capabilities
- Community Support: Community size/resources
- Enterprise Features: Enterprise-level features

Documentation context:
{context}

Return ONLY valid JSON with this structure:
{{
    "tool_name": "{tool_name}",
    "facts": {{
        "category_name": "fact_value",
        ...
    }},
    "source_urls": {{
        "fact_name": "url_where_found",
        ...
    }},
    "confidence": 0.85
}}

If a category has no information in the documentation, exclude it from the JSON.
"""
            
            model = genai.GenerativeModel(self.model)
            response = model.generate_content(prompt)
            
            # Parse response
            try:
                # Extract JSON from response
                response_text = response.text
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                
                if json_start >= 0 and json_end > json_start:
                    json_str = response_text[json_start:json_end]
                    extracted = json.loads(json_str)
                else:
                    raise ValueError("No JSON found in response")
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse LLM response: {e}")
                extracted = {
                    "tool_name": tool_name,
                    "facts": {"error": "Failed to extract facts"},
                    "source_urls": {},
                    "confidence": 0.0
                }
            
            # Extract source URLs from context
            source_urls = {}
            for fact in extracted.get("facts", {}):
                source_urls[fact] = self._find_source_url(fact, extracted.get("source_urls", {}))
            
            return FactExtractionOutput(
                tool_name=tool_name,
                extracted_facts=extracted.get("facts", {}),
                source_references=source_urls,
                extraction_confidence=extracted.get("confidence", 0.8)
            )
        
        except Exception as e:
            logger.error(f"Error extracting facts for {tool_name}: {e}")
            return FactExtractionOutput(
                tool_name=tool_name,
                extracted_facts={"error": str(e)},
                source_references={},
                extraction_confidence=0.0
            )
    
    def _find_source_url(self, fact: str, source_urls: Dict) -> str:
        """Find source URL for fact"""
        return source_urls.get(fact, "https://documentation.example.com")
