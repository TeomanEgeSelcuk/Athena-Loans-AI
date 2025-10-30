"""
Demo script to showcase the underwriting agent functionality.
This script demonstrates the deterministic rules engine without requiring an API key.
"""
import json
from models import LoanApplication
from rules import evaluate_application

def print_header(title):
    """Print a formatted header."""
    print("\n" + "="*70)
    print(f" {title}")
    print("="*70 + "\n")

def print_application(app_data):
    """Print formatted application data."""
    dti = (app_data['monthlyDebt'] / (app_data['annualIncome'] / 12)) * 100
    
    print(f"📋 Application ID: {app_data['applicantId']}")
    print(f"💰 Requested Amount: ${app_data['requestedAmount']:,.2f}")
    print(f"💵 Annual Income: ${app_data['annualIncome']:,.2f}")
    print(f"💳 Monthly Debt: ${app_data['monthlyDebt']:,.2f}")
    print(f"📊 Credit Score: {app_data['creditScore']}")
    print(f"📅 Employment: {app_data['employmentMonths']} months")
    print(f"🏠 First-time Buyer: {'Yes' if app_data['isFirstTimeBuyer'] else 'No'}")
    print(f"💼 Self-Employed: {'Yes' if app_data['isSelfEmployed'] else 'No'}")
    print(f"📈 Calculated DTI: {dti:.2f}%")

def simulate_decision(app_data):
    """Use the actual deterministic rules engine to evaluate."""
    result = evaluate_application(
        credit_score=app_data['creditScore'],
        annual_income=app_data['annualIncome'],
        monthly_debt=app_data['monthlyDebt'],
        employment_months=app_data['employmentMonths'],
        is_first_time_buyer=app_data['isFirstTimeBuyer'],
        is_self_employed=app_data['isSelfEmployed']
    )
    
    print("\n🤖 Deterministic Rules Engine Analysis:")
    print("-" * 70)
    
    for rule in result['appliedRules']:
        print(f"✓ {rule}")
    
    print()
    for reason in result['reasons']:
        print(f"  {reason}")
    
    return result['decision'].upper()

def main():
    """Run the demo."""
    print_header("🏦 ATHENA UNDERWRITING AGENT - DEMO")
    
    print("This demo shows the deterministic rules engine that powers the underwriting agent.")
    print("The rules engine makes all approval/denial decisions based on explicit policy criteria.")
    print("The LLM (via OpenRouter) is used to generate human-readable explanations.")
    print("\nTo run the full agent with LLM reasoning, you need an OpenRouter API key.")
    print("See QUICKSTART.md for setup instructions.")
    
    # Load and demo a few applications
    test_cases = [
        "test_applications/app_medium_risk_approved.json",
        "test_applications/app_low_risk_approved.json",
        "test_applications/app_high_risk_denied.json",
    ]
    
    for test_file in test_cases:
        try:
            with open(test_file, 'r') as f:
                app_data = json.load(f)
            
            print_header(f"Application: {test_file.split('/')[-1]}")
            print_application(app_data)
            decision = simulate_decision(app_data)
            
            print("\n" + "="*70)
            print(f"🎯 DECISION: {decision}")
            print("="*70)
            
            input("\nPress Enter to see next application...\n")
            
        except FileNotFoundError:
            print(f"❌ Test file not found: {test_file}")
            continue
    
    print_header("Demo Complete!")
    print("What you just saw:")
    print("• Deterministic rules engine that enforces all policy criteria")
    print("• Automatic denials for hard requirements")
    print("• Risk tier classification based on credit score")
    print("• DTI limits with special case handling")
    print()
    print("To run the full AI-powered agent with LLM reasoning:")
    print("1. Get a free API key: https://openrouter.ai/keys")
    print("2. Create .env file with your key")
    print("3. Run: python main.py")
    print("\nSee README.md for full documentation.\n")

if __name__ == "__main__":
    main()
