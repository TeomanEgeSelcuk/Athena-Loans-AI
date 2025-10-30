"""
Deterministic rule engine that enforces loan policy criteria.
This engine makes all approval/denial decisions based on explicit policy rules.
"""
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class RuleApplication:
    """Represents an applied policy rule."""
    rule: str
    passed: bool
    detail: str


def calculate_dti(annual_income: float, monthly_debt: float) -> float:
    """
    Calculate debt-to-income ratio as percentage.
    
    Args:
        annual_income: Annual income in dollars
        monthly_debt: Monthly debt payments in dollars
        
    Returns:
        float: DTI as percentage (0-100+)
    """
    if annual_income <= 0:
        return 100.0
    return (monthly_debt * 12) / annual_income * 100


def evaluate_application(
    credit_score: int,
    annual_income: float,
    monthly_debt: float,
    employment_months: int,
    is_first_time_buyer: bool,
    is_self_employed: bool
) -> Dict:
    """
    Evaluate loan application using deterministic rules from policy.
    
    Returns:
        dict: {
            "decision": "approved" | "denied",
            "riskLevel": "low" | "medium" | "high",
            "reasons": List[str],
            "appliedRules": List[str],
            "dtiRatio": float
        }
    """
    reasons = []
    applied_rules = []
    dti = calculate_dti(annual_income, monthly_debt)
    
    # AUTOMATIC DENIALS - Check first
    if credit_score < 600:
        return {
            "decision": "denied",
            "riskLevel": "high",
            "reasons": ["Credit score below 600 (automatic denial per policy)."],
            "appliedRules": ["Automatic Denial: Credit score < 600"],
            "dtiRatio": dti
        }
    
    if annual_income < 35000:
        return {
            "decision": "denied",
            "riskLevel": "high",
            "reasons": ["Annual income below $35,000 minimum requirement (automatic denial)."],
            "appliedRules": ["Minimum Income Requirement: $35,000"],
            "dtiRatio": dti
        }
    
    # DETERMINE RISK TIER based on credit score
    if credit_score >= 720:
        risk_level = "low"
        base_dti_limit = 40.0
        min_employment = 12
        applied_rules.append("Risk Tier: Low (credit score ≥ 720)")
        applied_rules.append("DTI Limit: 40% for low-risk applicants")
        applied_rules.append("Employment Requirement: 12 months minimum")
        
    elif 650 <= credit_score <= 719:
        risk_level = "medium"
        base_dti_limit = 30.0
        min_employment = 12  # Policy states 12 months general minimum
        applied_rules.append("Risk Tier: Medium (credit score 650-719)")
        applied_rules.append("DTI Limit: 30% for medium-risk applicants")
        applied_rules.append("Employment Requirement: 12 months minimum")
        
    else:  # credit_score < 650
        risk_level = "high"
        min_employment = 12
        applied_rules.append("Risk Tier: High (credit score < 650)")
        
        # High risk requires special income threshold
        if annual_income > 150000:
            base_dti_limit = 25.0
            applied_rules.append("High-risk with income > $150k: DTI limit 25%")
        else:
            # High risk with income ≤ 150k is automatic denial
            return {
                "decision": "denied",
                "riskLevel": "high",
                "reasons": ["High-risk applicant (credit score < 650) with income ≤ $150,000 (automatic denial per policy)."],
                "appliedRules": applied_rules + ["High-Risk Income Rule: Requires income > $150k"],
                "dtiRatio": dti
            }
    
    # SPECIAL CASES - Modify limits
    adjusted_dti_limit = base_dti_limit
    
    if is_first_time_buyer:
        adjusted_dti_limit += 5.0
        applied_rules.append("First-Time Buyer Adjustment: +5% DTI leniency applied")
        reasons.append(f"First-time homebuyer: DTI limit adjusted from {base_dti_limit}% to {adjusted_dti_limit}%")
    
    if is_self_employed:
        min_employment = 24
        applied_rules.append("Self-Employed Requirement: 24 months employment history required")
        if employment_months < 24:
            return {
                "decision": "denied",
                "riskLevel": risk_level,
                "reasons": [f"Self-employed applicants require 24 months employment history (has {employment_months} months)."],
                "appliedRules": applied_rules,
                "dtiRatio": dti
            }
    
    # EMPLOYMENT VERIFICATION
    if employment_months < min_employment:
        return {
            "decision": "denied",
            "riskLevel": risk_level,
            "reasons": [f"Insufficient employment history: {employment_months} months (requires {min_employment} months for {risk_level}-risk tier)."],
            "appliedRules": applied_rules,
            "dtiRatio": dti
        }
    
    reasons.append(f"Employment history: {employment_months} months (meets {min_employment}-month requirement)")
    
    # DTI EVALUATION
    if dti <= adjusted_dti_limit:
        # Within limit - APPROVED
        reasons.append(f"DTI {dti:.2f}% is within {adjusted_dti_limit}% limit for {risk_level}-risk tier")
        return {
            "decision": "approved",
            "riskLevel": risk_level,
            "reasons": reasons,
            "appliedRules": applied_rules,
            "dtiRatio": dti
        }
    
    elif dti <= adjusted_dti_limit + 2.0:
        # Borderline case (within 2% over limit) - APPROVED with conditions
        reasons.append(f"DTI {dti:.2f}% is borderline (within 2% of {adjusted_dti_limit}% limit) - approved with conditions/manager review")
        applied_rules.append("Borderline Case: DTI within 2% over limit - conditional approval")
        return {
            "decision": "approved",
            "riskLevel": risk_level,
            "reasons": reasons,
            "appliedRules": applied_rules,
            "dtiRatio": dti
        }
    
    elif dti > adjusted_dti_limit + 5.0:
        # Exceeds by more than 5% - AUTOMATIC DENIAL
        reasons.append(f"DTI {dti:.2f}% exceeds {risk_level}-risk limit by more than 5% (automatic denial per policy)")
        applied_rules.append("Automatic Denial: DTI exceeds limit by > 5%")
        return {
            "decision": "denied",
            "riskLevel": risk_level,
            "reasons": reasons,
            "appliedRules": applied_rules,
            "dtiRatio": dti
        }
    
    else:
        # Exceeds limit but by less than 5% - DENIED
        reasons.append(f"DTI {dti:.2f}% exceeds {adjusted_dti_limit}% limit for {risk_level}-risk tier")
        return {
            "decision": "denied",
            "riskLevel": risk_level,
            "reasons": reasons,
            "appliedRules": applied_rules,
            "dtiRatio": dti
        }
