"""
MAIN ENTRY POINT
================

OOP Architecture Overview:
┌─────────────────┐
│   main.py       │  CLI Layer
├─────────────────┤
│  ResilienceBot  │  Orchestration Layer
├─────────────────┤
│   LLMClient     │  Abstract Interface
├─────────────────┤
│ HFLocalClient   │  Concrete Implementation
├─────────────────┤
│ Transformers    │  External Library
└─────────────────┘

Dependency Flow:
    User Input
        ↓
    main() loads config, creates instances
        ↓
    ResilienceBot.ask() orchestrates
        ↓
    HFLocalClient.generate() does work
        ↓
    Print response to user

Layers:
- Each layer depends ONLY on layers BELOW it
- Can change implementation without affecting layers above
- Example: Swap HFLocalClient for OpenAIClient without changing main()
"""

import sys
import os

from dotenv import load_dotenv

from app.clients.hf_local import HFLocalClient
from app.core.bot import ResilienceBot


# ============================================================================
# MAIN FUNCTION
# ============================================================================
def main():
    """
    OOP: LAYERED ARCHITECTURE
    
    Responsibilities:
    1. Load configuration (.env)
    2. Create instances (dependency injection)
    3. Orchestrate execution
    4. Display results
    
    Notice how simple this is? That's because each layer
    handles its own complexity!
    """
    
    # ========================================================================
    # STEP 1: Load Configuration
    # ========================================================================
    # load_dotenv() reads .env file into os.environ
    # This allows os.getenv() calls in other modules
    load_dotenv()
    
    
    # ========================================================================
    # STEP 2: Parse Command Line Arguments
    # ========================================================================
    if len(sys.argv) < 2:
        print("Usage: python -m app.main 'your question here'")
        print("\nExample:")
        print("  python -m app.main 'Why is my service crashing?'")
        return
    
    user_question = sys.argv[1]
    
    
    # ========================================================================
    # STEP 3: Create Instances (Dependency Injection)
    # ========================================================================
    # OOP: Create concrete implementation
    print("\n🚀 Initializing ResilienceBot...\n")
    client = HFLocalClient()
    
    # OOP: Inject into orchestrator
    bot = ResilienceBot(client)
    
    
    # ========================================================================
    # STEP 4: Get Response
    # ========================================================================
    print(f"💬 Your question: {user_question}\n")
    response = bot.ask(user_question)
    
    
    # ========================================================================
    # STEP 5: Display Results
    # ========================================================================
    if response.error:
        print(f"❌ Error: {response.error}")
    else:
        print("📝 ResilienceBot:\n")
        print(response.text)
        print(f"\n✅ Model: {response.model_name} | Latency: {response.usage.get('latency_ms')} ms")


# ============================================================================
# SCRIPT ENTRY POINT
# ============================================================================
if __name__ == "__main__":
    """
    This is the standard Python pattern for executables.
    - If script is run directly: main() executes
    - If script is imported: main() does NOT execute
    """
    main()
