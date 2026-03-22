# OOP CONCEPTS REFERENCE GUIDE
Illustrated with ResBot Mini Examples

## TABLE OF CONTENTS
1. Encapsulation
2. Abstraction
3. Inheritance
4. Polymorphism
5. Composition
6. Dependency Injection
7. Abstract Base Classes
8. Layered Architecture

---

## 1. ENCAPSULATION - Bundling Data + Behavior

**DEFINITION:**
Bundling data (attributes) and methods (behavior) together.
Hide internal details, expose only what's necessary (public interface).

**BENEFIT:**
- Simplifies usage: User doesn't need to know internals
- Allows changing implementation without breaking user code
- Enforces validity: Can add validation in methods

**EXAMPLE: ChatMessage encapsulates role + content**

```python
# Bad: Separate data from behavior
role = "user"
content = "Help me"
# How do we validate? Need separate function...

# Good: Encapsulation
class ChatMessage:
    def __init__(self, role: str, content: str):
        self.role = role        # Data
        self.content = content  # Data
    
    def validate(self):         # Behavior - bundled with data
        if not isinstance(self.role, str):
            raise ValueError("role must be string")

# Better: Use Pydantic (automatic validation)
class ChatMessage(BaseModel):
    role: str
    content: str
    
msg = ChatMessage(role="user", content="Help")  # ✅ Works
msg = ChatMessage(role=123, content="Help")     # ❌ ValueError
```

---

## 2. ABSTRACTION - Hide Complexity, Show Essentials

**DEFINITION:**
Show only what's necessary, hide how it works.
Define "what" without defining "how".

**BENEFIT:**
- Users don't need to understand complexity
- Can change internals without affecting users
- Simplifies API

**EXAMPLE: Client.generate() abstracts all the model complexity**

```python
# What user sees (Abstraction level):
response = client.generate(req)  # Simple!

# What's hidden inside:
# - Model loading
# - Tokenization
# - Attention mechanisms
# - Tensor operations
# - Post-processing
# - Error handling
# - Latency measurement

# Real code in HFLocalClient:
def generate(self, req: LLMRequest) -> LLMResponse:
    prompt = self._build_prompt(req)      # ← Private! Hidden!
    inputs = self._tokenize(prompt)       # ← Private! Hidden!
    generated = self._generate_text(...)  # ← Private! Hidden!
    text = self._postprocess(generated)   # ← Private! Hidden!
    return LLMResponse(text=text, ...)    # ← Public! What user sees!

# User only calls:
client.generate(req)  # ✅ Public API
```

---

## 3. INHERITANCE - Code Reuse & Hierarchy

**DEFINITION:**
Child classes inherit properties/methods from parent classes.
Is-A relationship (child IS-A type of parent).

**BENEFIT:**
- Code reuse: Don't repeat common functionality
- Polymorphism: Different objects respond to same method
- Hierarchy: Clear relationships between classes

**EXAMPLE: HFLocalClient inherits from LLMClient**

```python
# Parent class (Abstract)
from abc import ABC, abstractmethod

class LLMClient(ABC):
    @abstractmethod
    def generate(self, req: LLMRequest) -> LLMResponse:
        pass  # Must be implemented by subclass!

# Child class (Concrete implementation)
class HFLocalClient(LLMClient):
    def __init__(self):
        self.model = load_model()
        self.tokenizer = load_tokenizer()
    
    def generate(self, req: LLMRequest) -> LLMResponse:
        return LLMResponse(...)

# Inheritance hierarchy:
#     LLMClient (parent - abstract interface)
#          ↑
#    ┌─────┴──────┬──────────────┐
#    |            |              |
# HFLocal    OpenAI          Anthropic
# Client     Client           Client
```

---

## 4. POLYMORPHISM - Same Interface, Different Behavior

**DEFINITION:**
Different objects respond to the same method call in their own way.
Poly = Many, Morph = Forms (Many Forms)

**BENEFIT:**
- Flexibility: Can use different implementations
- Extensibility: Add new implementations easily
- Loose coupling: Don't need to know which implementation

**EXAMPLE: bot.ask() works with any LLMClient**

```python
class LLMClient(ABC):
    @abstractmethod
    def generate(self, req: LLMRequest) -> LLMResponse:
        pass

class HFLocalClient(LLMClient):
    def generate(self, req: LLMRequest) -> LLMResponse:
        # Load local model, run inference
        return LLMResponse(text=response, model_name="flan-t5")

class OpenAIClient(LLMClient):
    def generate(self, req: LLMRequest) -> LLMResponse:
        # Make API call to OpenAI
        return LLMResponse(text=response, model_name="gpt-3.5")

# Polymorphism in action:
def use_client(client: LLMClient):
    response = client.generate(req)
    print(response.text)

# Same function, different behavior:
use_client(HFLocalClient())   # Behavior 1: Local inference
use_client(OpenAIClient())    # Behavior 2: API call
```

---

## 5. COMPOSITION - Has-A vs Is-A

**DEFINITION:**
Objects contain other objects (has-a relationship).
Alternative to inheritance for code reuse.

**BENEFIT:**
- Flexibility: Can swap contained objects anytime
- Simplicity: Avoids deep inheritance hierarchies
- Clarity: Explicit what object contains what

**EXAMPLE: Bot CONTAINS a client (composition)**

```python
# COMPOSITION (Correct for ResBot):
class ResilienceBot:
    def __init__(self, client: LLMClient):
        self.client = client  # HAS-A relationship
    
    def ask(self, question: str):
        return self.client.generate(...)

# Semantics: Bot HAS-A client (Bot is NOT a client)

# When to use Composition vs Inheritance:
# Inheritance (IS-A): HFLocalClient IS-A LLMClient
# Composition (HAS-A): Bot HAS-A Client
```

---

## 6. DEPENDENCY INJECTION - Don't Create, Inject!

**DEFINITION:**
Pass dependencies as parameters instead of creating them internally.

**BENEFIT:**
- Testability: Inject mock objects for testing
- Flexibility: Swap implementations anytime
- Loose coupling: Don't depend on specific implementations

**EXAMPLE: Bot receives client via __init__, doesn't create it**

```python
# BAD: Creating dependency internally (Tightly Coupled)
class ResilienceBot:
    def __init__(self):
        self.client = HFLocalClient()  # ❌ Hardcoded!

# Problems: Can't test without loading real model!

# GOOD: Dependency Injection (Loosely Coupled)
class ResilienceBot:
    def __init__(self, client: LLMClient):  # ✅ Injected!
        self.client = client

# Usage:
# Production:
bot = ResilienceBot(HFLocalClient())

# Testing:
bot = ResilienceBot(MockClient())  # Fast, no model loading!
```

---

## 7. ABSTRACT BASE CLASSES (ABC)

**DEFINITION:**
Base class with abstract methods that subclasses MUST implement.

**BENEFIT:**
- Forces contract: All subclasses must implement required methods
- Clarity: Documents what's required
- Safety: Errors caught at instantiation, not runtime

**EXAMPLE: LLMClient ABC forces all clients to implement generate()**

```python
from abc import ABC, abstractmethod

class LLMClient(ABC):
    @abstractmethod
    def generate(self, req: LLMRequest) -> LLMResponse:
        pass

# Trying to instantiate ABC:
client = LLMClient()  # ❌ TypeError: Can't instantiate abstract class

# Creating subclass without implementing:
class BadClient(LLMClient):
    pass  # ❌ ERROR: Doesn't implement generate()

# Creating subclass WITH implementation:
class GoodClient(LLMClient):
    def generate(self, req: LLMRequest) -> LLMResponse:  # ✅ Must implement!
        return LLMResponse(...)

good = GoodClient()  # ✅ Works!
```

---

## 8. LAYERED ARCHITECTURE

**DEFINITION:**
Organizing code into horizontal layers, each with specific responsibility.

**BENEFIT:**
- Separation of concerns: Each layer has one job
- Maintainability: Change one layer without affecting others
- Testability: Can test each layer independently
- Reusability: Layers can be swapped/combined

**EXAMPLE: ResBot Mini has 5 layers**

```
                    LAYER 1: PRESENTATION
                   ┌──────────────────────┐
                   │      main.py         │
                   └──────────────────────┘
                              ↑
                    LAYER 2: ORCHESTRATION
                   ┌──────────────────────┐
                   │  ResilienceBot       │
                   │  - ask()             │
                   └──────────────────────┘
                              ↑
                    LAYER 3: ABSTRACTION
                   ┌──────────────────────┐
                   │   LLMClient (ABC)    │
                   │  - generate()        │
                   └──────────────────────┘
                              ↑
                   LAYER 4: IMPLEMENTATION
                   ┌──────────────────────┐
                   │  HFLocalClient       │
                   │  - Model loading     │
                   │  - Tokenization      │
                   │  - Inference         │
                   └──────────────────────┘
                              ↑
                   LAYER 5: INFRASTRUCTURE
                   ┌──────────────────────┐
                   │  External Libraries  │
                   │  - Transformers      │
                   │  - PyTorch           │
                   │  - Pydantic          │
                   └──────────────────────┘

# Layer Dependency Rules:
✅ CORRECT - Layers depend on layers below
❌ WRONG - Higher layer depending on lower detail
❌ WRONG - Circular dependencies
```

---

## QUICK REFERENCE TABLE

| Concept | Definition | Location |
|---------|-----------|----------|
| **Encapsulation** | Bundle data + validation | schemas.py |
| **Abstraction** | Hide complexity, show essentials | base.py |
| **Inheritance** | Child extends parent | hf_local.py |
| **Polymorphism** | Same interface, different behavior | bot.py |
| **Composition** | Objects contain other objects | bot.py |
| **Dependency Inj.** | Pass dependencies, don't create | bot.py, main.py |
| **ABC** | Force implementation of methods | base.py |
| **Layering** | Organize into horizontal layers | All modules |

---

## PRACTICE EXERCISES

### Exercise 1: Create MockClient (Polymorphism + Testing)
```python
# File: app/clients/mock.py
class MockClient(LLMClient):
    def generate(self, req: LLMRequest) -> LLMResponse:
        return LLMResponse(
            text="1) Check logs\n2) Check metrics",
            model_name="mock",
            usage={"latency_ms": 10}
        )

# Test with: bot = ResilienceBot(MockClient())
```

### Exercise 2: Create RetryClient (Composition + Wrapping)
```python
# File: app/clients/retry.py
class RetryClient(LLMClient):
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

# Use with: client = RetryClient(HFLocalClient(), max_retries=3)
```

### Exercise 3: Create OpenAIClient (Inheritance)
```python
# File: app/clients/openai_client.py
class OpenAIClient(LLMClient):
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model_name = "gpt-3.5-turbo"
    
    def generate(self, req: LLMRequest) -> LLMResponse:
        # Call OpenAI API with req.messages
        # Return LLMResponse
        pass

# Use with: bot = ResilienceBot(OpenAIClient())
```

---

**Master these concepts and you'll write clean, maintainable, extensible code! 🎓**
