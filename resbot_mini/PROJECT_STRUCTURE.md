# ResBot Mini - Project Structure & Quick Reference

## 📁 Directory Structure

```
resbot_mini/
├── README.md                          # Main learning guide
├── OOP_CONCEPTS.md                    # OOP reference with examples
├── requirements.txt                   # Python dependencies
├── .env                              # Configuration (single source of truth)
│
└── app/                              # Application package
    ├── __init__.py                   # Package marker
    │
    ├── main.py                       # LAYER 1: PRESENTATION
    │                                 # - CLI entry point
    │                                 # - User interaction
    │
    ├── core/                         # Core logic
    │   ├── __init__.py
    │   ├── schemas.py                # SCHEMAS: Data structures with Pydantic
    │   │                             # - ChatMessage (role + content)
    │   │                             # - LLMRequest (messages + params)
    │   │                             # - LLMResponse (output + metadata)
    │   │
    │   └── bot.py                    # LAYER 2: ORCHESTRATION
    │                                 # - ResilienceBot class
    │                                 # - ask() method
    │                                 # - Dependency injection
    │
    ├── clients/                      # LLM Client implementations
    │   ├── __init__.py
    │   ├── base.py                   # LAYER 3: ABSTRACTION
    │   │                             # - LLMClient (Abstract Base Class)
    │   │                             # - Defines contract for all clients
    │   │
    │   └── hf_local.py               # LAYER 4: IMPLEMENTATION
    │                                 # - HFLocalClient (concrete class)
    │                                 # - Loads T5 model locally
    │                                 # - Handles inference
    │
    └── utils/                        # Utility functions
        ├── __init__.py
        └── logger.py                 # Logging configuration
```

---

## 🔄 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER INPUT (CLI)                           │
│        python -m app.main "Why is my service down?"             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MAIN.PY ENTRY POINT                          │
│  1. load_dotenv()              (load .env configuration)        │
│  2. client = HFLocalClient()   (create implementation)          │
│  3. bot = ResilienceBot(client) (dependency injection)          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│              RESILIENCEBOT.ASK() - ORCHESTRATION                │
│  1. Read system_prompt from .env                                │
│  2. Build LLMRequest (ChatMessage list + parameters)            │
│  3. Call client.generate(req)                                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│           HFLOCALCLIENT.GENERATE() - IMPLEMENTATION             │
│  1. _build_prompt()      (assemble system + user message)       │
│  2. _tokenize()          (convert text → token IDs)             │
│  3. _generate_text()     (run model inference)                  │
│  4. _postprocess()       (format output)                        │
│  5. Return LLMResponse                                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  LMMRESPONSE RETURNED                           │
│  - text: "Checklist: 1) Check logs..."                          │
│  - model_name: "flan-t5-base"                                   │
│  - usage: {latency_ms: 2341}                                    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   MAIN.PY DISPLAY RESULT                        │
│  print(response.text)                                           │
│  print(f"Latency: {response.usage['latency_ms']} ms")           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 OOP Concepts Per File

| File | OOP Concepts | Description |
|------|--------------|-------------|
| **schemas.py** | Encapsulation<br>Data Contracts | Pydantic models for type safety<br>ChatMessage, LLMRequest, LLMResponse |
| **base.py** | Abstraction<br>Abstract Base Class | Defines interface contract<br>LLMClient with abstract generate() |
| **hf_local.py** | Inheritance<br>Encapsulation<br>Polymorphism | Implements LLMClient<br>Hides model loading complexity<br>Provides generate() implementation |
| **bot.py** | Composition<br>Dependency Injection<br>Orchestration | HAS-A relationship with client<br>Receives client via constructor<br>Builds request and delegates |
| **main.py** | Dependency Injection<br>Instantiation | Creates instances<br>Injects dependencies<br>Calls bot.ask() |

---

## 📝 Configuration (.env)

```properties
# Model Selection
RESBOT_MODEL_NAME=google/flan-t5-base

# Generation Parameters
RESBOT_MAX_NEW_TOKENS=128        # Response length
RESBOT_DO_SAMPLE=1               # 1=Sampling, 0=Beam Search
RESBOT_TEMPERATURE=0.7           # Randomness (0=deterministic, 2=creative)
RESBOT_TOP_P=0.9                 # Nucleus sampling threshold

# Logging
RESBOT_LOG_LEVEL=INFO            # Log verbosity

# System Instructions
RESBOT_SYSTEM_PROMPT=You are ResilienceBot...
```

**Key Principle:** Single source of truth for configuration!
- No hardcoded values in code
- Can change behavior without editing Python
- Environment-specific settings possible

---

## 🚀 How to Extend

### Add a New Client Implementation

```python
# 1. Create file: app/clients/my_client.py
# 2. Inherit from LLMClient
# 3. Implement generate() method
# 4. Update main.py: client = MyClient()
# 5. Everything else stays the same!

class MyClient(LLMClient):
    def generate(self, req: LLMRequest) -> LLMResponse:
        # Your implementation
        pass
```

### Add Retry Logic

```python
# Wrap any client with retry logic
from app.clients.retry import RetryClient

client = RetryClient(HFLocalClient(), max_retries=3)
bot = ResilienceBot(client)
```

### Change Behavior

Just edit `.env` - no code changes!
- Change model
- Change temperature (must set RESBOT_DO_SAMPLE=1 first!)
- Change max tokens
- Change system prompt

---

## ✨ Key Design Principles

### 1. Single Responsibility Principle (SRP)
```
Each class has ONE job:
- ChatMessage: Store message data
- LLMClient: Define client interface
- HFLocalClient: Load model and generate
- ResilienceBot: Orchestrate flow
- main.py: Handle CLI
```

### 2. Open/Closed Principle (OCP)
```
Open for extension, closed for modification:
- Add new clients WITHOUT changing Bot, main, etc.
- Add new features by wrapping (RetryClient, CacheClient)
- Don't modify existing code, extend it
```

### 3. Liskov Substitution Principle (LSP)
```
Any LLMClient can be swapped:
bot = ResilienceBot(HFLocalClient())    ✅
bot = ResilienceBot(OpenAIClient())     ✅
bot = ResilienceBot(MockClient())       ✅
bot = ResilienceBot(RetryClient(...))   ✅
All work the same way!
```

### 4. Interface Segregation Principle (ISP)
```
LLMClient only has essential method:
- generate() - what clients MUST implement
- Other methods are private/helper
```

### 5. Dependency Inversion Principle (DIP)
```
Depend on abstractions, not concretions:
❌ BOT depends on HFLocalClient (concrete)
✅ Bot depends on LLMClient (abstract)
✅ HFLocalClient depends on LLMClient (abstract)
```

---

## 🧪 Testing Strategy

### Test with MockClient (No Model Loading)
```python
def test_bot_ask():
    mock_client = MockClient()
    bot = ResilienceBot(mock_client)
    
    response = bot.ask("Why is my service down?")
    
    assert response.text == "mock response"
    assert response.model_name == "mock"
    assert response.usage["latency_ms"] == 10

# Execution time: < 1 second (no model loading!)
```

### Test with Real Client (Integration Test)
```python
def test_bot_with_real_model():
    client = HFLocalClient()
    bot = ResilienceBot(client)
    
    response = bot.ask("Why is my service down?")
    
    assert len(response.text) > 0
    assert response.error is None

# Execution time: 10+ seconds (model loading + inference)
```

---

## 📚 Learning Resources

### Inside This Project

1. **README.md** - Start here! Complete learning guide
2. **OOP_CONCEPTS.md** - Detailed OOP explanations
3. **Code Comments** - Extensive comments in every file explaining concepts

### External Resources

- Python ABC documentation
- Pydantic documentation
- SOLID principles
- Design patterns (Factory, Strategy, Decorator)

---

## 🎓 Learning Outcomes

By studying ResBot Mini, you'll understand:

✅ **Encapsulation** - Bundle data with types and validation
✅ **Abstraction** - Hide complexity, define contracts
✅ **Inheritance** - Extend base functionality
✅ **Polymorphism** - Use different implementations transparently
✅ **Composition** - Objects containing other objects
✅ **Dependency Injection** - Pass dependencies, don't create
✅ **Abstract Base Classes** - Force interface contracts
✅ **Layered Architecture** - Organize code by concerns
✅ **SOLID Principles** - Write maintainable code
✅ **Testing** - Test with mocks without dependencies

---

## 🔗 Module Relationships

```
┌─────────────────────────────────────────────────────┐
│                  main.py                            │
│         (imports and orchestrates)                  │
└──────┬──────────────────────────┬──────────────────┘
       │                          │
       ▼                          ▼
  HFLocalClient          ResilienceBot
       │                          │
       │                          │
       └──────────────┬───────────┘
                      │
                      ▼
                  LLMClient (ABC)
                      │
                      ▼
                 Schemas.py
```

---

## 💡 Key Takeaways

1. **Use Abstraction** to define contracts (LLMClient)
2. **Use Inheritance** when is-a relationship (HFLocalClient IS-A LLMClient)
3. **Use Composition** when has-a relationship (Bot HAS-A Client)
4. **Use Dependency Injection** to enable testing and flexibility
5. **Use Layers** to separate concerns
6. **Use Encapsulation** to hide implementation
7. **Use Type Hints** for clarity and IDE support
8. **Use Configuration** for environment-specific settings

---

**This minimal project teaches everything you need to write clean, professional Python code! 🚀**
