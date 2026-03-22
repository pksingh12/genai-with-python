"""
SCHEMAS MODULE - Data Structures with Type Safety
================================================

OOP Concepts Demonstrated:
1. ENCAPSULATION - Grouping data with built-in validation
2. ABSTRACTION - Hide validation complexity using Pydantic
3. DATA CONTRACTS - Define exact structure passed between layers

Why Schemas Matter:
- Type safety: Prevents passing wrong data types
- Validation: Ensures data meets requirements automatically
- Documentation: Code itself documents expected data structure
- IDE Support: Autocomplete works because types are explicit

Pydantic Benefit: Automatically validates data when creating instances
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ============================================================================
# SCHEMA 1: ChatMessage
# ============================================================================
class ChatMessage(BaseModel):
    """
    OOP: DATA ENCAPSULATION
    Bundles role + content together with automatic validation.
    
    Example:
        msg = ChatMessage(role="user", content="Help me debug")
        print(msg.role)      # "user"
        print(msg.content)   # "Help me debug"
        
    Validation:
        ChatMessage(role=123, content="x")  # ❌ ERROR: role must be string
        ChatMessage(role="user")             # ❌ ERROR: content required
    """
    role: str           # Who is speaking? "system", "user", "assistant"
    content: str        # What are they saying?


# ============================================================================
# SCHEMA 2: LLMRequest
# ============================================================================
class LLMRequest(BaseModel):
    """
    OOP: DATA CONTRACT
    Defines exact structure passed from Bot → Client.
    All layers agree on this format.
    
    Data Flow:
        Bot.ask() creates LLMRequest
                        ↓
        Passes to Client.generate()
                        ↓
        Client knows exactly what fields to expect
        
    Example:
        req = LLMRequest(
            messages=[
                ChatMessage(role="system", content="Be helpful"),
                ChatMessage(role="user", content="Debug my service")
            ],
            temperature=0.7,
            max_new_tokens=128
        )
    """
    
    # REQUIRED FIELDS (no defaults)
    messages: List[ChatMessage]  # Conversation: system prompt + user question
    
    # OPTIONAL FIELDS (have defaults)
    max_new_tokens: int = 256    # How long should response be? (in tokens)
    temperature: float = 0.0     # Randomness: 0.0=deterministic, 2.0=creative
    top_p: float = 1.0           # Nucleus sampling: keep top X% probability mass
    
    context: str = ""            # Optional: extra runtime context
    metadata: Dict[str, Any] = Field(default_factory=dict)  # Tracking info


# ============================================================================
# SCHEMA 3: LLMResponse
# ============================================================================
class LLMResponse(BaseModel):
    """
    OOP: DATA CONTRACT
    Defines exact structure returned from Client → Bot → User.
    
    Data Flow:
        Client.generate() returns LLMResponse
                        ↓
        Bot.ask() returns to main.py
                        ↓
        main.py prints response.text
        
    Example:
        resp = client.generate(req)
        print(resp.text)            # The actual answer
        print(resp.model_name)      # Which model generated it
        print(resp.usage)           # How long did it take?
    """
    
    # Response content
    text: str                       # The generated answer
    model_name: str                 # Which model generated this? "flan-t5-base"
    
    # Metadata about the response
    usage: Dict[str, Any] = Field(default_factory=dict)  # latency_ms, tokens, etc.
    metadata: Dict[str, Any] = Field(default_factory=dict)  # Echo back request metadata
    
    # Error handling
    error: Optional[str] = None     # Was there an error? (None = success)
