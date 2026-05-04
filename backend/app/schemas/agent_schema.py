from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class PriorityFactor(BaseModel):
    """Priority factor with name and weight"""
    name: str = Field(..., description="Factor name")
    weight: float = Field(..., ge=0.0, le=1.0, description="Factor weight")


class RequirementAnalyzerOutput(BaseModel):
    """Output from Requirement Analyzer Agent"""
    parsed_requirements: Dict[str, Any] = Field(..., description="Structured user requirements")
    priority_factors: List[PriorityFactor] = Field(
        ...,
        description="Priority factors with weights"
    )
    keywords: List[str] = Field(..., description="Extracted keywords for retrieval")
    additional_notes: Optional[str] = Field(default=None)


class ToolSelectionOutput(BaseModel):
    """Output from Tool Selection Agent"""
    candidate_tools: List[Dict[str, Any]] = Field(
        ...,
        description="Candidate tools with initial scores"
    )
    scoring_explanation: str = Field(..., description="How tools were scored")


class DocumentRetrievalOutput(BaseModel):
    """Output from Documentation Retrieval Agent"""
    relevant_chunks: List[Dict[str, Any]] = Field(
        ...,
        description="Retrieved document chunks with metadata"
    )
    retrieval_confidence: float = Field(..., ge=0.0, le=1.0)
    total_chunks_retrieved: int = Field(...)


class FactExtractionOutput(BaseModel):
    """Output from Fact Extraction Agent"""
    tool_name: str = Field(..., description="ETL tool name")
    extracted_facts: Dict[str, Any] = Field(
        ...,
        description="Extracted features as JSON"
    )
    source_references: Dict[str, str] = Field(
        ...,
        description="Feature -> Source URL mapping"
    )
    extraction_confidence: float = Field(..., ge=0.0, le=1.0)


class ComparisonOutput(BaseModel):
    """Output from Comparison Agent"""
    top_3_tools: List[str] = Field(..., description="Ranked tool names")
    comparison_matrix: Dict[str, Dict[str, Any]] = Field(
        ...,
        description="Tool -> Feature -> Value mapping"
    )
    reasoning: str = Field(..., description="Comparison reasoning")
    match_scores: Dict[str, float] = Field(..., description="Tool -> Match score mapping")


class FormattedOutput(BaseModel):
    """Output from Output Formatter Agent"""
    comparison_table: Dict[str, Any] = Field(..., description="Formatted comparison table")
    hyperlinks: Dict[str, str] = Field(..., description="Feature -> Source URL mapping")
    visualization_data: Dict[str, Any] = Field(..., description="Data for frontend visualization")
    summary: str = Field(..., description="Executive summary")


class AgentChainInput(BaseModel):
    """Input to agent chain"""
    user_requirements: Dict[str, Any] = Field(...)
    context: Optional[Dict[str, Any]] = Field(default=None)


class AgentChainOutput(BaseModel):
    """Final output from complete agent chain"""
    status: str = Field(default="success")
    top_3_tools: List[Dict[str, Any]] = Field(...)
    comparison_table: Dict[str, Any] = Field(...)
    reasoning: str = Field(...)
    overall_confidence: float = Field(..., ge=0.0, le=1.0)
    execution_trace: List[Dict[str, Any]] = Field(
        default=[],
        description="Trace of agent executions for debugging"
    )
