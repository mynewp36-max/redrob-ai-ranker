"""
Builder to orchestrate the parsing and classification of a Job Description.
"""

from typing import Dict, Any

from redrob.core.logger import logger
from redrob.models.jd import JDKnowledge, JDMetadata, Requirement
from redrob.services.jd.parsers import JDRawParser
from redrob.services.jd.classifiers import RequirementClassifier, SkillExtractor
from redrob.utils.timer import timer

class JDKnowledgeBuilder:
    """
    Orchestrates the conversion of a raw JD dictionary into a structured JDKnowledge object.
    """
    def __init__(self) -> None:
        self.parser = JDRawParser()
        self.classifier = RequirementClassifier()
        self.extractor = SkillExtractor()

    @timer("JDKnowledgeBuilder.build")
    def build(self, raw_jd: Dict[str, Any]) -> JDKnowledge:
        """
        Builds a JDKnowledge object from raw data.
        
        Args:
            raw_jd: Dictionary representing the raw job description.
            
        Returns:
            A populated JDKnowledge object.
        """
        logger.debug(f"Building JDKnowledge for role: {raw_jd.get('title', 'Unknown')}")
        
        # 1. Parse Metadata
        role_title = self.parser.extract_role_title(raw_jd)
        min_exp, max_exp = self.parser.extract_experience_bounds(raw_jd)
        work_mode = self.parser.extract_work_mode(raw_jd)
        location = self.parser.extract_location_info(raw_jd)
        
        metadata = JDMetadata(
            role_title=role_title,
            min_experience_years=min_exp,
            max_experience_years=max_exp,
            work_mode=work_mode,
            location=location
        )
        
        # 2. Extract Responsibilities
        responsibilities = self.parser.extract_raw_responsibilities(raw_jd)
        
        # 3. Parse, Classify, and Extract Skills from Requirements
        raw_reqs = self.parser.extract_raw_requirements(raw_jd)
        requirements = []
        for text in raw_reqs:
            req_type = self.classifier.classify(text)
            extracted_skills = self.extractor.extract(text)
            
            req_obj = Requirement(
                description=text,
                req_type=req_type,
                extracted_skills=extracted_skills
            )
            requirements.append(req_obj)
            
        return JDKnowledge(
            metadata=metadata,
            responsibilities=responsibilities,
            requirements=requirements
        )
