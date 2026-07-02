"""
Modular parsers to convert raw candidate JSON into strongly-typed domain models.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, date
from pydantic import ValidationError

from redrob.core.logger import logger
from redrob.models.candidate import (
    Profile,
    CareerHistoryItem,
    EducationItem,
    SkillItem,
    CertificationItem,
    LanguageItem,
    BehavioralSignals,
    AvailabilitySignals,
    ReliabilitySignals,
    EngagementSignals,
)

def _parse_date(date_str: Optional[str]) -> Optional[date]:
    """Helper to parse common date formats softly."""
    if not date_str:
        return None
    try:
        # Assuming format YYYY-MM-DD or YYYY-MM
        if len(date_str) == 7:
            date_str += "-01"
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        logger.debug(f"Could not parse date string: {date_str}")
        return None

class ProfileParser:
    def parse(self, raw: Dict[str, Any]) -> Profile:
        """Parses core biographical info."""
        # Fallback to empty string for required id if missing, though it shouldn't be
        cand_id = raw.get("id") or raw.get("candidate_id") or "UNKNOWN"
        return Profile(
            candidate_id=str(cand_id),
            first_name=raw.get("first_name"),
            last_name=raw.get("last_name"),
            email=raw.get("email"),
            location=raw.get("location"),
            summary=raw.get("summary")
        )

class CareerParser:
    def parse(self, raw_list: List[Dict[str, Any]]) -> List[CareerHistoryItem]:
        """Parses career history entries softly."""
        history = []
        for item in raw_list:
            if not isinstance(item, dict):
                continue
            try:
                company = item.get("company_name") or item.get("company") or "Unknown Company"
                title = item.get("title") or "Unknown Title"
                history.append(CareerHistoryItem(
                    company_name=company,
                    title=title,
                    start_date=_parse_date(item.get("start_date")),
                    end_date=_parse_date(item.get("end_date")),
                    is_current=bool(item.get("is_current")),
                    description=item.get("description")
                ))
            except Exception as e:
                logger.warning(f"Failed to parse career item: {e}")
        return history

class EducationParser:
    def parse(self, raw_list: List[Dict[str, Any]]) -> List[EducationItem]:
        """Parses education entries softly."""
        education = []
        for item in raw_list:
            if not isinstance(item, dict):
                continue
            try:
                inst = item.get("institution") or item.get("school") or "Unknown Institution"
                education.append(EducationItem(
                    institution=inst,
                    degree=item.get("degree"),
                    field_of_study=item.get("field_of_study"),
                    start_date=_parse_date(item.get("start_date")),
                    end_date=_parse_date(item.get("end_date"))
                ))
            except Exception as e:
                logger.warning(f"Failed to parse education item: {e}")
        return education

class SkillParser:
    def parse(self, raw_list: List[Any]) -> List[SkillItem]:
        """Parses skills, handling both list of strings and list of dicts."""
        skills = []
        for item in raw_list:
            if isinstance(item, str):
                skills.append(SkillItem(name=item))
            elif isinstance(item, dict):
                name = item.get("name")
                if name:
                    skills.append(SkillItem(
                        name=str(name),
                        years_experience=self._to_float(item.get("years_experience")),
                        proficiency_level=item.get("proficiency_level"),
                        has_assessment=bool(item.get("has_assessment"))
                    ))
        return skills

    @staticmethod
    def _to_float(val: Any) -> Optional[float]:
        if val is None:
            return None
        try:
            return float(val)
        except (ValueError, TypeError):
            return None

class CertificationParser:
    def parse(self, raw_list: List[Dict[str, Any]]) -> List[CertificationItem]:
        """Parses certifications."""
        certs = []
        for item in raw_list:
            if not isinstance(item, dict):
                continue
            name = item.get("name")
            if name:
                certs.append(CertificationItem(
                    name=str(name),
                    issuer=item.get("issuer"),
                    date_issued=_parse_date(item.get("date_issued")),
                    is_valid=bool(item.get("is_valid", True))
                ))
        return certs

class LanguageParser:
    def parse(self, raw_list: List[Dict[str, Any]]) -> List[LanguageItem]:
        """Parses languages."""
        langs = []
        for item in raw_list:
            if not isinstance(item, dict):
                continue
            language = item.get("language")
            proficiency = item.get("proficiency") or "Unknown"
            if language:
                langs.append(LanguageItem(language=str(language), proficiency=str(proficiency)))
        return langs

class BehavioralSignalParser:
    def parse(self, raw: Dict[str, Any]) -> BehavioralSignals:
        """Parses and normalizes behavioral signals to 0.0 - 1.0 floats."""
        try:
            return BehavioralSignals(
                leadership=self._normalize(raw.get("leadership")),
                teamwork=self._normalize(raw.get("teamwork")),
                communication=self._normalize(raw.get("communication")),
                problem_solving=self._normalize(raw.get("problem_solving")),
                adaptability=self._normalize(raw.get("adaptability")),
                custom_signals={k: self._normalize(v) for k, v in raw.get("custom_signals", {}).items()}
            )
        except ValidationError as e:
            logger.warning(f"Failed to strictly parse behavioral signals: {e}")
            return BehavioralSignals()
            
    @staticmethod
    def _normalize(val: Any) -> float:
        """Ensures value is a float between 0.0 and 1.0."""
        if val is None:
            return 0.0
        try:
            f = float(val)
            return max(0.0, min(1.0, f))
        except (ValueError, TypeError):
            return 0.0

class AvailabilitySignalParser:
    def parse(self, raw: Dict[str, Any]) -> AvailabilitySignals:
        """Parses availability signals from redrob_signals."""
        redrob_signals = raw.get("redrob_signals", {})
        notice = redrob_signals.get("notice_period_days")
        notice_int = int(notice) if notice is not None else None
        
        is_actively = bool(redrob_signals.get("open_to_work_flag", False))
        return AvailabilitySignals(
            notice_period_days=notice_int,
            is_actively_looking=is_actively
        )

class ReliabilitySignalParser:
    def parse(self, raw: Dict[str, Any]) -> ReliabilitySignals:
        """Parses reliability signals from redrob_signals."""
        redrob_signals = raw.get("redrob_signals", {})
        attendance = redrob_signals.get("interview_completion_rate")
        acceptance = redrob_signals.get("offer_acceptance_rate")
        
        return ReliabilitySignals(
            interview_attendance_rate=float(attendance) if attendance is not None else None,
            offer_acceptance_rate=float(acceptance) if acceptance is not None else None
        )

class EngagementSignalParser:
    def parse(self, raw: Dict[str, Any]) -> EngagementSignals:
        """Parses engagement signals from redrob_signals."""
        redrob_signals = raw.get("redrob_signals", {})
        response = redrob_signals.get("recruiter_response_rate")
        
        last_active = redrob_signals.get("last_active_date")
        days = None
        if last_active:
            parsed_date = _parse_date(last_active)
            if parsed_date:
                days = (date.today() - parsed_date).days
                
        return EngagementSignals(
            response_rate=float(response) if response is not None else None,
            days_since_last_contact=days
        )
