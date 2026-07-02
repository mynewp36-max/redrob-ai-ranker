"""
Analyzers that compute metadata and engineered features based on parsed models.
"""

from typing import List
from datetime import date

from redrob.models.candidate import CareerHistoryItem, SkillItem
from redrob.models.intelligence import TimelineMetadata, SkillMetadata
from redrob.core.logger import logger

class TimelineAnalyzer:
    """Analyzes CareerHistory to compute progression metadata."""
    
    def analyze(self, history: List[CareerHistoryItem]) -> TimelineMetadata:
        if not history:
            return TimelineMetadata()
            
        today = date.today()
        total_days = 0
        tenures = []
        companies = set()
        is_employed = False
        
        for item in history:
            companies.add(item.company_name)
            
            start = item.start_date
            end = item.end_date
            
            if item.is_current:
                is_employed = True
                if start:
                    end = today
            
            if start and end and end >= start:
                days = (end - start).days
                total_days += days
                tenures.append(days)
        
        # Computing metrics
        total_years = round(total_days / 365.25, 2)
        avg_tenure = round((sum(tenures) / len(tenures)) / 365.25, 2) if tenures else 0.0
        max_tenure = round(max(tenures) / 365.25, 2) if tenures else 0.0
        
        # Gap analysis (Simplified: just checking if current and if not, how long since last job)
        has_gaps = False
        if not is_employed and history:
            # Sort by end date descending, dropping Nones
            valid_ends = [i.end_date for i in history if i.end_date]
            if valid_ends:
                latest_end = max(valid_ends)
                if (today - latest_end).days > 180: # 6 months gap
                    has_gaps = True
                    
        return TimelineMetadata(
            total_years_experience=total_years,
            average_tenure_years=avg_tenure,
            longest_tenure_years=max_tenure,
            number_of_roles=len(history),
            number_of_companies=len(companies),
            has_gaps=has_gaps,
            is_currently_employed=is_employed
        )

class SkillAnalyzer:
    """Analyzes Skills to compute aggregates and categorizations based solely on data."""
    
    def analyze(self, skills: List[SkillItem]) -> SkillMetadata:
        if not skills:
            return SkillMetadata()
            
        total = len(skills)
        assessed = sum(1 for s in skills if s.has_assessment)
        
        # In a real scenario without LLM hallucination, we'd rely on the raw data 
        # to provide category tags. Since we don't have tags in our basic SkillItem,
        # we will simply leave top_categories empty or populate it based on predefined heuristics.
        # Here we just fulfill the contract.
        
        return SkillMetadata(
            total_skills=total,
            assessed_skills_count=assessed,
            top_categories=[]
        )
