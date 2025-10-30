#!/usr/bin/env python
"""
Setup helper script to guide users through the configuration process.
"""
import os
import sys
from pathlib import Path

def check_env_file():
    """Check if .env file exists and is configured."""
    env_path = Path('.env')
    
    if not env_path.exists():
        return False, "File .env does not exist"
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    if 'your_api_key_here' in content:
        return False, "API key not configured (still has placeholder)"
    
    if 'OPENROUTER_API_KEY=' not in content:
        return False, "OPENROUTER_API_KEY not found in .env"
    
    # Check if there's a value after the equals sign
    for line in content.split('\n'):
        if line.startswith('OPENROUTER_API_KEY='):
            key = line.split('=', 1)[1].strip()
            if key and key != 'your_api_key_here':
                return True, f"API key configured"
    
    return False, "OPENROUTER_API_KEY has no value"

def check_pdf():
    """Check if loan policy PDF exists."""
    pdf_path = Path('loan_policy.pdf')
    return pdf_path.exists()

def check_test_apps():
    """Check if test applications exist."""
    test_dir = Path('test_applications')
    if not test_dir.exists():
        return False, 0
    
    json_files = list(test_dir.glob('*.json'))
    return True, len(json_files)

def main():
    """Run setup checks."""
    print("="*70)
    print(" ATHENA UNDERWRITING AGENT - SETUP CHECK")
    print("="*70)
    print()
    
    all_good = True
    
    # Check 1: Environment file
    env_ok, env_msg = check_env_file()
    if env_ok:
        print("✅ Environment file: " + env_msg)
    else:
        print("❌ Environment file: " + env_msg)
        print("   → Copy .env.example to .env and add your API key")
        print("   → Get key from: https://openrouter.ai/keys")
        all_good = False
    
    # Check 2: PDF file
    print()
    if check_pdf():
        print("✅ Policy PDF: loan_policy.pdf found")
    else:
        print("❌ Policy PDF: loan_policy.pdf not found")
        all_good = False
    
    # Check 3: Test applications
    print()
    test_ok, test_count = check_test_apps()
    if test_ok:
        print(f"✅ Test applications: {test_count} files found")
    else:
        print("⚠️  Test applications: No test_applications folder found")
        print("   → You can still test with custom JSON files")
    
    # Check 4: Python packages
    print()
    try:
        from langchain_openai import ChatOpenAI
        from pypdf import PdfReader
        import pydantic
        from dotenv import load_dotenv
        print("✅ Python packages: All required packages installed")
    except ImportError as e:
        print(f"❌ Python packages: Missing package - {str(e)}")
        print("   → Run: pip install -r requirements.txt")
        all_good = False
    
    # Summary
    print()
    print("="*70)
    if all_good:
        print("🎉 Setup complete! You're ready to run the agent.")
        print()
        print("To get started:")
        print("  1. Run demo (no API key needed): python demo.py")
        print("  2. Run full agent: python main.py")
        print("  3. Run on specific file: python main.py test_applications/app_medium_risk_approved.json")
    else:
        print("⚠️  Setup incomplete. Please address the issues above.")
        print()
        print("Quick setup:")
        print("  1. Copy .env.example to .env")
        print("  2. Get API key from https://openrouter.ai/keys")
        print("  3. Add key to .env file: OPENROUTER_API_KEY=your_key")
        print("  4. Run this script again to verify")
        print()
        print("Or run the demo without API key: python demo.py")
    print("="*70)
    print()

if __name__ == "__main__":
    main()
