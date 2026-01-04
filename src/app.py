"""
Flask Web Application
Web interface for uploading and analyzing civil agreements
"""

from flask import Flask, render_template, request, jsonify, send_file, url_for
from werkzeug.utils import secure_filename
import os
import logging
from datetime import datetime
import json

# Import our modules
from document_extractor import DocumentExtractor
from clause_extractor import ClauseExtractor
from compliance_analyzer import ComplianceAnalyzer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = '../uploads'
app.config['OUTPUT_FOLDER'] = '../outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['MODEL_PATH'] = '../models/compliance_model'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

# Initialize components
document_extractor = DocumentExtractor()
clause_extractor = ClauseExtractor()

# Initialize analyzer (will load when model is available)
compliance_analyzer = None

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def init_analyzer():
    """Initialize compliance analyzer if model exists."""
    global compliance_analyzer
    model_path = app.config['MODEL_PATH']
    
    if os.path.exists(model_path):
        try:
            compliance_analyzer = ComplianceAnalyzer(model_path)
            logger.info("Compliance analyzer initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize analyzer: {str(e)}")
            return False
    else:
        logger.warning(f"Model not found at {model_path}. Please train the model first.")
        return False


@app.route('/')
def index():
    """Home page."""
    model_available = compliance_analyzer is not None
    return render_template('index.html', model_available=model_available)


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis."""
    try:
        # Check if model is available
        if compliance_analyzer is None:
            return jsonify({
                'success': False,
                'error': 'Model not trained yet. Please train the model first.'
            }), 400
        
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'Invalid file type. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        logger.info(f"File uploaded: {filepath}")
        
        # Step 1: Extract text from document
        logger.info("Extracting text from document...")
        extracted_text = document_extractor.extract_text(filepath)
        
        if not extracted_text or len(extracted_text.strip()) < 50:
            return jsonify({
                'success': False,
                'error': 'Could not extract sufficient text from document. Please ensure the document is readable.'
            }), 400
        
        # Step 2: Extract clauses
        logger.info("Extracting clauses...")
        clauses = clause_extractor.extract_clauses(extracted_text)
        
        if not clauses:
            return jsonify({
                'success': False,
                'error': 'Could not extract clauses from document. Please ensure the document contains contract clauses.'
            }), 400
        
        # Step 3: Analyze compliance
        logger.info("Analyzing compliance...")
        report = compliance_analyzer.analyze_document(clauses)
        
        # Step 4: Save reports
        output_filename = f"report_{timestamp}"
        json_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{output_filename}.json")
        html_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{output_filename}.html")
        
        compliance_analyzer.save_report(report, json_path, format='json')
        compliance_analyzer.save_report(report, html_path, format='html')
        
        logger.info("Analysis complete!")
        
        # Return results
        return jsonify({
            'success': True,
            'message': 'Analysis complete!',
            'report': {
                'summary': report['summary'],
                'total_clauses': report['total_clauses'],
                'analysis_date': report['analysis_date'],
                'clause_analyses': report['clause_analyses'][:10]  # Return first 10 for preview
            },
            'download_links': {
                'json': f'/download/{output_filename}.json',
                'html': f'/download/{output_filename}.html'
            }
        })
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Error processing file: {str(e)}'
        }), 500


@app.route('/download/<filename>')
def download_file(filename):
    """Download generated report."""
    try:
        filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({
                'success': False,
                'error': 'File not found'
            }), 404
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/status')
def status():
    """Check system status."""
    model_available = compliance_analyzer is not None
    
    status_info = {
        'model_available': model_available,
        'model_path': app.config['MODEL_PATH'],
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    }
    
    if model_available:
        status_info['label_names'] = compliance_analyzer.label_names
    
    return jsonify(status_info)


@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    """Analyze text directly (for testing)."""
    try:
        if compliance_analyzer is None:
            return jsonify({
                'success': False,
                'error': 'Model not trained yet'
            }), 400
        
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({
                'success': False,
                'error': 'No text provided'
            }), 400
        
        # Analyze single clause
        result = compliance_analyzer.analyze_clause(text)
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error analyzing text: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
    
    # Initialize analyzer
    init_analyzer()
    
    # Run app
    logger.info("Starting Flask application...")
    logger.info(f"Model available: {compliance_analyzer is not None}")
    app.run(debug=True, host='0.0.0.0', port=5000)
