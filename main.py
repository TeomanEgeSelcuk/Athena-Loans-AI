"""
Main entry point for the loan underwriting agent.
"""
import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv
from underwriting_agent import UnderwritingAgent
from models import LoanApplication


def load_application_from_file(file_path: str) -> dict:
    """Load loan application from JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def main():
    """Main execution function."""
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key or api_key == 'your_api_key_here':
        print("❌ Error: OPENROUTER_API_KEY not set in .env file")
        print("Please create a .env file with your API key from https://openrouter.ai/keys")
        sys.exit(1)
    
    # Initialize agent
    print("🚀 Initializing Underwriting Agent...")
    policy_path = Path(__file__).parent / "loan_policy.pdf"
    
    if not policy_path.exists():
        print(f"❌ Error: Policy PDF not found at {policy_path}")
        sys.exit(1)
    
    agent = UnderwritingAgent(api_key=api_key, policy_pdf_path=str(policy_path))
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        # Process specific application file
        app_file = sys.argv[1]
        if not os.path.exists(app_file):
            print(f"❌ Error: Application file not found: {app_file}")
            sys.exit(1)
        
        print(f"\n📄 Processing application from: {app_file}")
        app_data = load_application_from_file(app_file)
        
        # Evaluate
        result = agent.evaluate_from_dict(app_data)
        
        # Print results
        print("\n" + "="*70)
        print("UNDERWRITING DECISION")
        print("="*70)
        print(f"\n✓ Applicant ID: {app_data['applicantId']}")
        print(f"✓ Decision: {result['decision'].upper()}")
        print(f"✓ Risk Level: {result['riskLevel'].upper()}")
        print(f"✓ DTI Ratio: {result['dtiRatio']:.2f}%")
        print(f"\n📝 Reasoning:\n{result['reasoning']}")
        
        if result.get('appliedRules'):
            print(f"\n📋 Applied Rules:")
            for rule in result['appliedRules']:
                print(f"  • {rule}")
        
        print("="*70 + "\n")
        
        # Save result
        output_file = f"decision_{app_data['applicantId']}.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"💾 Decision saved to: {output_file}\n")
        
    else:
        # Process all test applications in test_applications folder
        test_dir = Path(__file__).parent / "test_applications"
        
        if not test_dir.exists():
            print("❌ Error: No test_applications folder found and no file specified")
            print("Usage: python main.py <application_file.json>")
            sys.exit(1)
        
        app_files = list(test_dir.glob("*.json"))
        
        if not app_files:
            print("❌ Error: No application files found in test_applications/")
            sys.exit(1)
        
        print(f"\n📊 Processing {len(app_files)} test applications...\n")
        
        for app_file in app_files:
            print(f"\n{'='*70}")
            print(f"Processing: {app_file.name}")
            print('='*70)
            
            app_data = load_application_from_file(str(app_file))
            result = agent.evaluate_from_dict(app_data)
            
            print(f"\n✓ Applicant ID: {app_data['applicantId']}")
            print(f"✓ Decision: {result['decision'].upper()}")
            print(f"✓ Risk Level: {result['riskLevel'].upper()}")
            print(f"✓ DTI Ratio: {result['dtiRatio']:.2f}%")
            print(f"\n📝 Reasoning:\n{result['reasoning'][:200]}...")
            
            # Save result
            output_file = f"decision_{app_data['applicantId']}.json"
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Decision saved to: {output_file}")
        
        print(f"\n\n✅ Processed all {len(app_files)} applications successfully!\n")


if __name__ == "__main__":
    main()
