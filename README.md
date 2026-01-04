# Automated Civil Compliance Auditor & Statutory "Red-Flag" Detector

## 🎯 Overview

An AI-powered system for automated legal compliance auditing of civil agreements in Sri Lanka. This component analyzes employment contracts, rental agreements, and consumer contracts against Sri Lankan statutory provisions, providing a **traffic-light classification system** (Green/Yellow/Red) to identify legal, ambiguous, or illegal clauses.

## 📋 Features

- **Document Upload**: Supports PDF and image formats (PNG, JPG, JPEG)
- **OCR Capability**: Extracts text from scanned documents
- **Intelligent Clause Extraction**: Automatically segments contracts into individual clauses
- **NLI-based Compliance Detection**: Uses Legal-BERT for Natural Language Inference
- **Traffic-Light Classification**:
  - 🟢 **Green**: Legal and compliant clauses
  - 🟡 **Yellow**: Ambiguous or potentially risky clauses
  - 🔴 **Red**: Illegal clauses that violate Sri Lankan civil law
- **Detailed Reports**: Generate JSON and HTML compliance reports
- **Web Interface**: User-friendly Flask-based web application

## 🏗️ Architecture

```
Agreement-analyzer/
├── src/
│   ├── data_processor.py         # Data loading and preprocessing
│   ├── document_extractor.py     # PDF/Image text extraction
│   ├── clause_extractor.py       # Contract clause segmentation
│   ├── model_trainer.py          # Legal-BERT model training
│   ├── compliance_analyzer.py    # Compliance analysis & reporting
│   └── app.py                    # Flask web application
├── data/
│   ├── raw/                      # Original data files
│   └── processed/                # Processed training data
├── models/
│   └── compliance_model/         # Trained model files
├── uploads/                      # Uploaded documents
├── outputs/                      # Generated reports
├── templates/
│   └── index.html                # Web interface
├── data legal 1.xlsx             # Legal clauses (entailment)
├── data legal 2.xlsx             # Illegal clauses (violations)
├── data legal 3 merge.xlsx       # Merged training data
└── requirements.txt              # Python dependencies
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Tesseract OCR (for image processing)

### Windows Installation

1. **Install Tesseract OCR**:
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Install to: `C:\Program Files\Tesseract-OCR\`
   - Add to system PATH

2. **Clone or navigate to the project directory**:
   ```bash
   cd "c:\chamathka feature\Agreement-analyzer"
   ```

3. **Create a virtual environment**:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 📊 Data Preparation

Your data is already organized:
- **data legal 1.xlsx**: Contains legal/compliant clauses with "entailment" labels
- **data legal 2.xlsx**: Contains illegal/non-compliant clauses
- **data legal 3 merge.xlsx**: Merged dataset for training

### Data Format

The Excel file should have columns:
- **clause** or **text**: The contract clause text
- **label**: Classification (legal/illegal/entailment/violation)

## 🎓 Training the Model

### Step 1: Navigate to src directory
```bash
cd src
```

### Step 2: Run the training script
```bash
python model_trainer.py
```

This will:
1. Load data from `data legal 3 merge.xlsx`
2. Preprocess and split into train/test sets
3. Fine-tune Legal-BERT model (nlpaueb/legal-bert-base-uncased)
4. Save the trained model to `../models/compliance_model/`
5. Generate training metrics and evaluation report

### Training Parameters

Default settings (can be modified in `model_trainer.py`):
- **Epochs**: 5
- **Batch Size**: 8
- **Learning Rate**: 2e-5
- **Max Sequence Length**: 512 tokens

## 🖥️ Running the Application

### Start the Flask Server

```bash
cd src
python app.py
```

The application will start at: **http://localhost:5000**

### Using the Web Interface

1. **Open your browser** and navigate to `http://localhost:5000`
2. **Upload a contract** (PDF or image)
3. **Wait for analysis** (text extraction → clause extraction → compliance check)
4. **Review results**:
   - Summary statistics (Green/Yellow/Red counts)
   - Detailed clause-by-clause analysis
   - Traffic-light classification for each clause
5. **Download reports** (JSON or HTML format)

## 📖 Usage Examples

### Example 1: Analyze via Web Interface

1. Upload employment contract PDF
2. System extracts text and identifies clauses
3. Each clause is analyzed:
   - "Employee entitled to 14 days annual leave" → 🟢 Green (Legal)
   - "Employer may terminate without notice" → 🔴 Red (Illegal)
   - "Overtime compensation as per company policy" → 🟡 Yellow (Ambiguous)

### Example 2: Programmatic Usage

```python
from compliance_analyzer import ComplianceAnalyzer

# Initialize analyzer
analyzer = ComplianceAnalyzer('../models/compliance_model')

# Analyze single clause
result = analyzer.analyze_clause(
    "The employee shall not be entitled to any leave during probation period."
)

print(f"Classification: {result['prediction']}")
print(f"Traffic Light: {result['traffic_light']}")
print(f"Confidence: {result['confidence']:.2%}")
print(f"Risk Level: {result['risk_level']}")
```

### Example 3: Batch Analysis

```python
from document_extractor import DocumentExtractor
from clause_extractor import ClauseExtractor
from compliance_analyzer import ComplianceAnalyzer

# Extract text from PDF
extractor = DocumentExtractor()
text = extractor.extract_text('contract.pdf')

# Extract clauses
clause_extractor = ClauseExtractor()
clauses = clause_extractor.extract_clauses(text)

# Analyze compliance
analyzer = ComplianceAnalyzer('../models/compliance_model')
report = analyzer.analyze_document(clauses)

# Save reports
analyzer.save_report(report, 'report.json', format='json')
analyzer.save_report(report, 'report.html', format='html')
```

## 🎯 API Endpoints

### POST /upload
Upload and analyze a contract document.

**Request**: Multipart form data with file
**Response**: JSON with analysis results

### POST /analyze-text
Analyze a single clause (testing).

**Request**: JSON `{"text": "clause text"}`
**Response**: JSON with classification result

### GET /download/<filename>
Download generated report.

### GET /status
Check system status and model availability.

## 📊 Model Performance

The model will be evaluated on:
- **Accuracy**: Overall classification accuracy
- **Precision/Recall**: Per-class performance
- **Confusion Matrix**: Classification breakdown

Results are saved in `models/compliance_model/model_info.json`

## 🔧 Configuration

### Modify Training Parameters

Edit `src/model_trainer.py`:

```python
trainer.train(
    train_dataset, test_dataset,
    output_dir=output_dir,
    epochs=10,              # Increase epochs
    batch_size=16,          # Larger batch size
    learning_rate=3e-5      # Adjust learning rate
)
```

### Change Model

Replace Legal-BERT with another model:

```python
trainer = ComplianceModelTrainer(
    model_name='bert-base-uncased',  # Standard BERT
    # model_name='nlpaueb/legal-bert-small-uncased',  # Smaller Legal-BERT
    num_labels=num_labels
)
```

### Configure Tesseract Path (Windows)

In `src/document_extractor.py`:

```python
extractor = DocumentExtractor(
    tesseract_path=r'C:\Program Files\Tesseract-OCR\tesseract.exe'
)
```

## 🐛 Troubleshooting

### Issue: "Model not trained yet"
**Solution**: Run `python model_trainer.py` first to train the model.

### Issue: "Could not extract text from PDF"
**Solution**: 
- Ensure PDF is not password-protected
- For scanned PDFs, use high-quality images
- Install additional PDF parsing libraries

### Issue: "Tesseract not found"
**Solution**: 
- Install Tesseract OCR for Windows
- Set the path in `document_extractor.py`
- Add Tesseract to system PATH

### Issue: CUDA out of memory
**Solution**: 
- Reduce batch size in training
- Use CPU instead: Set `device='cpu'`
- Use a smaller model variant

## 📈 Future Enhancements

1. **Statutory Reference Database**: Map each prediction to specific Sri Lankan statutes
2. **Multi-label Classification**: Identify multiple violations per clause
3. **Severity Scoring**: Quantify the severity of violations
4. **Recommendations**: Suggest compliant alternative clauses
5. **Multi-language Support**: Add Sinhala and Tamil support
6. **Advanced NLI**: Implement statute-as-premise, clause-as-hypothesis NLI

## 📚 Legal Domains Covered

- **Employment Law**: Shop and Office Employees Act, Industrial Disputes Act, Maternity Benefits Ordinance
- **Rental Law**: Rent Act
- **Consumer Protection**: Consumer Affairs Authority Act
- **General Civil Contracts**: Contract law principles

## 🤝 Contributing

This is a research component for:
**AI-Powered Legal Document Analyzer for Civil Litigation in Sri Lanka**

Supervisor instructions followed:
1. ✅ Created Excel files with legal/illegal clauses
2. ✅ Merged datasets for training
3. ✅ Implemented NLI-based compliance detection
4. ✅ Traffic-light classification system
5. ✅ PDF/Image upload and analysis

## 📄 License

This is a research project for academic purposes.

## 👤 Author

Chamathka - Component 4 Developer

## 📧 Support

For issues or questions, please refer to the research supervisor.

---

**Note**: This system is designed for research and educational purposes. For actual legal advice, always consult a qualified legal professional licensed in Sri Lanka.
