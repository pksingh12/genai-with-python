"""
HUGGINGFACE LOCAL CLIENT - Concrete Implementation
===================================================

OOP Concepts Demonstrated:
1. INHERITANCE - Extends LLMClient (parent class)
2. POLYMORPHISM - Implements generate() in its own way
3. ENCAPSULATION - Hides model loading, tokenization details
4. ABSTRACTION - User only sees generate(), not internals

Execution Flow:
    User Question
         ↓
    generate(req) called
         ↓
    1. Build prompt (assemble system + user message)
    2. Tokenize (convert text → numbers)
    3. Run inference (model.generate())
    4. Decode (convert numbers → text)
    5. Post-process (format output)
    6. Return LLMResponse
"""

import os
import time
from typing import Optional

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

from app.clients.base import LLMClient
from app.core.schemas import LLMRequest, LLMResponse


# ============================================================================
# CONCRETE CLIENT - HFLocalClient
# ============================================================================
class HFLocalClient(LLMClient):
    """
    OOP: INHERITANCE + POLYMORPHISM
    
    Inherits from LLMClient (parent class).
    Implements generate() method in its own specific way.
    
    Instance Variables (ENCAPSULATION):
    - self.model: The actual T5 model (loaded once at startup)
    - self.tokenizer: Converts text ↔ tokens
    - self.device: CPU or GPU
    - self.model_name: Which model we're using
    
    Why load in __init__?
    - Model is EXPENSIVE to load (takes seconds)
    - Load ONCE, reuse many times
    - Not every generate() call needs to reload
    """
    
    def __init__(self):
        """
        OOP: ENCAPSULATION - Hide initialization complexity
        
        What happens inside (hidden from user):
        1. Read model name from .env
        2. Download model from HuggingFace (if not cached)
        3. Load tokenizer
        4. Move model to device (CPU/GPU)
        5. Set to evaluation mode
        
        User just does: client = HFLocalClient()
        They don't need to know all these details!
        """
        # Read configuration from environment
        self.model_name = os.getenv("RESBOT_MODEL_NAME", "google/flan-t5-base")
        
        print(f"🤖 Loading model: {self.model_name}")
        t0 = time.time()
        
        # Load tokenizer (converts text ↔ tokens)
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        # Load model weights from HuggingFace
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
        
        # Determine device (CPU for this mini version)
        self.device = torch.device("cpu")
        self.model.to(self.device)
        
        # Evaluation mode: disable dropout, batch norm becomes fixed
        self.model.eval()
        
        elapsed = time.time() - t0
        print(f"✅ Model loaded in {elapsed:.2f}s\n")
    
    
    # ========================================================================
    # PRIVATE METHODS (prefixed with _)
    # These are implementation details, user doesn't call them directly
    # ========================================================================
    
    def _build_prompt(self, req: LLMRequest) -> str:
        """
        OOP: ENCAPSULATION - Private method
        
        Assembles system prompt + user question into single prompt text.
        This is an INTERNAL step - user doesn't call this!
        
        Prompt Engineering Trick:
        - Add context to help model understand the task
        - Format consistently so model learns the pattern
        - Pre-fill start of response to guide generation
        
        Returns:
            str: Full prompt to pass to model
        """
        # Extract system and user messages
        system_msg = None
        user_msg = None
        
        for msg in req.messages:
            if msg.role == "system":
                system_msg = msg.content
            elif msg.role == "user":
                user_msg = msg.content
        
        # Build the prompt
        prompt = f"{system_msg}\n\nQuestion: {user_msg}\n\nAnswer:"
        return prompt
    
    
    def _tokenize(self, prompt: str) -> dict:
        """
        OOP: ENCAPSULATION - Private method
        
        Converts text prompt into numerical tokens that the model understands.
        
        What happens:
            Text: "What is AI?"
                ↓
            Tokenizer breaks into subwords
                ↓
            Numbers: [1234, 567, 891, ...]
        
        Returns:
            dict: Tokenized input ready for model.generate()
        """
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",        # PyTorch tensors
            truncation=True,             # Cut long prompts to 512 tokens
            max_length=512
        ).to(self.device)
        
        return inputs
    
    
    def _generate_text(self, inputs: dict, req: LLMRequest) -> str:
        """
        OOP: ENCAPSULATION - Private method
        
        Runs the actual model inference.
        
        Two modes:
        1. Sampling (random, creative) - uses temperature
        2. Beam Search (deterministic) - explores multiple paths
        
        Temperature Effect:
        - 0.0 = always pick most likely token (deterministic)
        - 0.7 = balanced (some randomness)
        - 2.0 = very random, creative
        
        Returns:
            str: Generated text
        """
        do_sample = os.getenv("RESBOT_DO_SAMPLE", "0") == "1"
        temperature = req.temperature or 0.0
        top_p = req.top_p or 1.0
        
        with torch.no_grad():  # Disable gradient calculation (faster, uses less memory)
            if do_sample:
                # Sampling mode: uses temperature
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=req.max_new_tokens,
                    do_sample=True,
                    temperature=max(0.1, temperature),  # Min 0.1 to avoid issues
                    top_p=top_p,
                    num_beams=1,  # Sampling doesn't use beams
                )
            else:
                # Beam search mode: temperature is IGNORED
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=req.max_new_tokens,
                    do_sample=False,
                    num_beams=2,  # Explore 2 paths
                    early_stopping=True,
                    length_penalty=1.0,
                )
        
        # Decode: convert token IDs back to text
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return generated_text
    
    
    def _postprocess(self, text: str) -> str:
        """
        OOP: ENCAPSULATION - Private method
        
        Cleans up generated text:
        - Remove unwanted whitespace
        - Ensure proper formatting
        - Extract clean response
        
        Returns:
            str: Cleaned text
        """
        text = (text or "").strip()
        
        # If model included extra context, extract just the answer
        if "\n\nAnswer:" in text:
            text = text.split("\n\nAnswer:")[-1].strip()
        
        return text
    
    
    # ========================================================================
    # PUBLIC METHOD - generate()
    # This is what users call. Everything else is HIDDEN!
    # ========================================================================
    
    def generate(self, req: LLMRequest) -> LLMResponse:
        """
        OOP: POLYMORPHISM - Implements inherited abstract method
        
        Public interface that users/Bot calls.
        Takes request → returns response.
        
        All internal complexity hidden behind this simple method.
        
        Args:
            req (LLMRequest): Messages, parameters, context
            
        Returns:
            LLMResponse: Generated text with metadata
        """
        try:
            # Measure execution time
            t0 = time.time()
            
            # Step 1: Build the prompt
            prompt = self._build_prompt(req)
            
            # Step 2: Tokenize the prompt
            inputs = self._tokenize(prompt)
            
            # Step 3: Run model inference
            generated = self._generate_text(inputs, req)
            
            # Step 4: Post-process the output
            text = self._postprocess(generated)
            
            # Measure latency
            latency_ms = int((time.time() - t0) * 1000)
            
            # Return structured response
            return LLMResponse(
                text=text,
                model_name=self.model_name,
                usage={"latency_ms": latency_ms},
                metadata=req.metadata
            )
        
        except Exception as e:
            # If anything goes wrong, return error response
            return LLMResponse(
                text="",
                model_name=self.model_name,
                error=str(e),
                metadata=req.metadata
            )
