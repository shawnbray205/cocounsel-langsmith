"""
Pydantic models for type safety and validation.
"""

from typing import List, Optional, Dict, Any, Literal
from datetime import datetime
from pydantic import BaseModel, Field


class ResearchQuery(BaseModel):
    """Input query for legal research."""
    query: str = Field(..., description="Legal research question")
    jurisdiction: str = Field(default="federal", description="Legal jurisdiction")
    practice_area: str = Field(default="general", description="Area of law")
    user_id: str = Field(..., description="User identifier")
    is_followup: bool = Field(default=False, description="Is this a follow-up query")
    previous_session_id: Optional[str] = Field(None, description="Previous session ID if follow-up")
    output_format: Literal["memo", "brief", "opinion_letter"] = Field(default="memo")


class LegalIssue(BaseModel):
    """Identified legal issue."""
    issue: str = Field(..., description="Description of legal issue")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score")


class IssueSpotterResult(BaseModel):
    """Result from issue spotter agent."""
    legal_issues: List[str] = Field(..., description="Identified legal issues")
    search_terms: List[str] = Field(..., description="Recommended search terms")
    complexity: Literal["low", "medium", "high"] = Field(..., description="Query complexity")
    reasoning: str = Field(..., description="Reasoning for analysis")
    confidence: float = Field(..., ge=0, le=1, description="Overall confidence")


class CaseResult(BaseModel):
    """Individual case from search."""
    citation: str = Field(..., description="Case citation")
    holding: str = Field(..., description="Key holding")
    relevance_score: float = Field(..., ge=0, le=100, description="Relevance score")
    key_facts: Optional[str] = Field(None, description="Key facts")
    search_type: Literal["semantic", "traditional"] = Field(..., description="Search method")


class CaseAnalysisResult(BaseModel):
    """Result from case analysis agent."""
    relevant_cases: List[CaseResult] = Field(..., description="Analyzed cases")
    summary: str = Field(..., description="Summary of case analysis")
    confidence: float = Field(..., ge=0, le=1, description="Analysis confidence")


class KeyPrecedent(BaseModel):
    """Key precedent in legal analysis."""
    citation: str = Field(..., description="Case citation")
    holding: str = Field(..., description="Legal holding")
    application: str = Field(..., description="Application to current query")


class LegalAnalysis(BaseModel):
    """Comprehensive legal analysis."""
    key_precedents: List[KeyPrecedent] = Field(..., description="Key precedents")
    legal_standards: List[str] = Field(..., description="Applicable legal standards")
    jurisdictional_notes: str = Field(..., description="Jurisdiction-specific notes")


class StrengthAssessment(BaseModel):
    """Assessment of legal position strength."""
    overall: Literal["strong", "moderate", "weak"] = Field(..., description="Overall strength")
    confidence: str = Field(..., description="Confidence percentage")
    reasoning: str = Field(..., description="Reasoning for assessment")


class QualityMetrics(BaseModel):
    """Quality metrics for analysis."""
    precedent_count: int = Field(..., description="Number of precedents cited")
    authority_level: Literal["binding", "persuasive", "mixed"] = Field(..., description="Authority level")
    analysis_depth: Literal["comprehensive", "adequate", "shallow"] = Field(..., description="Analysis depth")


class SynthesisResult(BaseModel):
    """Result from synthesis agent."""
    executive_summary: str = Field(..., description="Executive summary")
    legal_analysis: LegalAnalysis = Field(..., description="Detailed legal analysis")
    strength_assessment: StrengthAssessment = Field(..., description="Strength assessment")
    citations: List[str] = Field(..., description="All citations")
    quality_metrics: QualityMetrics = Field(..., description="Quality metrics")


class QualityReport(BaseModel):
    """Quality control report."""
    quality_score: int = Field(..., ge=0, le=100, description="Overall quality score")
    metrics: Dict[str, Any] = Field(..., description="Detailed quality metrics")
    passes_threshold: bool = Field(..., description="Meets quality threshold")
    issues: List[str] = Field(default_factory=list, description="Quality issues found")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    needs_expert_review: bool = Field(default=False, description="Requires expert review")
    reasoning: str = Field(..., description="Reasoning for quality assessment")


class ResearchResult(BaseModel):
    """Complete research result."""
    session_id: str = Field(..., description="Session identifier")
    user_id: str = Field(..., description="User identifier")
    query: str = Field(..., description="Original query")
    memorandum: Optional[str] = Field(None, description="Generated memorandum")
    synthesis: SynthesisResult = Field(..., description="Legal synthesis")
    quality_report: QualityReport = Field(..., description="Quality metrics")
    citations: List[str] = Field(..., description="All case citations")
    retry_count: int = Field(default=0, description="Number of retries")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    completed_at: datetime = Field(default_factory=datetime.now, description="Completion timestamp")


class SessionState(BaseModel):
    """Session state tracking."""
    current_stage: str = Field(..., description="Current pipeline stage")
    stages_completed: List[str] = Field(default_factory=list, description="Completed stages")
    errors: List[str] = Field(default_factory=list, description="Errors encountered")
    retry_count: int = Field(default=0, description="Current retry count")
    max_retries: int = Field(default=2, description="Maximum retries allowed")


class DecisionTrailEntry(BaseModel):
    """Entry in decision trail for explainability."""
    stage: str = Field(..., description="Pipeline stage")
    timestamp: datetime = Field(default_factory=datetime.now, description="Decision timestamp")
    decision: str = Field(..., description="Decision made")
    confidence: float = Field(..., ge=0, le=1, description="Confidence in decision")
    reasoning: Optional[str] = Field(None, description="Reasoning for decision")


class WorkingMemoryState(BaseModel):
    """Working memory state."""
    reasoning: Dict[str, Any] = Field(default_factory=dict, description="Current reasoning state")
    intermediate_results: Dict[str, Any] = Field(default_factory=dict, description="Intermediate results")
    decision_trail: List[DecisionTrailEntry] = Field(default_factory=list, description="Decision trail")
    coordination: Dict[str, Any] = Field(default_factory=dict, description="Agent coordination info")


class UserPreferences(BaseModel):
    """User preferences from long-term memory."""
    preferred_jurisdictions: List[str] = Field(default_factory=list)
    practice_areas: List[str] = Field(default_factory=list)
    citation_style: Literal["bluebook", "alwd", "chicago"] = Field(default="bluebook")
    detail_level: Literal["comprehensive", "moderate", "brief"] = Field(default="comprehensive")


class ResearchPattern(BaseModel):
    """Learned research pattern."""
    query_pattern: str = Field(..., description="Query pattern")
    successful_search_terms: List[str] = Field(..., description="Effective search terms")
    average_quality_score: float = Field(..., description="Average quality score")
    usage_count: int = Field(..., description="Times used")


class ExpertLesson(BaseModel):
    """Expert feedback lesson."""
    query_type: str = Field(..., description="Type of query")
    lesson_learned: str = Field(..., description="Lesson from expert")
    importance_weight: float = Field(..., ge=0, le=1, description="Importance weight")
    examples: List[str] = Field(default_factory=list, description="Example applications")
