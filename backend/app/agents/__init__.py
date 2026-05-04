"""Multi-agent system orchestration"""
from app.schemas.request import ETLQueryRequest
from app.schemas.response import ETLQueryResponse, ToolComparison
from app.agents.requirement_analyzer import RequirementAnalyzerAgent
from app.agents.tool_selector import ToolSelectionAgent
from app.agents.retrieval import DocumentRetrievalAgent
from app.agents.extraction_agent import FactExtractionAgent
from app.agents.comparison_agent import ComparisonAgent
from app.agents.formatter import OutputFormatterAgent
from app.core.logger import logger
import time

class AgentOrchestrator:
    """Orchestrate multi-agent system"""
    
    def __init__(self):
        self.requirement_analyzer = RequirementAnalyzerAgent()
        self.tool_selector = ToolSelectionAgent()
        self.retrieval_agent = DocumentRetrievalAgent()
        self.extraction_agent = FactExtractionAgent()
        self.comparison_agent = ComparisonAgent()
        self.formatter_agent = OutputFormatterAgent()
        self.execution_trace = []
    
    async def query(self, request: ETLQueryRequest) -> ETLQueryResponse:
        """Run full query pipeline through agent chain"""
        start_time = time.time()
        self.execution_trace = []
        
        try:
            # Step 1: Analyze requirements
            logger.info("=== STEP 1: Requirement Analysis ===")
            analyzer_output = self.requirement_analyzer.analyze(request)
            self.execution_trace.append({
                "agent": "RequirementAnalyzer",
                "status": "success",
                "keywords_extracted": len(analyzer_output.keywords)
            })
            
            # Step 2: Select tools
            logger.info("=== STEP 2: Tool Selection ===")
            tool_selection = self.tool_selector.select_tools(analyzer_output)
            self.execution_trace.append({
                "agent": "ToolSelector",
                "status": "success",
                "candidates": len(tool_selection.candidate_tools)
            })
            
            # Step 3: Retrieve documents
            logger.info("=== STEP 3: Document Retrieval ===")
            retrieval_output = self.retrieval_agent.retrieve_documents(
                analyzer_output.keywords,
                tool_selection.candidate_tools
            )
            self.execution_trace.append({
                "agent": "DocumentRetrieval",
                "status": "success",
                "documents_retrieved": retrieval_output.total_chunks_retrieved,
                "retrieval_confidence": retrieval_output.retrieval_confidence
            })
            
            # Step 4: Extract facts
            logger.info("=== STEP 4: Fact Extraction ===")
            facts_by_tool = self.extraction_agent.extract_facts(
                retrieval_output,
                tool_selection.candidate_tools
            )
            self.execution_trace.append({
                "agent": "FactExtraction",
                "status": "success",
                "tools_with_facts": len(facts_by_tool)
            })
            
            # Step 5: Compare tools
            logger.info("=== STEP 5: Comparison ===")
            comparison_output = self.comparison_agent.compare_tools(
                tool_selection,
                facts_by_tool
            )
            self.execution_trace.append({
                "agent": "Comparison",
                "status": "success",
                "top_3_selected": len(comparison_output.top_3_tools)
            })
            
            # Step 6: Format output
            logger.info("=== STEP 6: Output Formatting ===")
            formatted_tools = self.formatter_agent.format_output(
                comparison_output,
                retrieval_output
            )
            self.execution_trace.append({
                "agent": "OutputFormatter",
                "status": "success",
                "tools_formatted": len(formatted_tools)
            })
            
            # Calculate execution time
            execution_time_ms = (time.time() - start_time) * 1000
            
            # Calculate overall confidence
            overall_confidence = min(1.0, (
                0.2 * 1.0 +  # Requirement analysis always successful
                0.2 * 1.0 +  # Tool selection always successful
                0.2 * retrieval_output.retrieval_confidence +
                0.2 * (sum(f.extraction_confidence for f in facts_by_tool.values()) / len(facts_by_tool) if facts_by_tool else 0.5) +
                0.2 * (sum(comparison_output.match_scores.values()) / len(comparison_output.match_scores) if comparison_output.match_scores else 0.5)
            ))
            
            logger.info(f"✓ Query completed in {execution_time_ms:.0f}ms with confidence {overall_confidence:.2f}")
            
            return ETLQueryResponse(
                status="success",
                top_3_tools=formatted_tools,
                reasoning=comparison_output.reasoning,
                overall_confidence=overall_confidence,
                execution_time_ms=execution_time_ms
            )
        
        except Exception as e:
            logger.error(f"Error in agent chain: {e}", exc_info=True)
            self.execution_trace.append({
                "agent": "Pipeline",
                "status": "error",
                "error": str(e)
            })
            
            execution_time_ms = (time.time() - start_time) * 1000
            
            return ETLQueryResponse(
                status="error",
                top_3_tools=[],
                reasoning=f"Error processing query: {str(e)}",
                overall_confidence=0.0,
                execution_time_ms=execution_time_ms
            )

# Singleton
_orchestrator = None

def get_orchestrator() -> AgentOrchestrator:
    """Get or create orchestrator"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator
