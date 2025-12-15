"""
CoCounsel Legal Research Agent - Main Orchestrator

This module orchestrates the complete legal research workflow with:
- Three-tier memory architecture
- Quality control with retry logic
- LangSmith tracing and monitoring
"""

import os
from typing import Optional, Dict, Any
from datetime import datetime
import json

from langsmith import traceable
from langchain_anthropic import ChatAnthropic
from langchain_core.runnables import RunnableConfig

from cocounsel.memory.session import SessionMemory
from cocounsel.memory.working import WorkingMemory
from cocounsel.memory.longterm import LongTermMemory
from cocounsel.agents.issue_spotter import IssueSpotterAgent
from cocounsel.agents.case_analysis import CaseAnalysisAgent
from cocounsel.agents.synthesis import SynthesisAgent
from cocounsel.agents.quality_control import QualityControlAgent
from cocounsel.agents.memorandum import MemorandumAgent
from cocounsel.search.vector_search import VectorSearch
from cocounsel.search.traditional_search import TraditionalSearch
from cocounsel.models.schemas import (
    ResearchQuery,
    ResearchResult,
    QualityReport,
    SessionState
)
from cocounsel.utils.quality import calculate_quality_score


class CoCounselAgent:
    """
    Main orchestrator for the CoCounsel legal research system.
    
    Coordinates all agents, memory systems, and search components
    to produce comprehensive legal research with quality control.
    """
    
    def __init__(
        self,
        max_retries: int = 2,
        quality_threshold: int = 75,
        langsmith_project: Optional[str] = None
    ):
        """
        Initialize the CoCounsel agent.
        
        Args:
            max_retries: Maximum number of quality control retries
            quality_threshold: Minimum quality score to pass (0-100)
            langsmith_project: LangSmith project name for tracing
        """
        self.max_retries = max_retries
        self.quality_threshold = quality_threshold
        
        # Configure LangSmith
        if langsmith_project:
            os.environ["LANGCHAIN_PROJECT"] = langsmith_project
        
        # Initialize memory systems
        self.long_term_memory = LongTermMemory()
        
        # Initialize agents
        self.issue_spotter = IssueSpotterAgent()
        self.case_analyzer = CaseAnalysisAgent()
        self.synthesizer = SynthesisAgent()
        self.quality_controller = QualityControlAgent()
        self.memo_writer = MemorandumAgent()
        
        # Initialize search components
        self.vector_search = VectorSearch()
        self.traditional_search = TraditionalSearch()
    
    @traceable(name="cocounsel_research")
    def research(
        self,
        query: str,
        jurisdiction: str = "federal",
        practice_area: str = "general",
        user_id: str = "anonymous",
        is_followup: bool = False,
        previous_session_id: Optional[str] = None,
        output_format: str = "memo"
    ) -> ResearchResult:
        """
        Perform comprehensive legal research.
        
        Args:
            query: Legal research question
            jurisdiction: Legal jurisdiction (federal, state name, etc.)
            practice_area: Area of law (contract, employment, etc.)
            user_id: User identifier for personalization
            is_followup: Whether this is a follow-up to previous research
            previous_session_id: ID of previous session if follow-up
            output_format: Output format (memo, brief, opinion_letter)
        
        Returns:
            ResearchResult with memorandum, analysis, and quality metrics
        """
        # Create research query object
        research_query = ResearchQuery(
            query=query,
            jurisdiction=jurisdiction,
            practice_area=practice_area,
            user_id=user_id,
            is_followup=is_followup,
            previous_session_id=previous_session_id,
            output_format=output_format
        )
        
        # Initialize session memory
        session_memory = SessionMemory(
            query=query,
            jurisdiction=jurisdiction,
            practice_area=practice_area,
            user_id=user_id,
            max_retries=self.max_retries
        )
        
        # Initialize working memory
        working_memory = WorkingMemory()
        
        # Load long-term memory
        longterm_context = self._load_longterm_memory(
            user_id=user_id,
            query=query,
            practice_area=practice_area,
            is_followup=is_followup,
            previous_session_id=previous_session_id
        )
        
        # Build unified memory
        unified_memory = {
            "session": session_memory.to_dict(),
            "working": working_memory.to_dict(),
            "longTerm": longterm_context
        }
        
        # Research loop with quality control and retry
        retry_count = 0
        quality_feedback = None
        
        while retry_count <= self.max_retries:
            try:
                # Run research pipeline
                result = self._run_research_pipeline(
                    query=research_query,
                    session_memory=session_memory,
                    working_memory=working_memory,
                    unified_memory=unified_memory,
                    quality_feedback=quality_feedback,
                    retry_count=retry_count
                )
                
                # Check quality
                quality_report = result["quality_report"]
                
                if quality_report.passes_threshold or retry_count >= self.max_retries:
                    # Quality passed or max retries reached
                    break
                else:
                    # Quality failed, prepare retry
                    retry_count += 1
                    quality_feedback = self._prepare_retry_feedback(quality_report)
                    
                    # Update session memory
                    session_memory.increment_retry(
                        error_msg=f"Quality score {quality_report.quality_score} below threshold {self.quality_threshold}",
                        quality_issues=quality_report.issues
                    )
                    
                    # Reset working memory with feedback
                    working_memory.reset_with_feedback(quality_feedback)
                    
            except Exception as e:
                # Handle errors
                session_memory.add_error(str(e))
                if retry_count >= self.max_retries:
                    raise
                retry_count += 1
                quality_feedback = f"Error occurred: {str(e)}"
        
        # Save to long-term memory
        self._save_to_longterm_memory(
            session_memory=session_memory,
            result=result
        )
        
        # Build final result
        return ResearchResult(
            session_id=session_memory.session_id,
            user_id=user_id,
            query=query,
            memorandum=result["memorandum"],
            synthesis=result["synthesis"],
            quality_report=result["quality_report"],
            citations=result["citations"],
            retry_count=retry_count,
            metadata={
                "duration": (datetime.now() - session_memory.start_time).total_seconds(),
                "cases_analyzed": result["total_cases_found"],
                "issues_identified": len(result["legal_issues"]),
                "jurisdiction": jurisdiction,
                "practice_area": practice_area
            }
        )
    
    @traceable(name="research_pipeline")
    def _run_research_pipeline(
        self,
        query: ResearchQuery,
        session_memory: SessionMemory,
        working_memory: WorkingMemory,
        unified_memory: Dict[str, Any],
        quality_feedback: Optional[str],
        retry_count: int
    ) -> Dict[str, Any]:
        """Run the complete research pipeline."""
        
        # Stage 1: Issue Spotting
        session_memory.advance_stage("issue_spotting")
        issue_result = self.issue_spotter.run(
            query=query.query,
            unified_memory=unified_memory,
            quality_feedback=quality_feedback,
            retry_count=retry_count
        )
        
        working_memory.add_decision(
            stage="issue_spotting",
            decision=f"Identified {len(issue_result.legal_issues)} issues",
            confidence=issue_result.confidence,
            reasoning=issue_result.reasoning
        )
        
        # Stage 2: Case Search (parallel)
        session_memory.advance_stage("case_search")
        
        vector_cases = self.vector_search.search(
            query=issue_result.search_terms[0] if issue_result.search_terms else query.query,
            jurisdiction=query.jurisdiction,
            limit=10
        )
        
        traditional_cases = self.traditional_search.search(
            query=query.query,
            jurisdiction=query.jurisdiction,
            limit=10
        )
        
        # Combine and deduplicate cases
        all_cases = self._merge_search_results(vector_cases, traditional_cases)
        
        # Stage 3: Case Analysis
        session_memory.advance_stage("case_analysis")
        case_analysis = self.case_analyzer.run(
            cases=all_cases,
            legal_issues=issue_result.legal_issues,
            working_memory=working_memory,
            quality_feedback=quality_feedback
        )
        
        working_memory.add_decision(
            stage="case_analysis",
            decision=f"Analyzed {len(case_analysis.relevant_cases)} relevant cases",
            confidence=case_analysis.confidence
        )
        
        # Stage 4: Synthesis
        session_memory.advance_stage("synthesis")
        synthesis = self.synthesizer.run(
            legal_issues=issue_result.legal_issues,
            case_analysis=case_analysis,
            working_memory=working_memory,
            preferences=unified_memory.get("longTerm", {}).get("preferences", {}),
            quality_feedback=quality_feedback
        )
        
        working_memory.add_decision(
            stage="synthesis",
            decision="Synthesis complete",
            confidence=float(synthesis.strength_assessment.confidence.strip('%')) / 100
        )
        
        # Stage 5: Quality Control
        session_memory.advance_stage("quality_control")
        quality_report = self.quality_controller.run(
            synthesis=synthesis,
            case_analysis=case_analysis,
            working_memory=working_memory,
            threshold=self.quality_threshold
        )
        
        # Stage 6: Memorandum Generation (if quality passes)
        memorandum = None
        if quality_report.passes_threshold or retry_count >= self.max_retries:
            session_memory.advance_stage("memorandum")
            memorandum = self.memo_writer.run(
                query=query.query,
                synthesis=synthesis,
                case_analysis=case_analysis,
                quality_report=quality_report,
                unified_memory=unified_memory,
                output_format=query.output_format
            )
        
        # Compile results
        return {
            "legal_issues": issue_result.legal_issues,
            "search_terms": issue_result.search_terms,
            "total_cases_found": len(all_cases),
            "case_analysis": case_analysis,
            "synthesis": synthesis,
            "quality_report": quality_report,
            "memorandum": memorandum,
            "citations": [case.citation for case in case_analysis.relevant_cases]
        }
    
    def _load_longterm_memory(
        self,
        user_id: str,
        query: str,
        practice_area: str,
        is_followup: bool,
        previous_session_id: Optional[str]
    ) -> Dict[str, Any]:
        """Load long-term memory from database."""
        return self.long_term_memory.load(
            user_id=user_id,
            query=query,
            practice_area=practice_area,
            is_followup=is_followup,
            previous_session_id=previous_session_id
        )
    
    def _save_to_longterm_memory(
        self,
        session_memory: SessionMemory,
        result: Dict[str, Any]
    ):
        """Save research session to long-term memory."""
        self.long_term_memory.save_session(
            session_memory=session_memory,
            analysis=result["synthesis"],
            memorandum=result.get("memorandum"),
            quality_score=result["quality_report"].quality_score,
            cases_cited=[case.citation for case in result["case_analysis"].relevant_cases]
        )
    
    def _merge_search_results(self, vector_cases, traditional_cases):
        """Merge and deduplicate search results."""
        seen_citations = set()
        merged = []
        
        for case in vector_cases + traditional_cases:
            if case.citation not in seen_citations:
                seen_citations.add(case.citation)
                merged.append(case)
        
        # Sort by relevance score
        merged.sort(key=lambda x: x.relevance_score, reverse=True)
        return merged
    
    def _prepare_retry_feedback(self, quality_report: QualityReport) -> str:
        """Prepare feedback message for retry."""
        feedback_parts = []
        
        if quality_report.issues:
            feedback_parts.append("Issues found:")
            feedback_parts.extend([f"- {issue}" for issue in quality_report.issues])
        
        if quality_report.recommendations:
            feedback_parts.append("\nRecommendations:")
            feedback_parts.extend([f"- {rec}" for rec in quality_report.recommendations])
        
        return "\n".join(feedback_parts)
