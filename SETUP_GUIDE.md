# 🚀 Complete Setup & Usage Guide

## Component 4: Automated Civil Compliance Auditor
### AI-Powered Legal Document Analyzer for Sri Lankan Civil Litigation

---

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Training the Model](#training-the-model)
4. [Running the Application](#running-the-application)
5. [Usage Examples](#usage-examples)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **Tesseract OCR** (for image processing) - [Download](https://github.com/UB-Mannheim/tesseract/wiki)

### System Requirements
- **RAM**: Minimum 8GB (16GB recommended for training)
- **Storage**: 5GB free space
- **GPU**: Optional (CUDA-compatible GPU speeds up training)

---

## Installation

### Step 1: Open PowerShell/Command Prompt
Navigate to your project directory:
```powershell
cd "c:\chamathka feature\Agreement-analyzer"
```

### Step 2: Create Virtual Environment
```powershell
python -m venv venv
```

### Step 3: Activate Virtual Environment
**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
.\venv\Scripts\activate.bat
```

### Step 4: Install Dependencies
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

⏱️ **This may take 5-10 minutes**

### Step 5: Install Tesseract OCR (Windows)
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to: `C:\Program Files\Tesseract-OCR\`
3. Add to System PATH:
   - Open Environment Variables
   - Add: `C:\Program Files\Tesseract-OCR\` to PATH

### Step 6: Verify Installation
```powershell
python test.py
```

✓ This will run system tests and verify all components.

---

## Training the Model

### Quick Training (Recommended)
```powershell
python run.py train
```

### Custom Training
```powershell
python run.py train --data "path/to/your/data.xlsx" --output "models/my_model"
```

### What Happens During Training?
1. ✓ Loads data from Excel file
2. ✓ Preprocesses and splits into train/test sets
3. ✓ Downloads Legal-BERT model (first time only)
4. ✓ Fine-tunes on your Sri Lankan legal data
5. ✓ Evaluates performance
6. ✓ Saves trained model

### Training Time
- **CPU Only**: 20-40 minutes
- **With GPU**: 5-15 minutes

### Expected Output
```
=========================================================
TRAINING COMPLETE!
=========================================================
Model saved to: models/compliance_model
Final Accuracy: 0.8750

Label distribution:
  legal: 150 samples
  illegal: 120 samples
```

---

## Running the Application

### Method 1: Quick Start (Web Interface)
```powershell
python run.py web
```

Then open your browser: **http://localhost:5000**

### Method 2: Custom Port
```powershell
python run.py web --port 8080 --debug
```

### Method 3: Command-Line Analysis
```powershell
python run.py analyze --document "path/to/contract.pdf" --output "report"
```

This generates:
- `report.json` - Machine-readable report
- `report.html` - Human-readable report

---

## Usage Examples

### Example 1: Web Interface Upload

1. **Start the server**:
   ```powershell
   python run.py web
   ```

2. **Open browser**: http://localhost:5000

3. **Upload contract**: Drag & drop PDF or click "Browse Files"

4. **View results**:
   - Summary statistics (Green/Yellow/Red counts)
   - Detailed clause analysis
   - Traffic-light classification
   - Confidence scores

5. **Download reports**: Click "Download JSON" or "Download HTML"

### Example 2: Analyze Employment Contract

```powershell
python run.py analyze --document "employment_agreement.pdf" --output "emp_report"
```

**Output:**
```
ANALYSIS RESULTS
=========================================================
Overall Status: REQUIRES REVIEW - Multiple ambiguous clauses

Total Clauses: 12
  🟢 Green (Legal): 7 (58.3%)
  🟡 Yellow (Ambiguous): 3 (25.0%)
  🔴 Red (Illegal): 2 (16.7%)

Reports saved:
  - emp_report.json
  - emp_report.html
```

### Example 3: Programmatic Usage

Create a Python script:
```python
# my_analysis.py
import sys
sys.path.insert(0, 'src')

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
analyzer = ComplianceAnalyzer('models/compliance_model')
report = analyzer.analyze_document(clauses)

# Print summary
summary = report['summary']
print(f"Green: {summary['green_clauses']}")
print(f"Yellow: {summary['yellow_clauses']}")
print(f"Red: {summary['red_clauses']}")

# Save reports
analyzer.save_report(report, 'my_report.json', format='json')
analyzer.save_report(report, 'my_report.html', format='html')
```

Run it:
```powershell
python my_analysis.py
```

### Example 4: Test Single Clause

```python
# test_clause.py
import sys
sys.path.insert(0, 'src')

from compliance_analyzer import ComplianceAnalyzer

analyzer = ComplianceAnalyzer('models/compliance_model')

# Legal clause
result = analyzer.analyze_clause(
    "The employee is entitled to 14 days of paid annual leave per year."
)
print(f"Result: {result['traffic_light']} - {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")

# Illegal clause
result = analyzer.analyze_clause(
    "The employer reserves the right to terminate employment without notice or compensation."
)
print(f"Result: {result['traffic_light']} - {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
```

---

## Troubleshooting

### Problem: "Model not found"
**Solution:**
```powershell
python run.py train
```
You need to train the model first.

---

### Problem: "No module named 'torch'"
**Solution:**
```powershell
pip install torch transformers
```
Reinstall dependencies.

---

### Problem: "Tesseract not found"
**Solution:**
1. Install Tesseract OCR
2. Add to PATH: `C:\Program Files\Tesseract-OCR\`
3. OR edit `src/document_extractor.py`:
```python
extractor = DocumentExtractor(
    tesseract_path=r'C:\Program Files\Tesseract-OCR\tesseract.exe'
)
```

---

### Problem: "CUDA out of memory"
**Solution 1** - Reduce batch size:
Edit `src/model_trainer.py`:
```python
trainer.train(
    train_dataset, test_dataset,
    epochs=5,
    batch_size=4,  # Reduce from 8 to 4
    learning_rate=2e-5
)
```

**Solution 2** - Use CPU only:
```powershell
set CUDA_VISIBLE_DEVICES=-1
python run.py train
```

---

### Problem: "Could not extract text from PDF"
**Solutions:**
1. Ensure PDF is not password-protected
2. For scanned PDFs, ensure good image quality
3. Try different PDF reader:
   ```powershell
   pip install pdfminer.six
   ```

---

### Problem: "Permission denied" when saving files
**Solution:**
Run PowerShell as Administrator or change output directory permissions.

---

### Problem: Slow training
**Solutions:**
1. **Use GPU**: Ensure CUDA is installed
2. **Reduce data**: Use subset of data for testing
3. **Reduce epochs**: Change to 2-3 epochs in `model_trainer.py`

---

## System Status Check

Check if everything is set up correctly:
```powershell
python run.py status
```

**Expected Output:**
```
SYSTEM STATUS
=========================================================

📁 Directories:
  ✓ src/
  ✓ data/
  ✓ models/
  ✓ uploads/
  ✓ outputs/
  ✓ templates/

📄 Data Files:
  ✓ data legal 1.xlsx
  ✓ data legal 2.xlsx
  ✓ data legal 3 merge.xlsx

🤖 Model:
  ✓ Trained models/compliance_model

📦 Dependencies:
  ✓ PyTorch 2.1.0
  ✓ Transformers 4.35.0
  ✓ Flask 3.0.0
  ✓ Pandas 2.1.3
```

---

## Command Reference

### Training
```powershell
# Basic training
python run.py train

# Custom data file
python run.py train --data "my_data.xlsx"

# Custom output directory
python run.py train --output "models/my_model"
```

### Web Application
```powershell
# Start server (default: port 5000)
python run.py web

# Custom port
python run.py web --port 8080

# Enable debug mode
python run.py web --debug

# Custom host
python run.py web --host 127.0.0.1 --port 8080
```

### Document Analysis
```powershell
# Analyze PDF
python run.py analyze --document "contract.pdf" --output "report"

# Analyze image
python run.py analyze --document "scanned_contract.jpg" --output "scan_report"
```

### System Check
```powershell
# Check system status
python run.py status

# Run tests
python test.py
```

---

## Performance Tips

### 1. Faster Training
- Use GPU (CUDA-enabled)
- Increase batch size if you have enough RAM
- Use smaller model: `bert-base-uncased` instead of Legal-BERT

### 2. Better Accuracy
- Collect more training data (500+ samples)
- Balance legal/illegal samples (50/50 ratio)
- Increase training epochs (10-15)
- Use Legal-BERT or domain-specific models

### 3. Faster Analysis
- Process multiple documents in parallel
- Cache model in memory (don't reload for each document)
- Use smaller max_length (256 instead of 512)

---

## Next Steps

1. ✓ **Collect More Data**: Add more Sri Lankan legal clauses
2. ✓ **Add Statutory References**: Link predictions to specific laws
3. ✓ **Multi-label Classification**: Identify multiple violations per clause
4. ✓ **Add Explanations**: Generate human-readable justifications
5. ✓ **Deploy to Server**: Host on cloud (AWS, Azure, Heroku)

---

## Support & Documentation

- **Full Documentation**: [README.md](README.md)
- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)
- **Project Structure**: [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)
- **This Guide**: SETUP_GUIDE.md

---

## Research Context

**Component**: 4 of 4
**Research Area**: AI-Powered Legal Document Analyzer for Civil Litigation in Sri Lanka
**Focus**: Automated legal compliance auditing using NLI-based detection
**Supervisor Instructions**: ✓ Implemented as directed

---

**Last Updated**: January 4, 2026
**Version**: 1.0.0
**Author**: Chamathka

---

## Quick Commands Cheatsheet

```powershell
# Setup
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Train
python run.py train

# Run
python run.py web

# Test
python test.py

# Analyze
python run.py analyze --document contract.pdf --output report

# Status
python run.py status
```

**🎉 You're all set! Start with: `python run.py train`**
