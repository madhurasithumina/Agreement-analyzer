# Project Structure

```
Agreement-analyzer/
│
├── 📁 src/                           # Source code
│   ├── data_processor.py             # Loads & preprocesses Excel data
│   ├── document_extractor.py         # Extracts text from PDF/images
│   ├── clause_extractor.py           # Segments contracts into clauses
│   ├── model_trainer.py              # Trains Legal-BERT classifier
│   ├── compliance_analyzer.py        # Analyzes clauses & generates reports
│   └── app.py                        # Flask web application
│
├── 📁 data/
│   ├── raw/                          # Original data files
│   └── processed/                    # Preprocessed training data
│       ├── train_data.csv
│       ├── test_data.csv
│       └── label_mapping.csv
│
├── 📁 models/
│   └── compliance_model/             # Trained model directory
│       ├── pytorch_model.bin         # Model weights
│       ├── config.json               # Model configuration
│       ├── tokenizer_config.json     # Tokenizer settings
│       └── model_info.json           # Training metadata
│
├── 📁 uploads/                       # User-uploaded documents
│
├── 📁 outputs/                       # Generated reports
│   ├── report_20240104_143522.json
│   └── report_20240104_143522.html
│
├── 📁 templates/
│   └── index.html                    # Web interface template
│
├── 📁 static/                        # Static files (CSS, JS, images)
│
├── 📄 Data Files
│   ├── data legal 1.xlsx             # Legal clauses dataset
│   ├── data legal 2.xlsx             # Illegal clauses dataset
│   └── data legal 3 merge.xlsx       # Merged training dataset
│
├── 📄 Configuration
│   ├── requirements.txt              # Python dependencies
│   ├── README.md                     # Full documentation
│   ├── QUICKSTART.md                 # Quick start guide
│   └── PROJECT_STRUCTURE.md          # This file
│
└── 📁 venv/                          # Virtual environment (created)
```

## 📋 Module Descriptions

### Core Modules

**data_processor.py**
- Loads Excel training data
- Cleans and normalizes text
- Splits into train/test sets
- Encodes labels
- Saves processed data

**document_extractor.py**
- Extracts text from PDFs (pdfplumber, PyPDF2)
- Performs OCR on images (Tesseract)
- Supports multiple formats (PDF, PNG, JPG)
- Handles scanned documents

**clause_extractor.py**
- Segments contracts into clauses
- Uses numbering patterns (1., 1.1, etc.)
- Semantic segmentation
- Identifies clause headers
- Filters short/invalid clauses

**model_trainer.py**
- Loads Legal-BERT model
- Fine-tunes on Sri Lankan legal data
- Implements early stopping
- Evaluates model performance
- Saves trained model

**compliance_analyzer.py**
- Loads trained model
- Analyzes individual clauses
- Generates traffic-light classification
- Creates compliance reports (JSON, HTML)
- Calculates summary statistics

**app.py**
- Flask web server
- Handles file uploads
- Orchestrates analysis pipeline
- Serves web interface
- Provides download endpoints

## 🔄 Data Flow

```
User Upload (PDF/Image)
    ↓
Document Extractor → Extract Text
    ↓
Clause Extractor → Segment into Clauses
    ↓
Compliance Analyzer → Classify Each Clause
    ↓
Report Generator → JSON & HTML Reports
    ↓
User Downloads / Views Results
```

## 🎯 Training Pipeline

```
Excel Data (data legal 3 merge.xlsx)
    ↓
Data Processor → Clean & Split
    ↓
PyTorch Datasets → Tokenize
    ↓
Legal-BERT Model → Fine-tune
    ↓
Trained Model → Save to models/
    ↓
Evaluation Metrics → model_info.json
```

## 📊 File Formats

### Input Data (Excel)
```
clause                                          | label
The employee shall receive paid leave...        | legal
The employer may terminate without notice...    | illegal
```

### Processed Data (CSV)
```
text                                            | label
The employee shall receive paid leave...        | 0
The employer may terminate without notice...    | 1
```

### Model Output (JSON)
```json
{
  "analysis_date": "2024-01-04 14:35:22",
  "total_clauses": 15,
  "summary": {
    "green_clauses": 8,
    "yellow_clauses": 5,
    "red_clauses": 2,
    "overall_status": "REQUIRES REVIEW"
  },
  "clause_analyses": [...]
}
```

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, Flask
- **ML/NLP**: PyTorch, Transformers (Hugging Face), Legal-BERT
- **Data Processing**: Pandas, NumPy, Scikit-learn
- **Document Parsing**: PyPDF2, pdfplumber, Pytesseract
- **Frontend**: HTML5, CSS3, JavaScript
- **Reports**: JSON, HTML

## 📦 Key Dependencies

- `torch` - Deep learning framework
- `transformers` - Hugging Face models
- `flask` - Web framework
- `pandas` - Data manipulation
- `PyPDF2, pdfplumber` - PDF processing
- `pytesseract` - OCR
- `scikit-learn` - ML utilities

---

Last Updated: January 4, 2026
