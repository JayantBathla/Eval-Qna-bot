from src.runner import call_model, answer_question
from src.retrieval import build_index

# ----------------------------------------
# Test all model APIs
# ----------------------------------------

PROMPT = "Say 'hello' in one word."

for model in ["gpt", "groq"]:
    print(f"\nTesting {model}...")

    try:
        result = call_model(model, PROMPT)

        print(
            f"{model:<8} | "
            f"Response: {result['text']!r} | "
            f"Cost: ${result['cost']:.6f} | "
            f"Latency: {result['latency']:.2f}s"
        )

    except Exception as e:
        print(f"{model:<8} | ERROR: {e}")


# ----------------------------------------
# Build the vector database
# ----------------------------------------

print("\nBuilding ChromaDB index...")

build_index()


# ----------------------------------------
# Test Retrieval-Augmented Generation
# ----------------------------------------

print("\nTesting RAG...\n")

result = answer_question(
    "gpt",
    "How do I share a Notion page with someone?"
)

print("Answer:\n")
print(result["text"])