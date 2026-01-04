"""
Clause Extraction Module
Segments contract text into individual clauses for analysis
"""

import re
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ClauseExtractor:
    """
    Extracts and segments individual clauses from contract text.
    Uses rule-based approaches and pattern matching.
    """
    
    def __init__(self):
        """Initialize ClauseExtractor with default patterns."""
        # Common clause numbering patterns
        self.numbering_patterns = [
            r'^\d+\.\s+',  # 1. , 2. , etc.
            r'^\d+\.\d+\s+',  # 1.1 , 1.2 , etc.
            r'^\(\d+\)\s+',  # (1) , (2) , etc.
            r'^[A-Z]\.\s+',  # A. , B. , etc.
            r'^\([a-z]\)\s+',  # (a) , (b) , etc.
        ]
        
        # Keywords that often start new clauses
        self.clause_keywords = [
            'employee shall',
            'employer shall',
            'tenant shall',
            'landlord shall',
            'party shall',
            'contractor shall',
            'company shall',
            'terms and conditions',
            'payment terms',
            'termination',
            'confidentiality',
            'intellectual property',
            'liability',
            'indemnity',
            'dispute resolution',
            'governing law',
            'force majeure',
            'warranties',
            'representations',
        ]
    
    def extract_clauses(self, text: str, min_length: int = 20) -> List[Dict]:
        """
        Extract clauses from contract text.
        
        Args:
            text (str): Full contract text
            min_length (int): Minimum clause length (characters)
            
        Returns:
            List[Dict]: List of extracted clauses with metadata
        """
        try:
            logger.info("Starting clause extraction...")
            
            # Clean and normalize text
            text = self._clean_text(text)
            
            # Try multiple extraction strategies
            clauses = []
            
            # Strategy 1: Split by numbered/lettered sections
            numbered_clauses = self._extract_by_numbering(text)
            if len(numbered_clauses) > 3:
                clauses = numbered_clauses
                logger.info(f"Used numbering strategy: found {len(clauses)} clauses")
            else:
                # Strategy 2: Split by sentence groups and headers
                clauses = self._extract_by_semantic_segments(text)
                logger.info(f"Used semantic strategy: found {len(clauses)} clauses")
            
            # Filter out short clauses
            clauses = [c for c in clauses if len(c['text']) >= min_length]
            
            # Add clause IDs
            for idx, clause in enumerate(clauses, 1):
                clause['clause_id'] = idx
            
            logger.info(f"Extraction complete: {len(clauses)} valid clauses found")
            return clauses
            
        except Exception as e:
            logger.error(f"Error extracting clauses: {str(e)}")
            raise
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize contract text."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove page numbers
        text = re.sub(r'\bPage\s+\d+\s+of\s+\d+\b', '', text, flags=re.IGNORECASE)
        # Remove common headers/footers
        text = re.sub(r'\b(confidential|draft)\b', '', text, flags=re.IGNORECASE)
        return text.strip()
    
    def _extract_by_numbering(self, text: str) -> List[Dict]:
        """Extract clauses based on numbering patterns."""
        clauses = []
        lines = text.split('\n')
        current_clause = []
        current_number = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line starts with a number/letter pattern
            is_new_clause = False
            clause_number = None
            
            for pattern in self.numbering_patterns:
                match = re.match(pattern, line)
                if match:
                    is_new_clause = True
                    clause_number = match.group(0).strip()
                    break
            
            if is_new_clause and current_clause:
                # Save previous clause
                clause_text = ' '.join(current_clause).strip()
                if clause_text:
                    clauses.append({
                        'text': clause_text,
                        'number': current_number,
                        'type': 'numbered'
                    })
                current_clause = [line]
                current_number = clause_number
            else:
                current_clause.append(line)
        
        # Add last clause
        if current_clause:
            clause_text = ' '.join(current_clause).strip()
            if clause_text:
                clauses.append({
                    'text': clause_text,
                    'number': current_number,
                    'type': 'numbered'
                })
        
        return clauses
    
    def _extract_by_semantic_segments(self, text: str) -> List[Dict]:
        """Extract clauses based on semantic segments and sentence groups."""
        clauses = []
        
        # Split by common section headers
        sections = re.split(
            r'\n(?=[A-Z][A-Z\s]{3,}:|\d+\.\s+[A-Z])',
            text,
            flags=re.MULTILINE
        )
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # Check if section has a clear header
            header_match = re.match(r'^([A-Z][A-Z\s]{3,}:|\d+\.\s+[A-Z][^\.]+)', section)
            header = header_match.group(1) if header_match else None
            
            # Split section into sentences
            sentences = re.split(r'(?<=[.!?])\s+', section)
            
            # Group sentences into logical clauses (3-5 sentences per clause)
            current_group = []
            for sentence in sentences:
                current_group.append(sentence)
                
                # Create a clause if we have enough sentences or found a keyword
                if len(current_group) >= 3 or any(kw in sentence.lower() for kw in self.clause_keywords):
                    clause_text = ' '.join(current_group).strip()
                    if clause_text:
                        clauses.append({
                            'text': clause_text,
                            'header': header,
                            'type': 'semantic'
                        })
                    current_group = []
            
            # Add remaining sentences
            if current_group:
                clause_text = ' '.join(current_group).strip()
                if clause_text:
                    clauses.append({
                        'text': clause_text,
                        'header': header,
                        'type': 'semantic'
                    })
        
        return clauses
    
    def get_clause_summary(self, clauses: List[Dict]) -> Dict:
        """
        Get summary statistics about extracted clauses.
        
        Args:
            clauses (List[Dict]): List of extracted clauses
            
        Returns:
            Dict: Summary statistics
        """
        if not clauses:
            return {
                'total_clauses': 0,
                'avg_length': 0,
                'min_length': 0,
                'max_length': 0
            }
        
        lengths = [len(c['text']) for c in clauses]
        
        return {
            'total_clauses': len(clauses),
            'avg_length': sum(lengths) / len(lengths),
            'min_length': min(lengths),
            'max_length': max(lengths),
            'extraction_types': list(set(c.get('type', 'unknown') for c in clauses))
        }


if __name__ == "__main__":
    # Example usage
    sample_text = """
    EMPLOYMENT AGREEMENT
    
    1. Term of Employment
    The Employee shall be employed for a period of 2 years from the date of commencement.
    
    2. Salary and Benefits
    The Employee shall receive a monthly salary of Rs. 50,000. The Employer reserves the right
    to deduct any amount from the salary without prior notice.
    
    3. Termination
    The Employer may terminate this agreement at any time without providing reasons.
    The Employee must provide 3 months notice for resignation.
    
    4. Confidentiality
    The Employee shall not disclose any confidential information during and after employment.
    """
    
    extractor = ClauseExtractor()
    clauses = extractor.extract_clauses(sample_text)
    
    print(f"\nExtracted {len(clauses)} clauses:\n")
    for clause in clauses:
        print(f"Clause {clause['clause_id']}:")
        print(f"  Text: {clause['text'][:100]}...")
        print(f"  Type: {clause.get('type', 'unknown')}")
        print()
    
    summary = extractor.get_clause_summary(clauses)
    print(f"Summary: {summary}")
