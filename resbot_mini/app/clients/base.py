"""
BASE CLIENT MODULE - Abstract Interface
========================================

OOP Concepts Demonstrated:
1. ABSTRACTION - Define "what" without "how"
2. INHERITANCE - Foundation for all client implementations
3. POLYMORPHISM - Different clients, same interface

Why Abstract Base Class?
- Forces all subclasses to implement generate()
- If someone forgets, Python raises TypeError immediately
- Documents the contract: "Any LLM client MUST have generate()"

Contract (Interface):
    Input:  LLMRequest (messages, temperature, tokens, etc.)
    Output: LLMResponse (text, model_name, usage, error)
"""

from abc import ABC, abstractmethod
from app.core.schemas import LLMRequest, LLMResponse


# ============================================================================
# ABSTRACT BASE CLASS - LLMClient
# ============================================================================
class LLMClient(ABC):
    """
    OOP: ABSTRACTION (Abstract Base Class)
    
    This is the interface (contract) that ALL LLM clients must follow.
    
    Think of it like a restaurant menu:
    - Menu says "Burger: ground beef on bun"
    - Different restaurants implement it differently
    - But they ALL follow the same interface
    
    Similarly:
    - LLMClient says "generate(req) → response"
    - HFLocalClient implements with local model
    - OpenAIClient implements with API calls
    - BothBUT follow the same interface
    
    Benefits:
    1. Bot doesn't care WHICH client it has
    2. Can swap clients without changing Bot code
    3. Easy to add new clients later
    4. Easy to mock for testing
    """
    
    @abstractmethod
    def generate(self, req: LLMRequest) -> LLMResponse:
        """
        OOP: ABSTRACT METHOD
        
        Every subclass MUST implement this method.
        If you forget, Python raises: TypeError
        
        Args:
            req (LLMRequest): The request with messages, parameters
            
        Returns:
            LLMResponse: The response with generated text
            
        Raises:
            ValueError: If validation fails
            Exception: If model inference fails
            
        Subclasses must implement like:
            class MyClient(LLMClient):
                def generate(self, req: LLMRequest) -> LLMResponse:
                    # Actually implement the logic here
                    return LLMResponse(...)
        """
        pass
