"""
Data models for loan application and underwriting decision.
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class LoanApplication(BaseModel):
    """Loan application data model."""
    applicantId: str = Field(..., description="Unique applicant identifier")
    requestedAmount: float = Field(..., description="Loan amount requested")
    annualIncome: float = Field(..., description="Annual income in dollars")
    monthlyDebt: float = Field(..., description="Monthly debt payments")
    creditScore: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    employmentMonths: int = Field(..., ge=0, description="Months of employment")
    isFirstTimeBuyer: bool = Field(default=False, description="First-time homebuyer status")
    isSelfEmployed: bool = Field(default=False, description="Self-employment status")

    def calculate_dti(self) -> float:
        """Calculate debt-to-income ratio as a percentage."""
        monthly_income = self.annualIncome / 12
        return (self.monthlyDebt / monthly_income) * 100 if monthly_income > 0 else 0


class UnderwritingDecision(BaseModel):
    """Underwriting decision output model."""
    decision: str = Field(..., description="Approval decision: 'approved' or 'denied'")
    reasoning: str = Field(..., description="Detailed reasoning for the decision")
    riskLevel: str = Field(..., description="Risk level: 'low', 'medium', or 'high'")
    appliedRules: Optional[List[str]] = Field(default=None, description="List of rules applied")
    dtiRatio: Optional[float] = Field(default=None, description="Calculated DTI ratio")
