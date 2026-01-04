"""
Test script for Civil Compliance Auditor
Tests individual components before full integration
"""

import sys
import os
sys.path.insert(0, 'src')

def test_data_processor():
    """Test data processing module."""
    print("\n" + "=" * 60)
    print("TEST 1: Data Processor")
    print("=" * 60)
    
    try:
        from data_processor import DataProcessor
        
        # Check if data file exists
        data_path = "data legal 3 merge.xlsx"
        if not os.path.exists(data_path):
            print(f"⚠ Warning: Data file not found: {data_path}")
            return False
        
        processor = DataProcessor(data_path)
        df = processor.load_data()
        
        print(f"✓ Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
        print(f"✓ Columns: {df.columns.tolist()}")
        
        X_train, X_test, y_train, y_test = processor.preprocess_data()
        print(f"✓ Data split: {len(X_train)} train, {len(X_test)} test samples")
        print(f"✓ Labels: {processor.get_label_names()}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_document_extractor():
    """Test document extraction module."""
    print("\n" + "=" * 60)
    print("TEST 2: Document Extractor")
    print("=" * 60)
    
    try:
        from document_extractor import DocumentExtractor
        
        extractor = DocumentExtractor()
        print("✓ DocumentExtractor initialized")
        print(f"✓ Supported formats: {extractor.supported_formats}")
        
        # Create a test text file
        test_file = "test_document.txt"
        with open(test_file, 'w') as f:
            f.write("This is a test contract clause.")
        
        print(f"✓ Test file created: {test_file}")
        
        # Clean up
        os.remove(test_file)
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_clause_extractor():
    """Test clause extraction module."""
    print("\n" + "=" * 60)
    print("TEST 3: Clause Extractor")
    print("=" * 60)
    
    try:
        from clause_extractor import ClauseExtractor
        
        extractor = ClauseExtractor()
        
        sample_text = """
        EMPLOYMENT AGREEMENT
        
        1. Term of Employment
        The Employee shall be employed for a period of 2 years from the date of commencement.
        
        2. Salary and Benefits
        The Employee shall receive a monthly salary of Rs. 50,000.
        
        3. Termination
        The Employer may terminate this agreement with 30 days notice.
        """
        
        clauses = extractor.extract_clauses(sample_text)
        
        print(f"✓ ClauseExtractor initialized")
        print(f"✓ Extracted {len(clauses)} clauses from sample text")
        
        if clauses:
            print(f"✓ First clause: {clauses[0]['text'][:50]}...")
        
        summary = extractor.get_clause_summary(clauses)
        print(f"✓ Clause summary: {summary}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_model_availability():
    """Test if trained model is available."""
    print("\n" + "=" * 60)
    print("TEST 4: Model Availability")
    print("=" * 60)
    
    model_path = "models/compliance_model"
    model_file = os.path.join(model_path, "pytorch_model.bin")
    
    if os.path.exists(model_file):
        print(f"✓ Trained model found at: {model_path}")
        
        try:
            from compliance_analyzer import ComplianceAnalyzer
            analyzer = ComplianceAnalyzer(model_path)
            print(f"✓ ComplianceAnalyzer loaded successfully")
            print(f"✓ Labels: {analyzer.label_names}")
            
            # Test single clause
            test_clause = "The employee is entitled to 14 days of paid annual leave."
            result = analyzer.analyze_clause(test_clause)
            
            print(f"\n✓ Test clause analyzed:")
            print(f"  Clause: {test_clause}")
            print(f"  Prediction: {result['prediction']}")
            print(f"  Traffic Light: {result['traffic_light']}")
            print(f"  Confidence: {result['confidence']:.2%}")
            
            return True
        except Exception as e:
            print(f"✗ Error loading model: {str(e)}")
            return False
    else:
        print(f"⚠ Warning: Model not found at {model_path}")
        print("  Run 'python run.py train' to train the model first")
        return False


def test_flask_app():
    """Test Flask application setup."""
    print("\n" + "=" * 60)
    print("TEST 5: Flask Application")
    print("=" * 60)
    
    try:
        from app import app
        
        print(f"✓ Flask app initialized")
        print(f"✓ Upload folder: {app.config['UPLOAD_FOLDER']}")
        print(f"✓ Output folder: {app.config['OUTPUT_FOLDER']}")
        print(f"✓ Model path: {app.config['MODEL_PATH']}")
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("CIVIL COMPLIANCE AUDITOR - SYSTEM TESTS")
    print("=" * 70)
    
    tests = [
        ("Data Processor", test_data_processor),
        ("Document Extractor", test_document_extractor),
        ("Clause Extractor", test_clause_extractor),
        ("Model Availability", test_model_availability),
        ("Flask Application", test_flask_app),
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All tests passed! System is ready.")
    else:
        print("\n⚠ Some tests failed. Please check the errors above.")
    
    print("=" * 70)


if __name__ == '__main__':
    run_all_tests()
