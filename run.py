"""
Main execution script for the Civil Compliance Auditor
Provides command-line interface for training and running the application
"""

import argparse
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


def train_model(args):
    """Train the compliance model."""
    print("=" * 70)
    print("TRAINING CIVIL COMPLIANCE AUDITOR MODEL")
    print("=" * 70)
    
    from src.model_trainer import train_compliance_model
    
    data_path = args.data if args.data else "data legal 3 merge.xlsx"
    output_dir = args.output if args.output else "models/compliance_model"
    
    print(f"\nData file: {data_path}")
    print(f"Output directory: {output_dir}")
    print("\nStarting training...\n")
    
    try:
        trainer, metrics = train_compliance_model(data_path, output_dir)
        print("\n" + "=" * 70)
        print("✓ TRAINING COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print(f"Model saved to: {output_dir}")
        print(f"Final Accuracy: {metrics['accuracy']:.4f}")
    except Exception as e:
        print(f"\n✗ Error during training: {str(e)}")
        sys.exit(1)


def run_web_app(args):
    """Run the Flask web application."""
    print("=" * 70)
    print("STARTING CIVIL COMPLIANCE AUDITOR WEB APPLICATION")
    print("=" * 70)
    
    from src.app import app, init_analyzer
    
    # Initialize analyzer
    print("\nInitializing compliance analyzer...")
    model_available = init_analyzer()
    
    if not model_available:
        print("\n⚠ WARNING: Model not found!")
        print("Please train the model first by running:")
        print("  python run.py train\n")
        
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    # Configure app
    port = args.port if args.port else 5000
    host = args.host if args.host else '0.0.0.0'
    debug = args.debug
    
    print(f"\nStarting server on http://{host}:{port}")
    print("Press CTRL+C to stop\n")
    
    app.run(debug=debug, host=host, port=port)


def analyze_document(args):
    """Analyze a single document from command line."""
    print("=" * 70)
    print("ANALYZING DOCUMENT")
    print("=" * 70)
    
    from src.document_extractor import DocumentExtractor
    from src.clause_extractor import ClauseExtractor
    from src.compliance_analyzer import ComplianceAnalyzer
    
    # Check model
    model_path = "models/compliance_model"
    if not os.path.exists(model_path):
        print(f"\n✗ Error: Model not found at {model_path}")
        print("Please train the model first by running:")
        print("  python run.py train\n")
        sys.exit(1)
    
    # Check document
    if not os.path.exists(args.document):
        print(f"\n✗ Error: Document not found: {args.document}")
        sys.exit(1)
    
    print(f"\nDocument: {args.document}")
    print(f"Output: {args.output}\n")
    
    try:
        # Extract text
        print("Step 1: Extracting text...")
        extractor = DocumentExtractor()
        text = extractor.extract_text(args.document)
        print(f"  ✓ Extracted {len(text)} characters")
        
        # Extract clauses
        print("\nStep 2: Extracting clauses...")
        clause_extractor = ClauseExtractor()
        clauses = clause_extractor.extract_clauses(text)
        print(f"  ✓ Found {len(clauses)} clauses")
        
        # Analyze compliance
        print("\nStep 3: Analyzing compliance...")
        analyzer = ComplianceAnalyzer(model_path)
        report = analyzer.analyze_document(clauses)
        print(f"  ✓ Analysis complete")
        
        # Save reports
        print("\nStep 4: Generating reports...")
        analyzer.save_report(report, args.output + '.json', format='json')
        analyzer.save_report(report, args.output + '.html', format='html')
        
        # Display summary
        summary = report['summary']
        print("\n" + "=" * 70)
        print("ANALYSIS RESULTS")
        print("=" * 70)
        print(f"Overall Status: {summary['overall_status']}")
        print(f"\nTotal Clauses: {report['total_clauses']}")
        print(f"  🟢 Green (Legal): {summary['green_clauses']} ({summary['green_percentage']:.1f}%)")
        print(f"  🟡 Yellow (Ambiguous): {summary['yellow_clauses']} ({summary['yellow_percentage']:.1f}%)")
        print(f"  🔴 Red (Illegal): {summary['red_clauses']} ({summary['red_percentage']:.1f}%)")
        print(f"\nReports saved:")
        print(f"  - {args.output}.json")
        print(f"  - {args.output}.html")
        print("\n✓ Analysis complete!")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)


def check_status(args):
    """Check system status."""
    print("=" * 70)
    print("SYSTEM STATUS")
    print("=" * 70)
    
    # Check directories
    print("\n📁 Directories:")
    dirs = ['src', 'data', 'models', 'uploads', 'outputs', 'templates']
    for dir_name in dirs:
        exists = os.path.exists(dir_name)
        status = "✓" if exists else "✗"
        print(f"  {status} {dir_name}/")
    
    # Check data files
    print("\n📄 Data Files:")
    data_files = [
        'data legal 1.xlsx',
        'data legal 2.xlsx',
        'data legal 3 merge.xlsx'
    ]
    for file_name in data_files:
        exists = os.path.exists(file_name)
        status = "✓" if exists else "✗"
        print(f"  {status} {file_name}")
    
    # Check model
    print("\n🤖 Model:")
    model_path = "models/compliance_model"
    model_exists = os.path.exists(os.path.join(model_path, 'pytorch_model.bin'))
    status = "✓ Trained" if model_exists else "✗ Not trained"
    print(f"  {status} {model_path}")
    
    # Check dependencies
    print("\n📦 Dependencies:")
    try:
        import torch
        print(f"  ✓ PyTorch {torch.__version__}")
    except:
        print("  ✗ PyTorch not installed")
    
    try:
        import transformers
        print(f"  ✓ Transformers {transformers.__version__}")
    except:
        print("  ✗ Transformers not installed")
    
    try:
        import flask
        print(f"  ✓ Flask {flask.__version__}")
    except:
        print("  ✗ Flask not installed")
    
    try:
        import pandas
        print(f"  ✓ Pandas {pandas.__version__}")
    except:
        print("  ✗ Pandas not installed")
    
    print("\n" + "=" * 70)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Civil Compliance Auditor - AI-Powered Legal Document Analyzer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Train the model
  python run.py train
  
  # Run web application
  python run.py web
  
  # Analyze a document
  python run.py analyze --document contract.pdf --output report
  
  # Check system status
  python run.py status
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Train command
    train_parser = subparsers.add_parser('train', help='Train the compliance model')
    train_parser.add_argument('--data', help='Path to training data Excel file')
    train_parser.add_argument('--output', help='Output directory for model')
    
    # Web command
    web_parser = subparsers.add_parser('web', help='Run web application')
    web_parser.add_argument('--host', default='0.0.0.0', help='Host address')
    web_parser.add_argument('--port', type=int, default=5000, help='Port number')
    web_parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze a document')
    analyze_parser.add_argument('--document', required=True, help='Path to document (PDF/image)')
    analyze_parser.add_argument('--output', default='report', help='Output path for reports')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Check system status')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if args.command == 'train':
        train_model(args)
    elif args.command == 'web':
        run_web_app(args)
    elif args.command == 'analyze':
        analyze_document(args)
    elif args.command == 'status':
        check_status(args)


if __name__ == '__main__':
    main()
