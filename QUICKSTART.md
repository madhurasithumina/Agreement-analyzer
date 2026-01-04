# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
cd "c:\chamathka feature\Agreement-analyzer"
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Train the Model
```bash
cd src
python model_trainer.py
```
⏱️ Training takes 10-30 minutes depending on your hardware.

### Step 3: Run the Application
```bash
python app.py
```
🌐 Open browser: http://localhost:5000

### Step 4: Upload & Analyze
1. Drag & drop your contract PDF
2. Wait for analysis
3. View traffic-light results
4. Download reports

## 📊 Understanding the Results

### Traffic Light System
- 🟢 **GREEN**: Clause is legal and compliant
- 🟡 **YELLOW**: Ambiguous - requires legal review
- 🔴 **RED**: Illegal - violates Sri Lankan law

### Confidence Score
- **> 85%**: High confidence
- **70-85%**: Medium confidence
- **< 70%**: Low confidence (review recommended)

## 🎯 Testing the System

Use the test clause analyzer:
```bash
cd src
python
```

```python
from compliance_analyzer import ComplianceAnalyzer

analyzer = ComplianceAnalyzer('../models/compliance_model')

# Test legal clause
result = analyzer.analyze_clause(
    "The employee is entitled to 14 days of paid annual leave per year."
)
print(f"Result: {result['traffic_light']}")

# Test illegal clause
result = analyzer.analyze_clause(
    "The employer may terminate employment without notice or reason."
)
print(f"Result: {result['traffic_light']}")
```

## 💡 Tips

1. **For scanned documents**: Install Tesseract OCR
2. **Slow training?**: Use smaller batch size (4 or 8)
3. **CUDA errors?**: Add `device='cpu'` in model_trainer.py
4. **Better results?**: Collect more training data

## 🆘 Common Issues

**"Model not found"**
→ Run `python model_trainer.py` first

**"Tesseract not found"**
→ Install from: https://github.com/UB-Mannheim/tesseract/wiki

**"Out of memory"**
→ Reduce batch_size to 4 in model_trainer.py

---

For detailed documentation, see [README.md](README.md)
