"""
Ingestion layer for loading and parsing unstructured Job Description documents.
"""

import os
import json
import re
from typing import Dict, Any, List

class DocumentLoader:
    """Loads raw content from .docx, .txt, or .json files."""
    
    def load(self, filepath: str) -> str | Dict[str, Any]:
        """
        Returns a string for .docx and .txt, or a Dict for .json.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
            
        ext = filepath.lower().split('.')[-1]
        
        if ext == 'json':
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
                
        elif ext == 'txt':
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
                
        elif ext == 'docx':
            try:
                import docx
            except ImportError:
                raise ImportError("python-docx is not installed. Please install it to read .docx files.")
                
            doc = docx.Document(filepath)
            # Extract every paragraph, preserve reading order, ignore empty paragraphs
            return "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
            
        else:
            raise ValueError(f"Unsupported file extension: {ext}")

class JDTextParser:
    """
    Deterministic rule-based parser that converts plain text into a structured dictionary
    compatible with JDKnowledgeBuilder.
    """
    
    def parse(self, text: str) -> Dict[str, Any]:
        """Extracts structured fields from plain text using regex and heuristics."""
        parsed: Dict[str, Any] = {
            "title": "Unknown Role",
            "location": "Unspecified",
            "work_mode": "Unspecified",
            "experience": "",
            "requirements": [],
            "responsibilities": []
        }
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if not lines:
            return parsed
            
        # Very simple heuristic: first line is often the title if it's short
        if len(lines[0]) < 100:
            parsed["title"] = lines[0]
            
        current_section = None
        
        for line in lines:
            lower_line = line.lower()
            
            # Detect sections
            if re.search(r'(requirements|qualifications|what you need|skills|things you absolutely need)', lower_line):
                current_section = "requirements"
                continue
            elif re.search(r'(responsibilities|what you.*do|duties|role)', lower_line):
                current_section = "responsibilities"
                continue
            elif re.search(r'(about us|benefits|perks)', lower_line):
                current_section = "other"
                continue
                
            # Extract basic metadata from any line if not already explicitly set
            if "remote" in lower_line or "hybrid" in lower_line or "on-site" in lower_line or "onsite" in lower_line:
                if "remote" in lower_line:
                    parsed["work_mode"] = "Remote"
                elif "hybrid" in lower_line:
                    parsed["work_mode"] = "Hybrid"
                else:
                    parsed["work_mode"] = "On-site"
                    
            if "location:" in lower_line or "based in" in lower_line:
                parsed["location"] = line
                
            exp_match = re.search(r'(\d+)\+?\s*years? of experience', lower_line)
            if exp_match:
                parsed["experience"] = line
                
            # Route line to active section
            if current_section == "requirements":
                parsed["requirements"].append(line)
            elif current_section == "responsibilities":
                parsed["responsibilities"].append(line)
                
        return parsed
