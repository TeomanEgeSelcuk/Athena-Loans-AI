"""
LLM-powered underwriting agent using LangChain + OpenRouter.
Uses deterministic rules engine for decisions, LLM for reasoning and policy grounding.
"""
import os
import json
import re
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from models import LoanApplication, UnderwritingDecision
from pdf_parser import PolicyParser
from rules import evaluate_application


class UnderwritingAgent:
    """AI agent for automated loan underwriting using deterministic rules + LLM reasoning."""
    
    def __init__(self, api_key: str, policy_pdf_path: str, model: str = None):
        """
        Initialize the underwriting agent.
        
        Args:
            api_key: OpenRouter API key
            policy_pdf_path: Path to loan policy PDF
            model: Optional model name (defaults to claude-3.5-sonnet)
        """
        self.api_key = api_key
        self.model_name = model or os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
        
        # Parse policy document
        self.policy_parser = PolicyParser(policy_pdf_path)
        self.policy_text = self.policy_parser.extract_text()
        
        # Extract key policy sections for grounding
        self.policy_snippets = self._extract_policy_snippets(self.policy_text)
        
        # Initialize LangChain LLM
        self.llm = ChatOpenAI(
            api_key=api_key,
            model=self.model_name,
            base_url="https://openrouter.ai/api/v1",
            temperature=0
        )
        
        # Define prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system",
             "You are an expert loan underwriting explainer. Given the application summary, "
             "the matched rules from a deterministic policy engine, and the final decision, "
             "write a concise, professional rationale grounded ONLY in the provided policy snippets. "
             "Your reasoning should explain WHY the decision was made by citing specific policy rules. "
             "Output strictly valid JSON with keys: decision, reasoning, riskLevel, appliedRules. "
             "The 'reasoning' should be a clear, paragraph-format explanation suitable for an applicant."),
            ("user",
             "APPLICATION DATA:\n{application}\n\n"
             "POLICY EXCERPTS:\n{snippets}\n\n"
             "DETERMINISTIC ENGINE OUTPUT:\n{engine_output}\n\n"
             "Generate a professional explanation as JSON.")
        ])
        
        print(f"✓ Policy document loaded ({len(self.policy_text)} characters)")
        print(f"✓ Using model: {self.model_name}")
    
    def _extract_policy_snippets(self, policy_text: str) -> str:
        """
        Extract key policy sections for LLM grounding.
        
        Args:
            policy_text: Full policy text
            
        Returns:
            str: Concatenated relevant policy sections
        """
        snippets = []
        
        # Patterns to extract key sections
        patterns = [
            r"CREDIT SCORE REQUIREMENTS.*?(?=\n[A-Z]{2,}|\Z)",
            r"INCOME REQUIREMENTS.*?(?=\n[A-Z]{2,}|\Z)",
            r"DEBT-TO-INCOME.*?(?=\n[A-Z]{2,}|\Z)",
            r"SPECIAL CIRCUMSTANCES.*?(?=\n[A-Z]{2,}|\Z)",
            r"AUTOMATIC DENIAL.*?(?=\n[A-Z]{2,}|\Z)",
            r"BORDERLINE CASES.*?(?=\n[A-Z]{2,}|\Z)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, policy_text, flags=re.I | re.S)
            if match:
                snippets.append(match.group(0).strip())
        
        return "\n\n".join(snippets) if snippets else policy_text[:2000]
    
    def evaluate(self, application: LoanApplication) -> UnderwritingDecision:
        """
        Evaluate a loan application using rules engine + LLM reasoning.
        
        Args:
            application: LoanApplication object
            
        Returns:
            UnderwritingDecision: Decision with LLM-generated reasoning
        """
        try:
            # Step 1: Run deterministic rules engine
            engine_result = evaluate_application(
                credit_score=application.creditScore,
                annual_income=application.annualIncome,
                monthly_debt=application.monthlyDebt,
                employment_months=application.employmentMonths,
                is_first_time_buyer=application.isFirstTimeBuyer,
                is_self_employed=application.isSelfEmployed
            )
            
            # Step 2: Check for automatic denials - skip LLM for these
            is_automatic_denial = any(
                keyword in reason.lower() 
                for reason in engine_result["reasons"]
                for keyword in ["automatic denial", "self-employed applicants require"]
            )
            
            if is_automatic_denial:
                # Return decision directly without LLM processing
                return UnderwritingDecision(
                    decision=engine_result["decision"],
                    reasoning="; ".join(engine_result["reasons"]),
                    riskLevel=engine_result["riskLevel"],
                    appliedRules=engine_result["appliedRules"],
                    dtiRatio=engine_result["dtiRatio"]
                )
            
            # Step 3: Use LLM to generate human-readable reasoning
            app_summary = {
                "applicantId": application.applicantId,
                "creditScore": application.creditScore,
                "annualIncome": application.annualIncome,
                "monthlyDebt": application.monthlyDebt,
                "employmentMonths": application.employmentMonths,
                "isFirstTimeBuyer": application.isFirstTimeBuyer,
                "isSelfEmployed": application.isSelfEmployed,
                "calculatedDTI": f"{engine_result['dtiRatio']:.2f}%"
            }
            
            chain = self.prompt | self.llm
            response = chain.invoke({
                "application": json.dumps(app_summary, indent=2),
                "snippets": self.policy_snippets,
                "engine_output": json.dumps(engine_result, indent=2)
            })
            
            # Parse LLM response
            response_text = response.content if hasattr(response, "content") else str(response)
            
            # Clean markdown code blocks if present
            if "```" in response_text:
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            
            llm_result = json.loads(response_text.strip())
            
            # Ensure decision and risk level match engine output (engine is authoritative)
            llm_result["decision"] = engine_result["decision"]
            llm_result["riskLevel"] = engine_result["riskLevel"]
            llm_result["dtiRatio"] = engine_result["dtiRatio"]
            
            # Use engine's applied rules if LLM didn't provide them
            if "appliedRules" not in llm_result or not llm_result["appliedRules"]:
                llm_result["appliedRules"] = engine_result["appliedRules"]
            
            return UnderwritingDecision(**llm_result)
            
        except json.JSONDecodeError as e:
            # Fallback to engine result if LLM response is unparseable
            return UnderwritingDecision(
                decision=engine_result["decision"],
                reasoning="; ".join(engine_result["reasons"]),
                riskLevel=engine_result["riskLevel"],
                appliedRules=engine_result["appliedRules"],
                dtiRatio=engine_result["dtiRatio"]
            )
        except Exception as e:
            # Final fallback
            return UnderwritingDecision(
                decision="denied",
                reasoning=f"Error during evaluation: {str(e)}",
                riskLevel="high",
                appliedRules=["Error in processing"],
                dtiRatio=application.calculate_dti()
            )
    
    def evaluate_from_dict(self, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a loan application from dictionary data.
        
        Args:
            application_data: Dictionary containing application fields
            
        Returns:
            dict: Decision as dictionary
        """
        application = LoanApplication(**application_data)
        decision = self.evaluate(application)
        return decision.model_dump()
