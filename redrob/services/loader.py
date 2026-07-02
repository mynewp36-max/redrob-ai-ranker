"""
JSONL Streaming Data Loader.

Provides memory-efficient loading of large JSONL files using generators.
Includes UTF-8 validation, corrupted row handling, and progress reporting.
"""

import json
import codecs
from typing import Any, Dict, Iterator

from redrob.core.logger import logger

class JSONLLoader:
    """
    Streams data from JSONL files efficiently without loading the entire
    file into memory. Gracefully handles corrupted rows.
    """
    def __init__(self, file_path: str, progress_interval: int = 10000) -> None:
        self.file_path = file_path
        self.progress_interval = progress_interval

    def stream(self) -> Iterator[Dict[str, Any]]:
        """
        Generator that yields parsed JSON objects one by one.
        
        Yields:
            Parsed dictionary from a valid JSONL line.
        """
        logger.info(f"Starting to stream data from: {self.file_path}")
        
        total_rows = 0
        valid_rows = 0
        corrupted_rows = 0
        
        if self.file_path.lower().endswith('.json'):
            # Fallback for standard JSON array files
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    for record in data:
                        profile = record.get("profile", {})
                        record["id"] = record.get("candidate_id", "UNKNOWN")
                        record["name"] = profile.get("anonymized_name", "UNKNOWN")
                        record["experience_years"] = profile.get("years_of_experience")
                        
                        raw_skills = record.get("skills", [])
                        record["skills"] = [s["name"] for s in raw_skills if isinstance(s, dict) and "name" in s]
                        
                        yield record
                    return

        try:
            # Using codecs.open with replace to handle UTF-8 decoding errors softly initially,
            # but we can also use errors='strict' and catch UnicodeDecodeError.
            # Using 'strict' to explicitly catch and log UTF-8 validation errors per row.
            with codecs.open(self.file_path, "r", encoding="utf-8", errors="strict") as f:
                for line_num, line in enumerate(f, start=1):
                    total_rows += 1
                    line = line.strip()
                    
                    if not line:
                        continue
                        
                    try:
                        record = json.loads(line)
                        # --- Schema Compatibility Mapping ---
                        # Map raw dataset fields to CandidateSchema requirements
                        profile = record.get("profile", {})
                        record["id"] = record.get("candidate_id", "UNKNOWN")
                        record["name"] = profile.get("anonymized_name", "UNKNOWN")
                        record["experience_years"] = profile.get("years_of_experience")
                        
                        # Convert nested skill dicts into List[str]
                        raw_skills = record.get("skills", [])
                        record["skills"] = [s["name"] for s in raw_skills if isinstance(s, dict) and "name" in s]
                        
                        valid_rows += 1
                        yield record
                    except json.JSONDecodeError as e:
                        corrupted_rows += 1
                        logger.warning(
                            f"JSON Decode Error at line {line_num}: {e}. "
                            f"Row snippet: {line[:50]}..."
                        )
                        
                    if total_rows % self.progress_interval == 0:
                        logger.debug(f"Processed {total_rows} rows... ({valid_rows} valid, {corrupted_rows} corrupted)")
                        
        except UnicodeDecodeError as e:
             logger.error(f"Critical UTF-8 Decoding Error in file {self.file_path}: {e}")
        except FileNotFoundError:
             logger.error(f"File not found: {self.file_path}")
             raise
        except Exception as e:
             logger.error(f"Unexpected error while streaming {self.file_path}: {e}")
             raise
        finally:
            logger.info(
                f"Finished streaming. Total: {total_rows}, "
                f"Valid: {valid_rows}, Corrupted: {corrupted_rows}."
            )
