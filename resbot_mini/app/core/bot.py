"""
RESILIENCE BOT - Application Logic Layer
=========================================

OOP Concepts Demonstrated:
1. COMPOSITION - Bot HAS-A client (not IS-A client)
2. DEPENDENCY INJECTION - Client passed to __init__
3. ABSTRACTION - Bot doesn't care WHICH client it has
4. ENCAPSULATION - Hides orchestration logic

Architecture:
    ResilienceBot (orchestrator)
         ↓
    Takes LLMRequest
         ↓
    Delegates to client.generate()
         ↓
    Returns LLMResponse
    
Bot's job: Build the request, call client
Client's job: Actually generate text
"""

import os
from app.clients.base import LLMClient
from app.core.schemas import ChatMessage, LLMRequest, LLMResponse


# ============================================================================
# DEFAULT SYSTEM PROMPT
# ============================================================================
DEFAULT_SYSTEM_PROMPT = """You are ResilienceBot, a helpful SRE troubleshooting assistant.

Your job is to help diagnose and fix production issues.

Guidelines:
- Be specific and actionable
- Mention tools to check (logs, metrics, traces)
- Provide step-by-step instructions
- Don't make assumptions without stating them"""


# ============================================================================
# MAIN BOT CLASS
# ============================================================================
class ResilienceBot:
    """
    OOP: COMPOSITION + DEPENDENCY INJECTION
    
    The Bot COMPOSES (contains) an LLMClient.
    It does NOT inherit from LLMClient.
    
    Why HAS-A (Composition) instead of IS-A (Inheritance)?
    - Bot is NOT a type of LLMClient
    - Bot is an ORCHESTRATOR that USES a client
    - This keeps responsibilities separate
    
    Dependency Injection Benefits:
    1. TESTABLE: Can inject MockClient for testing
    2. FLEXIBLE: Can swap HFLocalClient ↔ OpenAIClient anytime
    3. LOOSE COUPLING: Bot doesn't depend on specific client implementation
    
    Example Usage:
        # Can use any client!
        client = HFLocalClient()  # or OpenAIClient(), etc.
        bot = ResilienceBot(client)
        
        response = bot.ask("Why is my service down?")
        print(response.text)
    """
    
    def __init__(self, client: LLMClient):
        """
        OOP: DEPENDENCY INJECTION
        
        Instead of creating client internally:
            ❌ BAD:  self.client = HFLocalClient()
        
        We accept it as parameter:
            ✅ GOOD: self.client = client
        
        Why?
        - Separates concerns (Bot doesn't create clients)
        - Enables testing (inject mock client)
        - Enables flexibility (swap clients anytime)
        
        Args:
            client (LLMClient): Any implementation of LLMClient
                              (HFLocalClient, OpenAIClient, MockClient, etc.)
        """
        self.client = client  # Dependency injection!
    
    
    def ask(self, user_question: str) -> LLMResponse:
        """
        OOP: ABSTRACTION + ORCHESTRATION
        
        Public interface that users call.
        Orchestrates the flow:
        
        1. Load configuration from environment
        2. Build LLMRequest (assemble all parameters)
        3. Delegate to client.generate()
        4. Return response
        
        All complexity orchestrated here, but implementation hidden.
        
        Args:
            user_question (str): The user's question
            
        Returns:
            LLMResponse: Generated answer with metadata
        """
        
        # ====================================================================
        # STEP 1: Load Configuration from Environment
        # ====================================================================
        # Why from .env? Because it allows changing behavior without code changes!
        system_prompt = os.getenv("RESBOT_SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT).strip()
        
        # Optional: Dynamic context that can be set at runtime
        dynamic_context = os.getenv("RESBOT_CONTEXT", "").strip()
        
        
        # ====================================================================
        # STEP 2: Build LLMRequest (Data Contract)
        # ====================================================================
        # OOP: Create a structured request using Pydantic schema
        # This ensures data is valid before passing to client
        
        req = LLMRequest(
            # The conversation: system instruction + user question
            messages=[
                ChatMessage(
                    role="system",
                    content=system_prompt
                ),
                ChatMessage(
                    role="user",
                    content=user_question
                ),
            ],
            
            # Generation parameters (read from environment)
            max_new_tokens=int(os.getenv("RESBOT_MAX_NEW_TOKENS", "256")),
            temperature=float(os.getenv("RESBOT_TEMPERATURE", "0.7")),
            top_p=float(os.getenv("RESBOT_TOP_P", "0.9")),
            
            # Optional context
            context=dynamic_context,
            
            # Metadata for tracking/debugging
            metadata={"component": "ResilienceBot"}
        )
        
        
        # ====================================================================
        # STEP 3: Delegate to Client
        # ====================================================================
        # OOP: POLYMORPHISM
        # Call generate() on client - doesn't matter WHICH client!
        # Bot just trusts it implements the interface
        
        response = self.client.generate(req)
        
        
        # ====================================================================
        # STEP 4: Return Response
        # ====================================================================
        return response
