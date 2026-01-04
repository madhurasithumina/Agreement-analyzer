"""
Compliance Analysis Module
Performs inference on contract clauses and generates compliance reports
"""

import os
import logging
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import json
from datetime import datetime
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ComplianceAnalyzer:
    """
    Analyzes contract clauses for legal compliance.
    Provides traffic-light classification: Green (Legal), Yellow (Ambiguous), Red (Illegal)
    """
    
    def __init__(self, model_path):
        """
        Initialize analyzer with trained model.
        
        Args:
            model_path (str): Path to trained model directory
        """
        self.model_path = model_path
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load model and tokenizer
        logger.info(f"Loading model from {model_path}")
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.model.to(self.device)
        self.model.eval()
        
        # Load model info
        info_path = os.path.join(model_path, 'model_info.json')
        if os.path.exists(info_path):
            with open(info_path, 'r') as f:
                self.model_info = json.load(f)
                self.label_names = self.model_info.get('label_names', [])
        else:
            logger.warning("model_info.json not found. Using default label names.")
            self.label_names = ['legal', 'illegal']
        
        logger.info(f"Model loaded successfully. Labels: {self.label_names}")
    
    def analyze_clause(self, clause_text: str) -> Dict:
        """
        Analyze a single clause for compliance.
        
        Args:
            clause_text (str): Text of the contract clause
            
        Returns:
            Dict: Analysis result with prediction, confidence, and classification
        """
        # Tokenize input
        inputs = self.tokenizer(
            clause_text,
            truncation=True,
            padding=True,
            max_length=512,
            return_tensors='pt'
        )
        
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Get prediction
        with torch.no_grad():
            outputs = self.model(**inputs)
            logits = outputs.logits
            probabilities = torch.softmax(logits, dim=1)
            prediction = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0][prediction].item()
        
        # Get all class probabilities
        all_probs = {
            self.label_names[i]: float(probabilities[0][i])
            for i in range(len(self.label_names))
        }
        
        # Determine traffic light status
        predicted_label = self.label_names[prediction]
        traffic_light = self._get_traffic_light(predicted_label, confidence)
        
        return {
            'clause_text': clause_text,
            'prediction': predicted_label,
            'confidence': confidence,
            'traffic_light': traffic_light,
            'probabilities': all_probs,
            'risk_level': self._get_risk_level(traffic_light)
        }
    
    def analyze_document(self, clauses: List[Dict]) -> Dict:
        """
        Analyze all clauses in a document.
        
        Args:
            clauses (List[Dict]): List of extracted clauses
            
        Returns:
            Dict: Complete compliance analysis report
        """
        logger.info(f"Analyzing {len(clauses)} clauses...")
        
        results = []
        for clause in clauses:
            clause_text = clause.get('text', '')
            analysis = self.analyze_clause(clause_text)
            
            # Add clause metadata
            analysis['clause_id'] = clause.get('clause_id', None)
            analysis['clause_number'] = clause.get('number', None)
            analysis['clause_header'] = clause.get('header', None)
            
            results.append(analysis)
        
        # Generate summary statistics
        summary = self._generate_summary(results)
        
        report = {
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_clauses': len(results),
            'clause_analyses': results,
            'summary': summary,
            'model_info': {
                'model_path': self.model_path,
                'label_names': self.label_names
            }
        }
        
        logger.info(f"Analysis complete. Summary: {summary}")
        return report
    
    def _get_traffic_light(self, predicted_label: str, confidence: float) -> str:
        """
        Determine traffic light status based on prediction and confidence.
        
        Returns:
            str: 'green', 'yellow', or 'red'
        """
        # Map labels to traffic lights
        if 'legal' in predicted_label.lower() or 'compliant' in predicted_label.lower():
            if confidence >= 0.85:
                return 'green'  # Clearly legal
            else:
                return 'yellow'  # Possibly legal but uncertain
        elif 'illegal' in predicted_label.lower() or 'violation' in predicted_label.lower():
            if confidence >= 0.75:
                return 'red'  # Clearly illegal
            else:
                return 'yellow'  # Potentially problematic
        else:
            return 'yellow'  # Ambiguous/Neutral
    
    def _get_risk_level(self, traffic_light: str) -> str:
        """Map traffic light to risk level."""
        risk_mapping = {
            'green': 'Low Risk',
            'yellow': 'Medium Risk - Review Recommended',
            'red': 'High Risk - Legal Review Required'
        }
        return risk_mapping.get(traffic_light, 'Unknown')
    
    def _generate_summary(self, results: List[Dict]) -> Dict:
        """Generate summary statistics from analysis results."""
        if not results:
            return {}
        
        traffic_lights = [r['traffic_light'] for r in results]
        predictions = [r['prediction'] for r in results]
        
        summary = {
            'green_clauses': traffic_lights.count('green'),
            'yellow_clauses': traffic_lights.count('yellow'),
            'red_clauses': traffic_lights.count('red'),
            'green_percentage': (traffic_lights.count('green') / len(results)) * 100,
            'yellow_percentage': (traffic_lights.count('yellow') / len(results)) * 100,
            'red_percentage': (traffic_lights.count('red') / len(results)) * 100,
            'overall_status': self._get_overall_status(traffic_lights),
            'label_distribution': {
                label: predictions.count(label) for label in set(predictions)
            }
        }
        
        return summary
    
    def _get_overall_status(self, traffic_lights: List[str]) -> str:
        """Determine overall document compliance status."""
        red_count = traffic_lights.count('red')
        yellow_count = traffic_lights.count('yellow')
        
        if red_count > 0:
            return 'NON-COMPLIANT - Contains illegal clauses'
        elif yellow_count > len(traffic_lights) * 0.3:
            return 'REQUIRES REVIEW - Multiple ambiguous clauses'
        else:
            return 'COMPLIANT - No major issues detected'
    
    def save_report(self, report: Dict, output_path: str, format='json'):
        """
        Save compliance report to file.
        
        Args:
            report (Dict): Compliance analysis report
            output_path (str): Path to save report
            format (str): Output format ('json' or 'html')
        """
        if format == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=4, ensure_ascii=False)
            logger.info(f"Report saved to {output_path}")
        
        elif format == 'html':
            html_content = self._generate_html_report(report)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"HTML report saved to {output_path}")
    
    def _generate_html_report(self, report: Dict) -> str:
        """Generate HTML compliance report."""
        summary = report['summary']
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Civil Compliance Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }}
                .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
                .summary {{ background-color: white; padding: 20px; margin: 20px 0; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .clause {{ background-color: white; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 5px solid #ddd; }}
                .green {{ border-left-color: #27ae60; }}
                .yellow {{ border-left-color: #f39c12; }}
                .red {{ border-left-color: #e74c3c; }}
                .status {{ font-weight: bold; padding: 5px 10px; border-radius: 3px; display: inline-block; }}
                .status.green {{ background-color: #27ae60; color: white; }}
                .status.yellow {{ background-color: #f39c12; color: white; }}
                .status.red {{ background-color: #e74c3c; color: white; }}
                .stat-box {{ display: inline-block; margin: 10px; padding: 15px; background-color: #ecf0f1; border-radius: 5px; }}
                .confidence {{ color: #7f8c8d; font-size: 0.9em; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🔍 Civil Compliance Analysis Report</h1>
                <p>Sri Lankan Civil Law Compliance Audit</p>
                <p>Analysis Date: {report['analysis_date']}</p>
            </div>
            
            <div class="summary">
                <h2>📊 Executive Summary</h2>
                <p><strong>Overall Status:</strong> {summary['overall_status']}</p>
                <p><strong>Total Clauses Analyzed:</strong> {report['total_clauses']}</p>
                
                <div class="stat-box">
                    <h3 style="color: #27ae60; margin: 0;">✓ Green Clauses</h3>
                    <p style="font-size: 24px; margin: 5px 0;">{summary['green_clauses']} ({summary['green_percentage']:.1f}%)</p>
                </div>
                
                <div class="stat-box">
                    <h3 style="color: #f39c12; margin: 0;">⚠ Yellow Clauses</h3>
                    <p style="font-size: 24px; margin: 5px 0;">{summary['yellow_clauses']} ({summary['yellow_percentage']:.1f}%)</p>
                </div>
                
                <div class="stat-box">
                    <h3 style="color: #e74c3c; margin: 0;">✗ Red Clauses</h3>
                    <p style="font-size: 24px; margin: 5px 0;">{summary['red_clauses']} ({summary['red_percentage']:.1f}%)</p>
                </div>
            </div>
            
            <h2>📄 Detailed Clause Analysis</h2>
        """
        
        for clause_result in report['clause_analyses']:
            traffic_light = clause_result['traffic_light']
            clause_id = clause_result.get('clause_id', '?')
            
            icon = {'green': '✓', 'yellow': '⚠', 'red': '✗'}[traffic_light]
            
            html += f"""
            <div class="clause {traffic_light}">
                <h3>Clause {clause_id} <span class="status {traffic_light}">{icon} {traffic_light.upper()}</span></h3>
                <p><strong>Text:</strong> {clause_result['clause_text']}</p>
                <p><strong>Classification:</strong> {clause_result['prediction'].upper()}</p>
                <p class="confidence"><strong>Confidence:</strong> {clause_result['confidence']:.2%}</p>
                <p><strong>Risk Level:</strong> {clause_result['risk_level']}</p>
            </div>
            """
        
        html += """
        </body>
        </html>
        """
        
        return html


if __name__ == "__main__":
    # Example usage
    model_path = "../models/compliance_model"
    
    if os.path.exists(model_path):
        analyzer = ComplianceAnalyzer(model_path)
        
        # Test with sample clauses
        test_clauses = [
            {
                'clause_id': 1,
                'text': 'The Employee shall be entitled to paid annual leave of 14 days per year.',
                'type': 'test'
            },
            {
                'clause_id': 2,
                'text': 'The Employer may terminate employment without notice or compensation at any time.',
                'type': 'test'
            }
        ]
        
        report = analyzer.analyze_document(test_clauses)
        
        # Save report
        analyzer.save_report(report, '../outputs/test_report.json', format='json')
        analyzer.save_report(report, '../outputs/test_report.html', format='html')
        
        print("\n✓ Analysis complete! Reports generated.")
    else:
        print(f"Model not found at {model_path}. Please train the model first.")
