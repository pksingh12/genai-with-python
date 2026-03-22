# ResBot Mini - Minimal ResilienceBot with OOP Tutorial

**A learning-focused, minimal version of ResilienceBot with detailed OOP explanations in code comments.**

```
resbot_mini/
├── README.md                    ← You are here
├── requirements.txt             ← Dependencies
├── .env                        ← Configuration
└── app/
    ├── main.py                 ← Entry point
    ├── core/
    │   ├── bot.py             ← Orchestration logic
    │   └── schemas.py         ← Data structures
    ├── clients/
    │   ├── base.py            ← Abstract interface
    │   └── hf_local.py        ← Local model implementation
    └── utils/
        └── logger.py          ← Logging utility
```

## 🎯 Quick Start

```bash
# 1. Navigate to project
cd /Users/prakash/Documents/genai-course/resbot_mini

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the bot
python -m app.main "Why is my service down?"
```

## 📚 Learning Path - OOP Concepts

### **Level 1: Foundations (Start Here!)**

#### 1.1 **SCHEMAS (Data Encapsulation)**
**File:** `app/core/schemas.py`

What it teaches:
- How to structure data with types
- Pydantic validation
- Data contracts between components

```python
# Data encapsulation in action
class ChatMessage(BaseModel):
    role: str      # "system", "user"
    content: str   # The message text

# Pydantic validates automatically:
msg = ChatMessage(role="user", content="Help!")  # ✅ Works
msg = ChatMessage(role=123, content="Help!")     # ❌ Error: role must be string
```

**Concept:** *Encapsulation* - Bundle data with type safety.

#### 1.2 **ABSTRACT BASE CLASS (Interface Definition)**
**File:** `app/clients/base.py`

What it teaches:
- Abstract methods that subclasses MUST implement
- Defining contracts/interfaces
- Why ABC (Abstract Base Class) is useful

```python
class LLMClient(ABC):
    @abstractmethod
    def generate(self, req: LLMRequest) -> LLMResponse:
        pass  # Subclass MUST implement this!

# If someone forgets to implement generate():
class BadClient(LLMClient):
    pass  # ❌ TypeError: Can't instantiate BadClient
          #    (missing implementation of abstract method)
```

**Concept:** *Abstraction* - Define "what" without "how".

---

### **Level 2: Implementation (Next!)**

#### 2.1 **INHERITANCE (Code Reuse)**
**File:** `app/clients/hf_local.py`

What it teaches:
- How child classes inherit from parent classes
- Overriding methods
- When to use inheritance

```python
class HFLocalClient(LLMClient):  # ← Inherits from LLMClient
    def generate(self, req: LLMRequest) -> LLMResponse:
        # Implements the inherited abstract method
        return LLMResponse(...)

# Benefit: HFLocalClient is-a LLMClient
# So it can be used anywhere LLMClient is expected
```

**Concept:** *Inheritance* - Child classes extend parent behavior.

#### 2.2 **POLYMORPHISM (Different Objects, Same Interface)**
**File:** `app/core/bot.py`

What it teaches:
- How different classes respond to the same method call
- Flexibility through common interfaces

```python
# Bot doesn't know WHICH client it has
def ask(self, question: str) -> LLMResponse:
    return self.client.generate(req)  # ← Works with ANY LLMClient!

# Client could be:
bot = ResilienceBot(HFLocalClient())      # Behavior 1: Local inference
bot = ResilienceBot(OpenAIClient())       # Behavior 2: API call
bot = ResilienceBot(MockClient())         # Behavior 3: Testing

# Same method, different behaviors!
```

**Concept:** *Polymorphism* - Same interface, different implementations.

---

### **Level 3: Architecture (Advanced)**

#### 3.1 **COMPOSITION (HAS-A vs IS-A)**
**File:** `app/core/bot.py`

What it teaches:
- When to use composition vs inheritance
- Why composition is more flexible here

```python
# COMPOSITION: Bot CONTAINS a client
class ResilienceBot:
    def __init__(self, client: LLMClient):
        self.client = client  # HAS-A relationship

# NOT INHERITANCE: Bot is NOT a type of client
# (Wrong: class ResilienceBot(LLMClient))

# Why composition is better here:
# Bot's job: Orchestrate
# Client's job: Generate
# These are DIFFERENT responsibilities → Composition!
```

**Concept:** *Composition* - Objects contain other objects.

#### 3.2 **DEPENDENCY INJECTION (Testing & Flexibility)**
**File:** `app/core/bot.py`

What it teaches:
- Passing dependencies instead of creating them
- Why DI enables testing
- Loose coupling

```python
# ✅ GOOD: Dependency Injection
def __init__(self, client: LLMClient):
    self.client = client  # Accept as parameter

bot = ResilienceBot(HFLocalClient())    # Prod
bot = ResilienceBot(MockClient())       # Testing


# ❌ BAD: Creating dependency internally
def __init__(self):
    self.client = HFLocalClient()  # Hardcoded!
# Problem: Can't test without loading real model!
```

**Concept:** *Dependency Injection* - Inject, don't create.

#### 3.3 **LAYERED ARCHITECTURE**
**Files:** All modules together

What it teaches:
- How to organize code into horizontal layers
- Each layer's responsibility
- Dependencies flow downward

```
Layer 1: CLI (main.py)
    ↓ depends on
Layer 2: Orchestration (bot.py)
    ↓ depends on
Layer 3: Abstract Interface (base.py)
    ↓ implemented by
Layer 4: Concrete Implementation (hf_local.py)
    ↓ depends on
Layer 5: External Libraries (transformers, torch)

Rules:
✅ Each layer depends on layers BELOW
❌ Layers DON'T depend on layers ABOVE
```

---

## 💡 Key OOP Concepts Explained

| Concept | Location | Definition | Example |
|---------|----------|-----------|---------|
| **Encapsulation** | schemas.py | Bundle data + validation together | ChatMessage(role, content) |
| **Abstraction** | base.py | Define what, hide how | @abstractmethod generate() |
| **Inheritance** | hf_local.py | Child extends parent | class HFLocalClient(LLMClient) |
| **Polymorphism** | bot.py | Same call, different behavior | client.generate() works for any client |
| **Composition** | bot.py | Objects contain other objects | Bot has-a client |
| **Dependency Injection** | bot.py, main.py | Pass dependencies in | __init__(self, client: LLMClient) |
| **Schemas/Contracts** | schemas.py | Define data structure | LLMRequest, LLMResponse |
| **Abstract Base Class** | base.py | Force implementations | @abstractmethod in ABC |

---

## 🔍 Code Reading Guide

### **Read in this order:**

1. **Start:** `app/core/schemas.py`
   - Understand data structures
   - See how Pydantic validates

2. **Then:** `app/clients/base.py`
   - See abstract interface
   - Understand the contract

3. **Then:** `app/clients/hf_local.py`
   - See concrete implementation
   - Understand inheritance
   - Trace execution flow

4. **Then:** `app/core/bot.py`
   - See composition
   - See dependency injection
   - See orchestration

5. **Finally:** `app/main.py`
   - See how everything connects
   - See CLI entry point

---

## 🧪 Practice Exercises

### **Exercise 1: Create a Mock Client (Testing)**

```python
# File: app/clients/mock.py

from app.clients.base import LLMClient
from app.core.schemas import LLMRequest, LLMResponse

class MockClient(LLMClient):
    """Fake client for testing. Returns hardcoded response."""
    
    def generate(self, req: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="1) Check logs\n2) Check metrics\n3) Restart service",
            model_name="mock",
            usage={"latency_ms": 10}
        )

# Usage in main.py:
# bot = ResilienceBot(MockClient())
# This tests Bot logic without loading real model!
```

**Concepts:** Polymorphism, Dependency Injection, Testing

---

### **Exercise 2: Add Retry Logic with Composition**

```python
# File: app/clients/retry.py

from app.clients.base import LLMClient
from app.core.schemas import LLMRequest, LLMResponse

class RetryClient(LLMClient):
    """Wraps any client and retries on failure."""
    
    def __init__(self, inner_client: LLMClient, max_retries: int = 3):
        self.inner_client = inner_client
        self.max_retries = max_retries
    
    def generate(self, req: LLMRequest) -> LLMResponse:
        for attempt in range(self.max_retries):
            try:
                return self.inner_client.generate(req)
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise
                continue

# Usage in main.py:
# client = RetryClient(HFLocalClient(), max_retries=3)
# bot = ResilienceBot(client)
```

**Concepts:** Composition, Wrapping, Decorator Pattern

---

### **Exercise 3: Create an OpenAI Client**

```python
# File: app/clients/openai_client.py

import os
import openai
from app.clients.base import LLMClient
from app.core.schemas import LLMRequest, LLMResponse

class OpenAIClient(LLMClient):
    """Uses OpenAI API instead of local model."""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        openai.api_key = self.api_key
        self.model_name = "gpt-3.5-turbo"
    
    def generate(self, req: LLMRequest) -> LLMResponse:
        # Convert messages to OpenAI format
        openai_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in req.messages
        ]
        
        # Call OpenAI API
        response = openai.ChatCompletion.create(
            model=self.model_name,
            messages=openai_messages,
            temperature=req.temperature,
            max_tokens=req.max_new_tokens,
            top_p=req.top_p
        )
        
        text = response['choices'][0]['message']['content']
        return LLMResponse(
            text=text,
            model_name=self.model_name,
            usage=response['usage']
        )

# Usage in main.py:
# client = OpenAIClient()
# bot = ResilienceBot(client)
# Everything else stays the same!
```

**Concepts:** Inheritance, Polymorphism, Abstraction

---

## 🚀 How to Extend

### **Add a new client type:**
1. Create file: `app/clients/my_client.py`
2. Inherit from `LLMClient`
3. Implement `generate()` method
4. Use in main.py: `bot = ResilienceBot(MyClient())`
5. No changes needed to bot.py or main.py!

### **Change behavior:**
- Modify `.env` file (no code changes!)
- Change model, temperature, tokens, logging level

### **Improve error handling:**
- Wrap client in `RetryClient` for fault tolerance
- Add logging to track execution
- Handle exceptions in response

---

## 📖 Related Reading

**OOP Principles:**
- Single Responsibility Principle (SRP)
- Open/Closed Principle (OCP)
- Liskov Substitution Principle (LSP)
- Interface Segregation Principle (ISP)
- Dependency Inversion Principle (DIP)

**Design Patterns Used:**
- Abstract Factory (LLMClient interface)
- Strategy Pattern (different client implementations)
- Decorator Pattern (RetryClient wrapping)
- Dependency Injection
- Layered Architecture

---

## 🎓 Learning Outcomes

After studying this project, you'll understand:

- ✅ How to design classes with clear responsibilities
- ✅ When to use inheritance vs composition
- ✅ Why abstract classes are useful
- ✅ How polymorphism enables flexibility
- ✅ Why dependency injection is important
- ✅ How to organize code into layers
- ✅ How to write testable, maintainable code
- ✅ Real-world architecture patterns

---

## 🤔 Common Questions

**Q: Why is LLMClient abstract?**
A: Forces all implementations to provide generate(). If you forget, Python raises an error immediately. Without ABC, a broken implementation might slip through.

**Q: Why does Bot use composition instead of inheritance?**
A: Bot and Client have different jobs. Bot orchestrates, Client generates. Composition keeps these concerns separate. Inheritance would blur responsibilities.

**Q: Why inject the client instead of creating it in Bot?**
A: Dependency injection enables testing (inject MockClient) and flexibility (swap clients anytime without changing Bot). Creates loose coupling.

**Q: How do I test this code?**
A: Create MockClient and inject it:
```python
def test_bot():
    mock = MockClient()
    bot = ResilienceBot(mock)
    response = bot.ask("question")
    assert "Check logs" in response.text
```

**Q: Can I use a different model?**
A: Yes! Change RESBOT_MODEL_NAME in .env, or create a new client class. Thanks to abstraction!

---

**Happy Learning! 🎓**
