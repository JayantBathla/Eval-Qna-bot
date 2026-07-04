"""
Central configuration for all supported LLMs.

This file serves as the single source of truth for
the models available in the evaluation harness.
"""

MODELS = {
    "gpt": {
        "provider": "openai",
        "model": "gpt-4o-mini",
        "in_price": 0.15,
        "out_price": 0.60,
    },

    "groq": {
        "provider": "groq",
        "model": "llama-3.3-70b-versatile",
        "in_price": 0.0,
        "out_price": 0.0,
    }
}