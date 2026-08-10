import os

from dotenv import load_dotenv
from google import genai
from openai import OpenAI
from mistralai.client import Mistral
import cohere

load_dotenv()


# ==========================================
# GEMINI
# ==========================================

def ask_gemini(prompt):

    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text


# ==========================================
# GROK
# ==========================================

def ask_grok(prompt):

    client = OpenAI(
        api_key=os.getenv("XAI_API_KEY"),
        base_url="https://api.x.ai/v1"
    )

    response = client.chat.completions.create(
        model="grok-3-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


# ==========================================
# MISTRAL
# ==========================================

def ask_mistral(prompt):

    client = Mistral(
        api_key=os.getenv("MISTRAL_API_KEY")
    )

    response = client.chat.complete(
        model="mistral-small-latest",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


# ==========================================
# COHERE
# ==========================================

def ask_cohere(prompt):

    client = cohere.ClientV2(
        api_key=os.getenv("COHERE_API_KEY")
    )

    response = client.chat(
        model="command-a-03-2025",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.message.content[0].text


# ==========================================
# HEAVY TASK DETECTOR
# ==========================================

def is_heavy_task(prompt):

    heavy_keywords = [
        "complete seo audit",
        "full seo audit",
        "website audit",
        "technical seo",
        "complete seo fix",
        "full website",
        "analyze entire website",
        "detailed analysis",
        "deep analysis",
        "comprehensive analysis",
        "large code",
        "analyze codebase",
        "long document"
    ]

    prompt_lower = prompt.lower()

    for keyword in heavy_keywords:

        if keyword in prompt_lower:
            return True

    return False


# ==========================================
# AI ROUTER
# ==========================================

def ask_ai(prompt):

    heavy_task = is_heavy_task(prompt)

    if heavy_task:

        providers = [
            "Mistral",
            "Grok",
            "Cohere",
            "Gemini"
        ]

        print("\nHeavy task detected.")

    else:

        providers = [
            "Gemini",
            "Grok",
            "Mistral",
            "Cohere"
        ]

        print("\nNormal task detected.")

    for provider in providers:

        print(f"Trying {provider}...")

        try:

            if provider == "Gemini":

                if not os.getenv("GEMINI_API_KEY"):
                    raise Exception(
                        "GEMINI_API_KEY not found"
                    )

                return ask_gemini(prompt)


            elif provider == "Grok":

                if not os.getenv("XAI_API_KEY"):
                    raise Exception(
                        "XAI_API_KEY not found"
                    )

                return ask_grok(prompt)


            elif provider == "Mistral":

                if not os.getenv("MISTRAL_API_KEY"):
                    raise Exception(
                        "MISTRAL_API_KEY not found"
                    )

                return ask_mistral(prompt)


            elif provider == "Cohere":

                if not os.getenv("COHERE_API_KEY"):
                    raise Exception(
                        "COHERE_API_KEY not found"
                    )

                return ask_cohere(prompt)


        except Exception as error:

            print(f"{provider} failed:")
            print(error)

            continue


    return (
        "All AI providers failed. "
        "Please check your API keys, "
        "quota and internet connection."
    )