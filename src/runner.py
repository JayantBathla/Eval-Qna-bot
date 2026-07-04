import os
import time

from dotenv import load_dotenv

from src.config import MODELS

load_dotenv()


def call_model(model_key: str, prompt: str) -> dict:
    """
    Send a prompt to the selected LLM and return:
        - generated text
        - input tokens
        - output tokens
        - estimated cost
        - latency

    This function hides provider-specific implementation details so the
    rest of the evaluation pipeline can call every model in the same way.
    """

    cfg = MODELS[model_key]

    start_time = time.time()

    # -------------------------------
    # OpenAI
    # -------------------------------
    if cfg["provider"] == "openai":

        from openai import OpenAI

        client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )

        response = client.chat.completions.create(
            model=cfg["model"],
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=512,
            temperature=0
        )

        text = response.choices[0].message.content

        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

    # -------------------------------
    # Gemini
    # -------------------------------
    elif cfg["provider"] == "google":

        import google.generativeai as genai

        genai.configure(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        model = genai.GenerativeModel(
            cfg["model"]
        )

        while True:
            try:
                response = model.generate_content(prompt)
                break
            except Exception as e:
                if "429" in str(e):
                    print("Gemini rate limit reached. Waiting 35 seconds...")
                    time.sleep(35)
                else:
                    raise

        text = response.text

        input_tokens = response.usage_metadata.prompt_token_count
        output_tokens = response.usage_metadata.candidates_token_count

    # -------------------------------
    # Groq
    # -------------------------------
    elif cfg["provider"] == "groq":

        from groq import Groq

        client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        )

        response = client.chat.completions.create(
            model=cfg["model"],
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=512,
            temperature=0
        )

        text = response.choices[0].message.content

        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens

    else:
        raise ValueError(f"Unsupported provider: {cfg['provider']}")

    latency = time.time() - start_time

    cost = (
        (input_tokens / 1_000_000) * cfg["in_price"]
        +
        (output_tokens / 1_000_000) * cfg["out_price"]
    )

    return {
        "text": text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": cost,
        "latency": latency
    }

def answer_question(model_key: str, question: str, k: int = 5) -> dict:
    """
    Answer a question using Retrieval-Augmented Generation (RAG).
    """

    from src.retrieval import retrieve

    # Retrieve the most relevant chunks
    retrieved_chunks = retrieve(question, top_k=k)

    # Combine them into a single context string
    context = "\n\n".join(retrieved_chunks)

    # Build the prompt
    prompt = f"""
You are an expert Notion Help Center assistant.

Your task is to answer the user's question using ONLY the retrieved context provided below.

Instructions:

- Use ONLY information found in the retrieved context.
- Do NOT use outside knowledge.
- If the context does not contain enough information, respond exactly:
  "I don't know."
- Do not guess or hallucinate.
- Keep the answer concise but complete.
- If the answer requires multiple steps, present them as a numbered list.
- Preserve important names of menus, buttons, and settings exactly as they appear in the context.

Retrieved Context:
{context}

User Question:
{question}

Answer:
"""

    # Generate the answer
    result = call_model(model_key, prompt)

    # Save retrieved chunks for later evaluation
    result["context"] = retrieved_chunks

    return result