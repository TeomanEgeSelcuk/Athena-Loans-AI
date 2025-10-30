# AI-Powered Loan Underwriting Agent

> **Athena AI Interview Project - October 2025**
> 
> An intelligent loan underwriting system that combines deterministic rule engines with LLM-powered reasoning to parse PDF policy documents and make automated, auditable lending decisions.

## 🎯 Overview

This project solves the challenge of **automating loan underwriting** by building an AI agent that:
- **Extracts** loan approval guidelines from PDF policy documents
- **Evaluates** loan applications using a deterministic rules engine
- **Generates** human-readable explanations using LLM reasoning
- **Handles** complex scenarios: first-time buyers, self-employed applicants, borderline cases
- **Ensures compliance** through auditable, rule-based decisions

### Key Innovation: Hybrid Architecture
Unlike pure LLM approaches that can be unpredictable, this system uses a **two-stage hybrid design**:
1. ✅ **Deterministic Rules Engine** makes all approval/denial decisions (compliance-safe)
2. 🤖 **LLM Reasoning Layer** generates explanations grounded in policy text (user-friendly)

## 📋 Assignment Deliverables

This README addresses all required deliverables from the Athena AI assignment:

### ✅ 1. Source Code
Complete implementation available in this repository with:
- `main.py` - Entry point and CLI interface
- `underwriting_agent.py` - Core AI orchestration with hybrid architecture
- `rules.py` - Deterministic rules engine (190+ lines of explicit policy logic)
- `models.py` - Pydantic data models for type safety
- `pdf_parser.py` - PDF text extraction
- `demo.py` - Interactive demonstration (no API key required)
- `setup_check.py` - Environment validation tool

### ✅ 2. What Tools You Used
**See detailed breakdown in [Tools & Technologies](#-tools--technologies) section**

### ✅ 3. Thought Process & Architecture
**See detailed explanation in [Architecture & Design Decisions](#-architecture--design-decisions) section**

### ✅ 4. Future Improvements & Challenges
**See comprehensive analysis in [Future Improvements](#-future-improvements) and [Challenges & Solutions](#-challenges--solutions) sections**

### ✅ 5. How to Run Your Code
**See step-by-step instructions in [Quick Start](#-quick-start) section**

---

## 🏗️ Architecture & Design Decisions

### High-Level System Design

```
┌─────────────────────────────────────────────────────────────┐
│                 Main CLI Application                        │
│                     (main.py)                               │
│  • Loads environment configuration                          │
│  • Processes single file or batch operations               │
│  • Formats and saves decision outputs                       │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│           Underwriting Agent (Orchestrator)                 │
│            (underwriting_agent.py)                          │
│                                                             │
│  ┌──────────────────────────────────────────────────┐      │
│  │  STAGE 1: Deterministic Rules Engine             │      │
│  │  ✓ Evaluates credit score, DTI, employment      │      │
│  │  ✓ Applies automatic denial rules                │      │
│  │  ✓ Handles special cases (first-time, self-emp) │      │
│  │  ✓ Returns: decision + applied rules             │      │
│  └──────────────────────────────────────────────────┘      │
│                         │                                    │
│                         ▼                                    │
│  ┌──────────────────────────────────────────────────┐      │
│  │  STAGE 2: LLM Reasoning Layer                    │      │
│  │  ✓ Receives deterministic decision                │      │
│  │  ✓ Gets relevant policy context                  │      │
│  │  ✓ Generates human-readable explanation          │      │
│  │  ✓ Grounds reasoning in policy text               │      │
│  └──────────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
┌─────────────────────┐     ┌──────────────────────────┐
│   PDF Parser        │     │   Rules Engine           │
│  (pdf_parser.py)    │     │   (rules.py)             │
│                     │     │                          │
│  - pypdf Reader     │     │  - Risk classification   │
│  - Text Extraction  │     │  - DTI calculations      │
│  - Error Handling   │     │  - Special case logic    │
└─────────────────────┘     │  - Borderline handling   │
                            └──────────────────────────┘
                                       │
                                       ▼
                            ┌──────────────────────────┐
                            │   Data Models            │
                            │   (models.py)            │
                            │                          │
                            │  - LoanApplication       │
                            │  - UnderwritingDecision  │
                            │  - Pydantic Validation   │
                            └──────────────────────────┘
```

### Why This Hybrid Architecture?

**Critical Design Decision**: After evaluating pure LLM vs pure rules-based approaches, I chose a **hybrid model** for these reasons:

1. **Compliance & Auditability** ⚖️
   - Financial decisions require deterministic, explainable outcomes
   - Rules engine ensures consistent application of policy
   - Every decision can be traced to specific policy criteria
   - No "black box" AI making financial decisions

2. **User Experience** 👥
   - LLM generates natural language explanations
   - Reasoning is grounded in actual policy text
   - Human-readable justifications for denials/approvals
   - Builds trust through transparency

3. **Reliability** 🔒
   - System never makes incorrect decisions due to LLM hallucination
   - If LLM fails, rules engine decision still stands
   - Graceful degradation to rules-only mode

4. **Flexibility** 🔧
   - Easy to update rules without retraining models
   - Policy changes = code updates, not model retraining
   - Can swap LLM providers without affecting core logic

### Component Breakdown

#### 1. **Rules Engine** (`rules.py`) - The Decision Maker
**Purpose**: Deterministic evaluation of all loan applications

**Key Functions**:
- `calculate_dti()` - Computes debt-to-income ratio
- `evaluate_application()` - Main decision logic (190+ lines)

**Logic Flow**:
```python
1. Check automatic denials:
   - Credit score < 600 → DENY
   - Annual income < $35k → DENY
   
2. Classify risk tier:
   - Credit ≥ 720 → Low risk (40% DTI limit)
   - Credit 650-719 → Medium risk (30% DTI limit)
   - Credit < 650 → High risk (special rules)
   
3. Apply special cases:
   - First-time buyer → +5% DTI leniency
   - Self-employed → Require 24 months employment
   - High-risk + income > $150k → 25% DTI limit
   
4. Evaluate DTI ratio:
   - Within limit → APPROVE
   - Within 2% over limit → APPROVE (conditional)
   - 2-5% over limit → DENY
   - > 5% over limit → DENY (automatic)
```

**Output**: Decision + risk level + applied rules + reasons

#### 2. **PDF Parser** (`pdf_parser.py`)
- Uses `pypdf` library (modern replacement for PyPDF2)
- Extracts text from all pages of loan policy PDF
- Normalizes whitespace artifacts
- Error handling for missing/corrupted files
- Returns clean text for LLM context

#### 3. **Data Models** (`models.py`)
**LoanApplication** (Pydantic model):
```python
- applicantId: str
- requestedAmount: float
- annualIncome: float (> 0)
- monthlyDebt: float (≥ 0)
- creditScore: int (300-850)
- employmentMonths: int (≥ 0)
- isFirstTimeBuyer: bool
- isSelfEmployed: bool
```

**UnderwritingDecision** (Output model):
```python
- decision: "approved" | "denied"
- reasoning: str (LLM-generated explanation)
- riskLevel: "low" | "medium" | "high"
- appliedRules: List[str] (audit trail)
- dtiRatio: float (calculated metric)
```

#### 4. **Underwriting Agent** (`underwriting_agent.py`)
**Purpose**: Orchestrates the two-stage evaluation process

**Stage 1 - Rules Engine**:
1. Receives loan application
2. Calls `rules.evaluate_application()`
3. Gets deterministic decision + applied rules

**Stage 2 - LLM Reasoning**:
1. Extracts relevant policy snippets
2. Builds prompt with:
   - Policy context
   - Application data
   - Rules engine decision
   - Applied rules
3. Calls LLM via LangChain + OpenRouter
4. Generates human-readable explanation
5. Grounds reasoning in policy text

**Fallback**: If LLM fails, uses rules engine reasons directly

#### 5. **Main Application** (`main.py`)
- CLI interface with two modes:
  - **Single file**: `python main.py app.json`
  - **Batch processing**: `python main.py` (processes all test files)
- Loads environment variables (API key, model selection)
- Validates setup (API key exists, PDF present)
- Formats output with emojis and structured display
- Saves decisions to JSON files (`decision_APP_XXX.json`)

## 🛠️ Tools & Technologies

### Core Technology Stack

| Tool | Version | Purpose | Why This Choice |
|------|---------|---------|-----------------|
| **Python** | 3.11 | Programming language | Modern syntax, type hints, excellent AI/ML ecosystem |
| **LangChain** | 0.2+ | LLM orchestration | Industry-standard framework, provider-agnostic |
| **OpenRouter** | API | LLM gateway | Access to multiple models (Claude, GPT, Qwen) with one API |
| **Qwen-2.5-72B** | Latest | Primary LLM | Free tier, excellent reasoning, follows instructions well |
| **pypdf** | 4+ | PDF parsing | Modern, actively maintained, pure Python |
| **Pydantic** | 2+ | Data validation | Type safety, runtime validation, clear errors |
| **python-dotenv** | 1.0 | Config management | Secure API key storage, environment isolation |

### Detailed Tool Justifications

#### 1. **Python 3.11**
**Why not JavaScript/TypeScript?**
- Python dominates AI/ML space (better library support)
- Cleaner syntax for data processing
- Excellent PDF parsing libraries
- Strong typing with modern type hints

**Why not Go/Rust?**
- Rapid development for prototypes
- Easier to demonstrate logic
- Better LLM integration libraries

#### 2. **LangChain Framework**
**Advantages**:
- ✅ Abstracts LLM provider differences
- ✅ Built-in prompt templates
- ✅ Easy to swap models (GPT → Claude → Qwen)
- ✅ Production-ready error handling
- ✅ Extensive documentation

**Why not direct API calls?**
- Too much boilerplate code
- Provider-specific implementations
- Manual retry logic needed
- Less maintainable

#### 3. **OpenRouter + Qwen-2.5-72B**
**Original Choice**: Google Gemini (assignment suggested)
**Migration Reason**: OpenRouter provides:
- ✅ **Free tier** (meets assignment requirement)
- ✅ **Multiple model access** (Claude, GPT-4, Qwen, Llama)
- ✅ **Better pricing** ($0 for many models)
- ✅ **Unified API** (OpenAI-compatible)
- ✅ **No rate limits** on free models

**Why Qwen-2.5-72B specifically**:
- Free to use
- 72B parameters (GPT-4 class performance)
- Excellent at structured output
- Follows instructions precisely
- Good at reasoning tasks

**Alternative models supported**:
```python
# Easy to switch in .env file
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
OPENROUTER_MODEL=openai/gpt-4o
OPENROUTER_MODEL=meta-llama/llama-3.1-70b
```

#### 4. **pypdf (not PyPDF2)**
**Why the upgrade?**
- PyPDF2 is deprecated
- pypdf is the actively maintained fork
- Better Unicode support
- Faster performance
- Same API (easy migration)

**Why not alternatives?**
- **pdfplumber**: Overkill for text extraction
- **PyMuPDF**: Requires C dependencies
- **pdfminer.six**: Too slow for simple PDFs

#### 5. **Pydantic v2**
**Benefits for this project**:
```python
class LoanApplication(BaseModel):
    creditScore: int = Field(ge=300, le=850)  # Automatic validation
    annualIncome: float = Field(gt=0)         # Must be positive
    
    @field_validator('creditScore')
    def validate_credit_score(cls, v):
        # Custom validation logic
        return v
```

- Runtime type checking
- Automatic JSON serialization
- Clear error messages
- Perfect for API-like apps

#### 6. **Conda Environment**
**Why not venv or Poetry?**
- ✅ Cross-platform (Windows + Unix)
- ✅ Includes Python version specification
- ✅ Popular in data science/AI community
- ✅ Easy to replicate environment

**Setup**:
```yaml
# environment.yml
name: athena-underwriting
dependencies:
  - python=3.11
  - pip
  - pip:
    - langchain>=0.2
    - langchain-openai>=0.2
    - pypdf>=4
    - pydantic>=2
    - python-dotenv==1.0.0
```

## 🧠 Thought Process & Design Decisions

### 1. **Hybrid Architecture: Rules + LLM**

**Initial Consideration**: Should decisions be made by LLM or rules engine?

**Options Evaluated**:

| Approach | Pros | Cons |
|----------|------|------|
| **Pure LLM** | Flexible, natural language processing | Non-deterministic, compliance risk, hallucination |
| **Pure Rules** | 100% deterministic, auditable | No explanations, brittle to policy changes |
| **Hybrid** ✅ | Best of both worlds | More complex architecture |

**Final Decision**: **Hybrid Architecture**

**Reasoning**:
1. Financial decisions require **compliance and auditability**
2. Rules engine ensures **consistent policy application**
3. LLM adds **human-readable explanations**
4. System can **degrade gracefully** if LLM fails
5. Decisions are **grounded in deterministic logic**

### 2. **Two-Stage Processing Pipeline**

**Stage 1: Deterministic Decision**
```
Input → Rules Engine → Decision + Applied Rules
```
- Credit score classification
- DTI calculation and limits
- Employment verification
- Special case handling
- Output: APPROVE/DENY + reasons

**Stage 2: LLM Enhancement**
```
Decision + Rules → LLM → Human-Readable Explanation
```
- Receives deterministic decision
- Gets relevant policy context
- Generates natural language reasoning
- Grounds explanation in policy text

**Why this order?**
- Decision is made BEFORE LLM involvement
- LLM cannot override rules engine
- If LLM fails, we still have the decision
- Explanations are always consistent with decision

### 3. **Prompt Engineering Strategy**

**Key Principle**: Be explicit, not clever

**Prompt Structure**:
```
1. System Role: "You are an expert loan underwriting agent"
2. Context: Full policy text
3. Task: "Explain this decision"
4. Input: Application data + rules engine decision
5. Constraints: "Ground your explanation in policy"
6. Format: JSON schema with examples
```

**Why this works**:
- LLMs need clear instructions
- Examples prevent format errors
- Grounding prevents hallucination
- JSON ensures parseable output

### 4. **Error Handling Philosophy**

**Principle**: Fail gracefully with maximum information

**Implementation Examples**:

```python
# PDF not found
if not policy_path.exists():
    print(f"❌ Error: Policy PDF not found at {policy_path}")
    print("Please ensure loan_policy.pdf is in the project root")
    sys.exit(1)

# LLM failure
try:
    llm_reasoning = self._generate_llm_reasoning(...)
except Exception as e:
    print(f"⚠️  LLM reasoning failed: {e}")
    # Fallback to rules engine reasons
    llm_reasoning = "\n".join(result['reasons'])

# Invalid JSON
try:
    decision_dict = json.loads(response.content)
except json.JSONDecodeError:
    # Use rules engine output directly
    return self._fallback_decision(result)
```

**Benefits**:
- Users get helpful error messages
- System continues working when possible
- Clear debugging information
- No silent failures

### 5. **Data Validation Strategy**

**Pydantic Models for Everything**

```python
class LoanApplication(BaseModel):
    creditScore: int = Field(ge=300, le=850)  # Valid range
    annualIncome: float = Field(gt=0)         # Must be positive
    monthlyDebt: float = Field(ge=0)          # Can be zero
    
    @field_validator('creditScore')
    def validate_credit_score(cls, v):
        if not 300 <= v <= 850:
            raise ValueError("Credit score must be 300-850")
        return v
```

**Why Pydantic?**
- Catches errors at input time
- Clear error messages
- Self-documenting code
- Runtime type safety

### 6. **Modular Architecture**

**Single Responsibility Principle**:
- `pdf_parser.py` → PDF to text (one job)
- `rules.py` → Policy evaluation (one job)
- `models.py` → Data structures (one job)
- `underwriting_agent.py` → Orchestration (one job)
- `main.py` → User interface (one job)

**Benefits**:
- Easy to test individual components
- Easy to modify one piece without breaking others
- Clear separation of concerns
- Can swap implementations (e.g., different PDF parser)

### 7. **Testing Strategy**

**7 Comprehensive Test Cases**:
1. **Standard medium-risk** → Tests basic approval logic
2. **Low-risk with high DTI** → Tests 40% DTI limit
3. **High-risk automatic denial** → Tests income threshold
4. **High-risk exception** → Tests > $150k income bypass
5. **First-time buyer** → Tests +5% DTI leniency
6. **Self-employed** → Tests 24-month requirement
7. **Low income denial** → Tests $35k minimum

**Coverage**:
- All risk tiers (low, medium, high)
- All special cases
- Approvals and denials
- Borderline cases
- Automatic denials

### 8. **Demo Mode for Accessibility**

**Problem**: API key required to run system

**Solution**: Created `demo.py`
- Uses only the rules engine
- No API key required
- Shows step-by-step logic
- Educational tool
- Proves core logic works

**Benefits**:
- Anyone can run the demo
- Demonstrates deterministic logic
- Useful for understanding the system
- Can debug rules without API calls

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+** (or Conda)
- **OpenRouter API key** ([Get free key here](https://openrouter.ai/keys))
- **Git** (to clone repository)

### Installation & Setup

#### Option 1: Using Conda (Recommended)

```bash
# 1. Clone the repository
git clone <repository-url>
cd Athena-bank

# 2. Create conda environment from file
conda env create -f environment.yml

# 3. Activate environment
conda activate athena-underwriting

# 4. Set up API key
cp .env.example .env
# Edit .env and add your OpenRouter API key:
# OPENROUTER_API_KEY=sk-or-v1-...

# 5. Verify setup
python setup_check.py
```

#### Option 2: Using pip + venv

```bash
# 1. Clone the repository
git clone <repository-url>
cd Athena-bank

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up API key
cp .env.example .env
# Edit .env and add your API key

# 5. Verify setup
python setup_check.py
```

### Running the System

#### 1. Demo Mode (No API Key Required)
```bash
python demo.py
```
**Output**: Shows deterministic rules engine in action on 3 test applications

#### 2. Process All Test Applications
```bash
python main.py
```
**Output**: Processes all 7 test applications with full LLM reasoning

#### 3. Process Single Application
```bash
python main.py test_applications/app_first_time_buyer.json
```
**Output**: Detailed decision with reasoning for one application

### Expected Output Example

```
🚀 Initializing Underwriting Agent...
✓ Policy document loaded (4177 characters)
✓ Using model: qwen/qwen-2.5-72b-instruct

📄 Processing application from: test_applications/app_medium_risk_approved.json

======================================================================
UNDERWRITING DECISION
======================================================================

✓ Applicant ID: APP_001
✓ Decision: APPROVED
✓ Risk Level: MEDIUM
✓ DTI Ratio: 29.65%

📝 Reasoning:
Your application has been approved based on the following criteria: 
Your employment history of 18 months meets the minimum requirement of 
12 months. Additionally, your Debt-to-Income (DTI) ratio of 29.65% is 
well within the 30% limit for medium-risk applicants. Your credit score 
of 690 places you in the medium-risk tier (credit score 650-719).

📋 Applied Rules:
  • Risk Tier: Medium (credit score 650-719)
  • DTI Limit: 30% for medium-risk applicants
  • Employment Requirement: 12 months minimum
======================================================================

💾 Decision saved to: decision_APP_001.json
```

## 📊 Test Applications & Results

The project includes **7 comprehensive test cases** covering all scenarios:

| Application File | Applicant | Credit | Annual Income | Monthly Debt | DTI | Special Case | Expected Result |
|------------------|-----------|--------|---------------|--------------|-----|--------------|-----------------|
| `app_medium_risk_approved.json` | APP_001 | 690 (Medium) | $85,000 | $2,100 | 29.65% | None | ✅ **APPROVED** |
| `app_low_risk_approved.json` | APP_002 | 750 (Low) | $120,000 | $3,500 | 35.00% | None | ✅ **APPROVED** |
| `app_high_risk_denied.json` | APP_003 | 620 (High) | $45,000 | $1,800 | 48.00% | None | ❌ **DENIED** |
| `app_high_risk_high_income.json` | APP_004 | 640 (High) | $160,000 | $2,500 | 18.75% | High Income Exception | ✅ **APPROVED** |
| `app_first_time_buyer.json` | APP_005 | 710 (Medium) | $95,000 | $2,800 | 35.37% | First-time buyer (+5% DTI) | ✅ **APPROVED** |
| `app_self_employed.json` | APP_006 | 680 (Medium) | $110,000 | $3,200 | 34.91% | Self-employed (24mo req) | ❌ **DENIED** |
| `app_low_income_denied.json` | APP_007 | 720 (Low) | $32,000 | $800 | 30.00% | Income < $35k | ❌ **DENIED** |

### Test Coverage Analysis

**Risk Tiers**:
- ✅ Low risk (credit ≥ 720): 2 applications
- ✅ Medium risk (credit 650-719): 3 applications
- ✅ High risk (credit < 650): 2 applications

**Outcomes**:
- ✅ Approved: 4 applications (57%)
- ❌ Denied: 3 applications (43%)

**Special Cases Tested**:
- ✅ Standard approvals (low, medium, high risk)
- ✅ First-time buyer leniency (+5% DTI)
- ✅ Self-employed requirement (24 months)
- ✅ High-risk income exception (> $150k)
- ✅ Automatic denials (low income, high DTI)

**Edge Cases**:
- ✅ Borderline DTI (within 2% of limit)
- ✅ High credit score with low income
- ✅ Low credit score with high income
- ✅ Self-employed with adequate history

## 🔮 Future Improvements

### 1. **Enhanced Policy Parsing & Extraction**

**Current State**: Manual extraction of rules from PDF text

**Improvements**:
- **OCR Integration**: Handle scanned/image-based PDFs
  ```python
  # Using Tesseract OCR
  from pytesseract import image_to_string
  text = image_to_string(pdf_to_image(page))
  ```
- **Table Extraction**: Use `tabula-py` or `camelot` for structured data
- **Multi-document Support**: Combine multiple policy sources
- **Automatic Rule Extraction**: Use LLM to extract rules into structured format
  ```python
  # LLM extracts: "Credit ≥ 720 → DTI < 40%" → {"creditMin": 720, "dtiMax": 0.4}
  ```

**Impact**: Handle more complex, real-world policy documents

### 2. **Advanced AI & RAG Features**

**Retrieval-Augmented Generation (RAG)**:
```python
# For large policy documents (100+ pages)
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings

# 1. Chunk policy into sections
chunks = text_splitter.split_text(policy_text)

# 2. Create vector database
vectorstore = Chroma.from_texts(chunks, OpenAIEmbeddings())

# 3. Retrieve relevant sections for each application
relevant_sections = vectorstore.similarity_search(query, k=3)
```

**Benefits**:
- Handle policies 100+ pages
- Only retrieve relevant sections
- Faster processing
- Lower token costs

**Chain of Thought Reasoning**:
```python
# Explicit reasoning steps
prompt = """
Step 1: Classify risk tier based on credit score
Step 2: Determine DTI limit for this risk tier
Step 3: Apply any special case adjustments
Step 4: Compare applicant DTI to adjusted limit
Step 5: Make final decision
"""
```

**Multi-Agent System**:
- Agent 1: Credit risk assessment
- Agent 2: Income verification
- Agent 3: Employment validation
- Agent 4: Final decision synthesis

### 3. **Production Readiness**

**API Wrapper**:
```python
# FastAPI REST endpoint
from fastapi import FastAPI

app = FastAPI()

@app.post("/evaluate")
async def evaluate_loan(application: LoanApplication):
    result = agent.evaluate(application)
    return result
```

**Database Integration**:
```python
# PostgreSQL for audit trail
from sqlalchemy import create_engine

# Store all decisions
db.execute("""
    INSERT INTO decisions (applicant_id, decision, reasoning, timestamp)
    VALUES (?, ?, ?, ?)
""")
```

**Caching Layer**:
```python
# Redis for policy caching
from redis import Redis
cache = Redis()

# Cache parsed policy (expires daily)
cached_policy = cache.get("policy_text")
if not cached_policy:
    cached_policy = parse_pdf(policy_path)
    cache.setex("policy_text", 86400, cached_policy)
```

**Monitoring & Observability**:
- **LangSmith**: Trace LLM calls
- **Prometheus**: System metrics
- **Grafana**: Dashboards
- **Sentry**: Error tracking

### 4. **Testing & Validation**

**Unit Tests**:
```python
# pytest suite
def test_calculate_dti():
    assert calculate_dti(100000, 2500) == 30.0

def test_risk_classification():
    assert classify_risk(750) == "low"
    assert classify_risk(680) == "medium"
    assert classify_risk(630) == "high"
```

**Integration Tests**:
```python
def test_end_to_end_approval():
    result = agent.evaluate(standard_application)
    assert result.decision == "approved"
    assert result.riskLevel == "medium"
```

**LLM Evaluation**:
```python
# Compare against human underwriters
from langchain.evaluation import load_evaluator

evaluator = load_evaluator("labeled_criteria")
accuracy = evaluator.evaluate(
    predictions=llm_decisions,
    references=human_decisions
)
```

**Regression Testing**:
- Lock test decisions
- Alert on any changes
- Ensure consistency over time

### 5. **User Interface & Experience**

**Web Dashboard** (Streamlit):
```python
import streamlit as st

st.title("Loan Underwriting Dashboard")
uploaded_file = st.file_uploader("Upload application")
if uploaded_file:
    result = agent.evaluate(uploaded_file)
    st.success(f"Decision: {result.decision}")
```

**Batch Upload**:
- Process CSV of applications
- Generate bulk reports
- Export to Excel

**Visual Analytics**:
- Approval rate by risk tier
- Average DTI by outcome
- Decision distribution charts
- Policy rule utilization heatmap

**Policy Editor UI**:
- Update rules without code changes
- Version control for policies
- A/B test policy changes

### 6. **Advanced Features**

**Explainability**:
```python
# SHAP values for feature importance
import shap

explainer = shap.Explainer(model)
shap_values = explainer(application)
# Shows: "Credit score contributed +15% to approval"
```

**Bias Detection**:
```python
# Monitor for discriminatory patterns
from aequitas import Group

bias_report = Group().get_disparity(
    decisions_df,
    attr_cols=['gender', 'ethnicity']
)
```

**Confidence Scores**:
```python
# Probability estimates
result = {
    "decision": "approved",
    "confidence": 0.87,  # 87% confidence
    "uncertainty_factors": ["Borderline DTI"]
}
```

**What-if Analysis**:
```python
# Simulate changes
def what_if_income_increase(application, increase_pct):
    modified = application.copy()
    modified.annualIncome *= (1 + increase_pct)
    return agent.evaluate(modified)

# "If income increased 10%, would be approved"
```

### 7. **Scalability & Performance**

**Async Processing**:
```python
import asyncio

async def process_batch(applications):
    tasks = [agent.evaluate_async(app) for app in applications]
    return await asyncio.gather(*tasks)
```

**Load Balancing**:
- Multiple LLM providers
- Automatic failover
- Rate limit management

**Cost Optimization**:
- Use cheaper models for simple cases
- Cache common decisions
- Batch similar applications

## 🎯 Challenges & Solutions

### Challenge 1: Ensuring Deterministic Decisions

**Problem**: 
- LLMs are non-deterministic by nature
- Same input can produce different outputs
- Financial decisions require consistency
- Regulatory compliance demands auditability

**Initial Approach**: Pure LLM decision-making
```python
# ❌ Risky: LLM makes the decision
decision = llm.predict("Should we approve this loan?")
```

**Solution**: Hybrid Architecture
```python
# ✅ Safe: Rules engine decides, LLM explains
decision = rules_engine.evaluate(application)  # Deterministic
explanation = llm.explain(decision, policy)    # Enhancement
```

**Impact**:
- 100% consistent decisions
- LLM only generates explanations
- Can operate without LLM if needed
- Full audit trail of applied rules

---

### Challenge 2: Complex Nested Policy Rules

**Problem**:
- Policies have nested conditions: "If X then Y, unless Z, except when W"
- Example: "High-risk denied UNLESS income > $150k AND DTI < 25%"
- LLMs struggle with complex boolean logic
- Easy to miss edge cases

**Initial Approach**: Let LLM parse natural language rules
```
"High-risk applicants are denied unless their income exceeds $150k..."
```

**Solution**: Explicit Rule Hierarchy in Code
```python
# 1. Check automatic denials FIRST
if credit_score < 600:
    return "denied"

# 2. Then classify risk tier
if credit_score >= 720:
    risk_level = "low"
elif 650 <= credit_score <= 719:
    risk_level = "medium"
else:
    risk_level = "high"
    # 3. Apply high-risk special rule
    if annual_income <= 150000:
        return "denied"  # Automatic denial
    else:
        dti_limit = 0.25  # Special limit
```

**Impact**:
- Clear precedence of rules
- No ambiguity in evaluation
- Easy to unit test
- Self-documenting logic

---

### Challenge 3: PDF Quality & Format Variance

**Problem**:
- PDFs can be text-based or image-based (scanned)
- Different encodings and fonts
- Tables and complex layouts
- Whitespace artifacts

**Initial Approach**: PyPDF2 (deprecated library)

**Solution**: Upgraded to `pypdf` + Error Handling
```python
try:
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text.strip()
except Exception as e:
    print(f"Error reading PDF: {e}")
    print("Ensure PDF is text-based (not scanned)")
    raise
```

**Future Enhancement**:
```python
# Detect if PDF is scanned
if is_scanned_pdf(pdf_path):
    # Fallback to OCR
    text = tesseract_ocr(pdf_path)
else:
    text = pypdf_extract(pdf_path)
```

---

### Challenge 4: API Rate Limits & Costs

**Problem**:
- Free tiers have rate limits
- Processing multiple applications could hit limits
- Need to handle API failures gracefully

**Solution 1**: Batch Processing with Delays
```python
for app_file in app_files:
    result = agent.evaluate(app_file)
    time.sleep(1)  # Rate limit courtesy
```

**Solution 2**: Fallback Mechanism
```python
try:
    llm_reasoning = self._call_llm(prompt)
except RateLimitError:
    # Use rules engine reasons directly
    llm_reasoning = "\n".join(result['reasons'])
```

**Solution 3**: Provider Selection
- Switched from Gemini to OpenRouter
- Access to multiple free models
- No rate limits on Qwen-2.5-72B
- Easy to switch models in `.env`

---

### Challenge 5: Output Format Consistency

**Problem**:
- LLMs can output slightly different JSON formats
- Missing fields or extra fields
- Type mismatches (string vs int)

**Initial Approach**: Hope for correct JSON
```python
response = llm.predict(prompt)
decision = json.loads(response)  # 🤞 Fingers crossed
```

**Solution**: Pydantic Validation
```python
class UnderwritingDecision(BaseModel):
    decision: Literal["approved", "denied"]  # Only these values
    reasoning: str
    riskLevel: Literal["low", "medium", "high"]
    appliedRules: List[str] = []
    dtiRatio: float

# Automatic validation
try:
    validated = UnderwritingDecision(**llm_output)
except ValidationError as e:
    # Use rules engine output
    return fallback_decision()
```

**Impact**:
- Type safety guaranteed
- Clear error messages
- Invalid outputs caught immediately

---

### Challenge 6: Testing Without API Key

**Problem**:
- Reviewers may not have OpenRouter API key
- Want to demonstrate core logic without API
- Educational value in showing deterministic rules

**Solution**: Created `demo.py`
```python
# Uses only rules engine (no LLM)
result = evaluate_application(
    credit_score=690,
    annual_income=85000,
    # ... other params
)

print("Decision:", result['decision'])
print("Reasons:", result['reasons'])
print("Applied Rules:", result['appliedRules'])
```

**Benefits**:
- Anyone can run demo
- No API key required
- Shows deterministic logic clearly
- Useful for debugging rules

---

### Challenge 7: Balancing Compliance vs User Experience

**Problem**:
- Compliance requires rigid, auditable rules
- Users want natural language explanations
- Need both without compromising either

**Solution**: Two-Stage Hybrid
```
Stage 1 (Compliance):
Input → Rules Engine → Deterministic Decision + Audit Trail

Stage 2 (UX):
Decision + Policy → LLM → Human-Readable Explanation
```

**Example Output**:
```json
{
  "decision": "approved",  // From rules engine
  "appliedRules": [        // Audit trail
    "Risk Tier: Medium (credit score 650-719)",
    "DTI Limit: 30% for medium-risk applicants"
  ],
  "reasoning": "Your application has been approved..."  // LLM
}
```

**Impact**:
- Satisfies compliance requirements
- Provides good user experience
- Traceable to specific policy rules
- Natural language explanations

## 📁 Project Structure

```
Athena-bank/
├── main.py                      # Entry point & CLI interface
├── underwriting_agent.py        # Core AI orchestration (hybrid architecture)
├── rules.py                     # Deterministic rules engine (190+ lines)
├── models.py                    # Pydantic data models
├── pdf_parser.py                # PDF text extraction
├── demo.py                      # Demo mode (no API key required)
├── setup_check.py               # Environment validation
├── requirements.txt             # Python dependencies
├── environment.yml              # Conda environment specification
├── .env.example                 # API key template
├── .gitignore                   # Git ignore rules
├── loan_policy.pdf              # Policy document (4177 characters)
├── test_applications/           # Test data (7 comprehensive cases)
│   ├── app_medium_risk_approved.json      # Standard medium-risk
│   ├── app_low_risk_approved.json         # Low-risk with high DTI
│   ├── app_high_risk_denied.json          # Automatic denial
│   ├── app_high_risk_high_income.json     # High-risk exception
│   ├── app_first_time_buyer.json          # First-time buyer leniency
│   ├── app_self_employed.json             # Self-employed requirement
│   └── app_low_income_denied.json         # Low income denial
├── README.md                    # This comprehensive guide
├── QUICKSTART.md                # Fast-track setup guide
├── ARCHITECTURE.md              # Detailed technical architecture
├── MIGRATION_NOTES.md           # Gemini → OpenRouter migration
└── PROJECT_SUMMARY.md           # Executive summary

Generated Output Files:
├── decision_APP_001.json        # Decision outputs (created when run)
├── decision_APP_002.json
├── ...
└── decision_APP_007.json
```

### File Descriptions

**Core Application Files**:
- `main.py` (119 lines): CLI interface, batch processing, output formatting
- `underwriting_agent.py` (205 lines): Hybrid architecture orchestrator
- `rules.py` (190 lines): All policy logic in deterministic rules
- `models.py` (35 lines): Type-safe data structures with Pydantic
- `pdf_parser.py` (45 lines): PDF text extraction with error handling

**Supporting Files**:
- `demo.py` (160 lines): Educational demo without API requirement
- `setup_check.py` (87 lines): Environment validation and diagnostics

**Configuration Files**:
- `requirements.txt`: Python package dependencies
- `environment.yml`: Conda environment specification
- `.env.example`: API key configuration template

**Documentation Files**:
- `README.md` (this file): Comprehensive project

## 🔬 Technical Highlights

### 1. **Hybrid Architecture for Compliance**
```python
# Stage 1: Deterministic Rules (compliance-safe)
rules_result = evaluate_application(
    credit_score, annual_income, monthly_debt,
    employment_months, is_first_time_buyer, is_self_employed
)
# Returns: {"decision": "approved", "appliedRules": [...], ...}

# Stage 2: LLM Enhancement (user experience)
llm_explanation = generate_reasoning(
    decision=rules_result['decision'],
    policy_context=relevant_policy_text,
    applied_rules=rules_result['appliedRules']
)
```

**Why this matters**: Financial institutions need:
- ✅ Deterministic decisions (compliance)
- ✅ Auditable rule trails (regulation)
- ✅ Human-readable explanations (customer service)
- ✅ Graceful degradation (if LLM fails, rules still work)

### 2. **Type Safety Throughout**
```python
# Pydantic validates at runtime
class LoanApplication(BaseModel):
    creditScore: int = Field(ge=300, le=850)
    annualIncome: float = Field(gt=0)
    
    @field_validator('creditScore')
    def validate_credit(cls, v):
        if not 300 <= v <= 850:
            raise ValueError("Invalid credit score range")
        return v

# Usage - automatic validation
app = LoanApplication(**json_data)  # Raises error if invalid
```

**Benefits**:
- Catch errors at input time
- Self-documenting code
- Clear error messages for users
- Prevents bad data from propagating

### 3. **Explicit Rule Precedence**
```python
# Rules evaluated in strict order:
1. Automatic denials (credit < 600, income < $35k)
2. Risk tier classification
3. Special case modifications (first-time buyer, self-employed)
4. DTI evaluation against adjusted limits
5. Borderline case handling (±2% tolerance)
```

**Why**: Eliminates ambiguity in complex policy logic

### 4. **Defensive Programming**
```python
try:
    llm_response = self.llm.invoke(prompt)
    reasoning = llm_response.content
except Exception as e:
    print(f"⚠️  LLM failed: {e}")
    # Fallback to rules engine reasons
    reasoning = "\n".join(result['reasons'])
    
return UnderwritingDecision(
    decision=result['decision'],  # Always from rules engine
    reasoning=reasoning,           # LLM or fallback
    # ...
)
```

**Philosophy**: Never fail silently, always have a fallback

### 5. **Clean Separation of Concerns**

| Component | Responsibility | Dependencies |
|-----------|---------------|--------------|
| `rules.py` | Policy evaluation | None (pure logic) |
| `pdf_parser.py` | Text extraction | pypdf only |
| `models.py` | Data structures | Pydantic only |
| `underwriting_agent.py` | Orchestration | All of the above |
| `main.py` | User interface | underwriting_agent |

**Benefits**: Easy to test, modify, and extend individual components

### 6. **Prompt Engineering Best Practices**
```python
prompt = f"""You are an expert loan underwriting agent.

POLICY CONTEXT:
{relevant_policy_sections}

DETERMINISTIC DECISION (already made):
Decision: {result['decision']}
Risk Level: {result['riskLevel']}

APPLIED RULES:
{chr(10).join(result['appliedRules'])}

TASK: Generate a human-readable explanation of this decision.
Ground your explanation in the policy context provided.
Do not change the decision - only explain it.

OUTPUT FORMAT: Natural language paragraph (2-4 sentences)
"""
```

**Why this works**:
- Clear role definition
- Explicit context
- Grounding in deterministic output
- Format constraints
- Prevents LLM from overriding rules

### 7. **Comprehensive Error Handling**
```python
# Example: Missing API key
if not api_key or api_key == 'your_api_key_here':
    print("❌ Error: OPENROUTER_API_KEY not set in .env file")
    print("Please create a .env file with your API key")
    print("Get free key: https://openrouter.ai/keys")
    sys.exit(1)

# Example: PDF not found
if not policy_path.exists():
    print(f"❌ Error: Policy PDF not found at {policy_path}")
    print("Please ensure loan_policy.pdf is in project root")
    sys.exit(1)
```

**Philosophy**: Help users fix problems with actionable messages

### 8. **Documentation as Code**
```python
def calculate_dti(annual_income: float, monthly_debt: float) -> float:
    """
    Calculate debt-to-income ratio as percentage.
    
    Args:
        annual_income: Annual income in dollars
        monthly_debt: Monthly debt payments in dollars
        
    Returns:
        float: DTI as percentage (0-100+)
        
    Example:
        >>> calculate_dti(100000, 2500)
        30.0
    """
    if annual_income <= 0:
        return 100.0
    return (monthly_debt * 12) / annual_income * 100
```

**Benefits**: Self-documenting, executable examples, type hints

## 📝 Sample Decision Output

### Example 1: Standard Approval
```json
{
  "decision": "approved",
  "reasoning": "Your application has been approved based on the following criteria: Your employment history of 18 months meets the minimum requirement of 12 months. Additionally, your Debt-to-Income (DTI) ratio of 29.65% is well within the 30% limit for medium-risk applicants. Your credit score of 690 places you in the medium-risk tier (credit score 650-719).",
  "riskLevel": "medium",
  "appliedRules": [
    "Risk Tier: Medium (credit score 650-719)",
    "DTI Limit: 30% for medium-risk applicants",
    "Employment Requirement: 12 months minimum"
  ],
  "dtiRatio": 29.65
}
```

### Example 2: First-Time Buyer Approval
```json
{
  "decision": "approved",
  "reasoning": "Your loan application has been approved, with some conditions. As a first-time homebuyer, your Debt-to-Income (DTI) ratio limit has been adjusted from 30% to 35%, which is a 5% leniency. Your calculated DTI of 35.37% is slightly above this adjusted limit, but within the 2% borderline range, allowing for conditional approval. The final decision is subject to manager review to ensure all conditions are met.",
  "riskLevel": "medium",
  "appliedRules": [
    "Risk Tier: Medium (credit score 650-719)",
    "DTI Limit: 30% for medium-risk applicants",
    "Employment Requirement: 12 months minimum",
    "First-Time Buyer Adjustment: +5% DTI leniency applied",
    "Borderline Case: DTI within 2% over limit - conditional approval"
  ],
  "dtiRatio": 35.37
}
```

### Example 3: Automatic Denial
```json
{
  "decision": "denied",
  "reasoning": "Annual income below $35,000 minimum requirement (automatic denial).",
  "riskLevel": "high",
  "appliedRules": [
    "Minimum Income Requirement: $35,000"
  ],
  "dtiRatio": 30.0
}
```

### Example 4: High-Risk Exception Approval
```json
{
  "decision": "approved",
  "reasoning": "Your application has been approved, but it is classified as high risk. The decision is primarily influenced by your credit score of 640, placing you in the high-risk tier. However, your annual income of $160,000 and a debt-to-income (DTI) ratio of 18.75% are favorable. Specifically, the policy allows a DTI ratio of up to 25% for high-risk applicants with an annual income exceeding $150,000. Despite the high-risk classification, your financial stability supports the approval decision.",
  "riskLevel": "high",
  "appliedRules": [
    "Risk Tier: High (credit score < 650)",
    "High-risk with income > $150k: DTI limit 25%"
  ],
  "dtiRatio": 18.75
}
```

## 🤝 Contributing

This project was built for the **Athena AI interview process** (October 2025), but the architecture is designed for extensibility:

### How to Extend

**Add New Policy Rules**:
```python
# In rules.py
def evaluate_application(...):
    # Add new rule at appropriate precedence level
    if new_condition:
        applied_rules.append("New Rule: Description")
        # Apply rule logic
```

**Swap LLM Providers**:
```python
# In .env file
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
# or
OPENROUTER_MODEL=openai/gpt-4o
# or
OPENROUTER_MODEL=meta-llama/llama-3.1-70b
```

**Add New Data Models**:
```python
# In models.py
class ApplicantHistory(BaseModel):
    previous_loans: int
    payment_history: List[PaymentRecord]
```

**Extend PDF Parsing**:
```python
# In pdf_parser.py
def parse_pdf_with_ocr(pdf_path: str) -> str:
    # Add OCR for scanned PDFs
    if is_image_based(pdf_path):
        return tesseract_ocr(pdf_path)
    else:
        return extract_text_pypdf(pdf_path)
```

### Project Learnings

**What Worked Well**:
1. ✅ Hybrid architecture (rules + LLM) provided best of both worlds
2. ✅ Pydantic models caught validation errors early
3. ✅ OpenRouter provided free, high-quality LLM access
4. ✅ Modular design made testing and debugging easier
5. ✅ Demo mode allowed showcasing without API key

**What Could Be Improved**:
1. 🔄 Add unit tests for all components
2. 🔄 Implement RAG for larger policy documents
3. 🔄 Create web UI for easier interaction
4. 🔄 Add database persistence for audit trail
5. 🔄 Implement confidence scores for decisions

## 📄 License

This project was created for the **Athena AI interview process** and is provided as a demonstration of AI engineering capabilities.

## 🙏 Acknowledgments

- **Athena AI** for the challenging and interesting assignment
- **OpenRouter** for providing free access to state-of-the-art LLMs
- **LangChain** community for excellent documentation and tools
- **Qwen Team** for the powerful Qwen-2.5-72B model
- **pypdf maintainers** for reliable PDF parsing

## 📞 Contact & Repository

**Project Repository**: [athenaai-main/interview](https://github.com/athenaai-main/interview)

**Documentation Files**:
- `README.md` (this file): Comprehensive guide answering all assignment questions
- `QUICKSTART.md`: Fast-track setup instructions
- `ARCHITECTURE.md`: Deep technical dive into system design
- `MIGRATION_NOTES.md`: OpenRouter migration details
- `PROJECT_SUMMARY.md`: Executive summary of deliverables

---

## 📋 Assignment Checklist

### ✅ All Deliverables Completed

- [x] **Source Code**: Complete, modular, well-documented implementation
- [x] **README with Tools Used**: Detailed breakdown of technology stack (see [Tools & Technologies](#-tools--technologies))
- [x] **README with Architecture**: Hybrid architecture explanation (see [Architecture & Design Decisions](#-architecture--design-decisions))
- [x] **README with Thought Process**: 8 major design decisions explained (see [Thought Process](#-thought-process--design-decisions))
- [x] **README with Future Improvements**: 7 categories of enhancements (see [Future Improvements](#-future-improvements))
- [x] **README with Challenges**: 7 major challenges with solutions (see [Challenges & Solutions](#-challenges--solutions))
- [x] **README with How to Run**: Step-by-step setup instructions (see [Quick Start](#-quick-start))
- [x] **Test Applications**: 7 comprehensive test cases covering all scenarios
- [x] **PDF Policy Parsing**: Functional with pypdf library
- [x] **LLM Integration**: Working with OpenRouter + Qwen/Claude/GPT
- [x] **Structured Output**: JSON format with Pydantic validation
- [x] **Error Handling**: Graceful degradation and helpful messages
- [x] **Demo Mode**: No-API-key-required demonstration

---

**Built with ❤️ for Athena AI | October 2025**

*This README comprehensively addresses all assignment deliverables: source code location, tools used, architectural decisions, thought process, future improvements, challenges encountered, and detailed running instructions.*
```
