"""
Azure Translator Preview API — Python Reference
API Version: 2025-10-01-preview

Comprehensive Python equivalent of all curl examples from the documentation.
Covers NMT, LLM (GPT-4o), tone, gender, profanity, adaptive translation,
HTML, multi-target, multi-input, auto-detect, and auth methods.

Usage:
    pip install requests python-dotenv
    cp .env.example .env  # fill in your key
    python translator.py
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
ENDPOINT = os.getenv(
    "AZURE_TRANSLATOR_ENDPOINT",
    "https://newgpt-4o-project-resource-llm.cognitiveservices.azure.com",
).rstrip("/")

API_VERSION = "2025-10-01-preview"
SUBSCRIPTION_KEY = os.getenv("AZURE_TRANSLATOR_KEY", "<your-foundry-resource-key>")
DEPLOYMENT_NAME = os.getenv("AZURE_DEPLOYMENT_NAME", "gpt-4o-newtest")
REGION = os.getenv("AZURE_LOCATION", "eastus2")

TRANSLATE_URL = f"{ENDPOINT}/translator/text/translate?api-version={API_VERSION}"


# ---------------------------------------------------------------------------
# Core Translation Function
# ---------------------------------------------------------------------------
def translate(inputs: list[dict], key: str = SUBSCRIPTION_KEY, url: str = TRANSLATE_URL,
              bearer_token: str | None = None) -> dict:
    """
    Send a translation request to the Azure Translator Preview API.

    Args:
        inputs: List of input objects, each with 'text', optional 'language',
                optional 'textType', and required 'targets' array.
        key: Subscription key (ignored if bearer_token is provided).
        url: Full translate endpoint URL.
        bearer_token: If provided, uses Bearer auth instead of subscription key.

    Returns:
        Parsed JSON response dict.
    """
    headers = {"Content-Type": "application/json"}

    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"
    else:
        headers["Ocp-Apim-Subscription-Key"] = key

    body = {"inputs": inputs}

    response = requests.post(url, headers=headers, json=body, timeout=30)
    response.raise_for_status()
    return response.json()


def print_result(label: str, result: dict) -> None:
    """Pretty-print a translation result with a label."""
    print(f"\n{'='*70}")
    print(f"  {label}")
    print(f"{'='*70}")

    for idx, item in enumerate(result.get("value", [])):
        # Show detected language if present
        detected = item.get("detectedLanguage")
        if detected:
            print(f"  Detected: {detected['language']} (confidence: {detected['score']})")

        for t in item.get("translations", []):
            print(f"  [{t['language']}] {t['text']}")

            # NMT indicator
            if "sourceCharacters" in t:
                print(f"       Engine: NMT  |  sourceCharacters: {t['sourceCharacters']}")

            # LLM indicator
            if "instructionTokens" in t:
                print(f"       Engine: LLM  |  instructionTokens: {t['instructionTokens']}, "
                      f"sourceTokens: {t['sourceTokens']}, "
                      f"responseTokens: {t['responseTokens']}, "
                      f"targetTokens: {t['targetTokens']}")
    print()


# ---------------------------------------------------------------------------
# Helper: Get Bearer Token
# ---------------------------------------------------------------------------
def get_bearer_token(key: str = SUBSCRIPTION_KEY, region: str = REGION) -> str:
    """
    Exchange a subscription key for a 10-minute bearer token.
    Uses the regional STS endpoint.
    """
    token_url = f"https://{region}.api.cognitive.microsoft.com/sts/v1.0/issueToken"
    response = requests.post(
        token_url,
        headers={"Ocp-Apim-Subscription-Key": key},
        timeout=10,
    )
    response.raise_for_status()
    return response.text


# ---------------------------------------------------------------------------
# Example 1: Basic NMT Translation
# ---------------------------------------------------------------------------
def example_01_basic_nmt():
    result = translate([{
        "text": "Hello, how are you?",
        "language": "en",
        "targets": [{"language": "es"}],
    }])
    print_result("1. Basic NMT Translation", result)


# ---------------------------------------------------------------------------
# Example 2: LLM Translation (GPT-4o via deploymentName)
# ---------------------------------------------------------------------------
def example_02_llm():
    result = translate([{
        "text": "Doctor is available next Monday. Do you want to schedule an appointment?",
        "language": "en",
        "targets": [{"language": "es", "deploymentName": DEPLOYMENT_NAME}],
    }])
    print_result("2. LLM Translation (GPT-4o)", result)


# ---------------------------------------------------------------------------
# Example 3: LLM with Tone and Gender
# ---------------------------------------------------------------------------
def example_03_tone_gender():
    result = translate([{
        "text": "Doctor is available next Monday. Do you want to schedule an appointment?",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "tone": "formal",
            "gender": "female",
        }],
    }])
    print_result("3. LLM with Tone (formal) + Gender (female)", result)


# ---------------------------------------------------------------------------
# Example 4: Profanity — NoAction (pass through as-is)
# ---------------------------------------------------------------------------
def example_04_profanity_noaction():
    result = translate([{
        "text": "What the hell is going on here?",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "profanityAction": "NoAction",
        }],
    }])
    print_result("4. Profanity — NoAction (pass through)", result)


# ---------------------------------------------------------------------------
# Example 5: Profanity Marked with Asterisks
# ---------------------------------------------------------------------------
def example_05_profanity_asterisk():
    result = translate([{
        "text": "What the hell is going on here?",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "profanityAction": "Marked",
            "profanityMarker": "Asterisk",
        }],
    }])
    print_result("5. Profanity — Marked with Asterisks", result)


# ---------------------------------------------------------------------------
# Example 6: Profanity Marked with XML Tags
# ---------------------------------------------------------------------------
def example_06_profanity_tag():
    result = translate([{
        "text": "What the hell is going on here?",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "profanityAction": "Marked",
            "profanityMarker": "Tag",
        }],
    }])
    print_result("6. Profanity — Marked with XML Tags", result)


# ---------------------------------------------------------------------------
# Example 7: Profanity Deleted
# ---------------------------------------------------------------------------
def example_07_profanity_deleted():
    result = translate([{
        "text": "What the hell is going on here?",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "profanityAction": "Deleted",
        }],
    }])
    print_result("7. Profanity — Deleted", result)


# ---------------------------------------------------------------------------
# Example 8: Auto-Detect Source Language
# ---------------------------------------------------------------------------
def example_08_auto_detect():
    result = translate([{
        "text": "Bonjour, comment allez-vous?",
        "targets": [{"language": "en", "deploymentName": DEPLOYMENT_NAME}],
    }])
    print_result("8. Auto-Detect Source Language (French → English)", result)


# ---------------------------------------------------------------------------
# Example 9: Multi-Target (one text → multiple languages)
# ---------------------------------------------------------------------------
def example_09_multi_target():
    result = translate([{
        "text": "The meeting is at 3pm tomorrow.",
        "language": "en",
        "targets": [
            {"language": "es", "deploymentName": DEPLOYMENT_NAME},
            {"language": "fr", "deploymentName": DEPLOYMENT_NAME},
            {"language": "de", "deploymentName": DEPLOYMENT_NAME},
        ],
    }])
    print_result("9. Multi-Target (→ es, fr, de)", result)


# ---------------------------------------------------------------------------
# Example 10: Multi-Input (multiple texts in one call)
# ---------------------------------------------------------------------------
def example_10_multi_input():
    result = translate([
        {
            "text": "Good morning.",
            "language": "en",
            "targets": [{"language": "es", "deploymentName": DEPLOYMENT_NAME}],
        },
        {
            "text": "See you later.",
            "language": "en",
            "targets": [{"language": "es", "deploymentName": DEPLOYMENT_NAME}],
        },
    ])
    print_result("10. Multi-Input (two texts in one call)", result)


# ---------------------------------------------------------------------------
# Example 11: HTML Text Type
# ---------------------------------------------------------------------------
def example_11_html():
    result = translate([{
        "text": "<p>Hello <b>world</b>, how are you?</p>",
        "language": "en",
        "textType": "html",
        "targets": [{"language": "es", "deploymentName": DEPLOYMENT_NAME}],
    }])
    print_result("11. HTML Text Type", result)


# ---------------------------------------------------------------------------
# Example 12: Adaptive Translation with Reference Pairs (LLM only)
# ---------------------------------------------------------------------------
def example_12_adaptive():
    result = translate([{
        "text": "Click Save to continue.",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "referenceTextPairs": [
                {"source": "Click OK to proceed.", "target": "Pulse Aceptar para continuar."},
                {"source": "Click Cancel to go back.", "target": "Pulse Cancelar para volver atrás."},
            ],
        }],
    }])
    print_result("12. Adaptive Translation with Reference Pairs", result)


# ---------------------------------------------------------------------------
# Example 13: Kitchen Sink — All LLM Options Combined
# ---------------------------------------------------------------------------
def example_13_kitchen_sink():
    result = translate([{
        "text": "Hey, what the hell? The doctor said your appointment is next Monday at 10am. Do not forget it!",
        "language": "en",
        "targets": [{
            "language": "es",
            "deploymentName": DEPLOYMENT_NAME,
            "tone": "formal",
            "gender": "female",
            "profanityAction": "NoAction",
            "allowFallback": True,
            "referenceTextPairs": [
                {"source": "Do not forget your appointment.", "target": "No olvide su cita médica."},
            ],
        }],
    }])
    print_result("13. Kitchen Sink — All LLM Options", result)


# ---------------------------------------------------------------------------
# Example 14: NMT vs LLM Comparison
# ---------------------------------------------------------------------------
def example_14_nmt_vs_llm():
    text = "The quick brown fox jumps over the lazy dog."

    nmt_result = translate([{
        "text": text,
        "language": "en",
        "targets": [{"language": "es"}],
    }])
    print_result("14a. NMT Version", nmt_result)

    llm_result = translate([{
        "text": text,
        "language": "en",
        "targets": [{"language": "es", "deploymentName": DEPLOYMENT_NAME}],
    }])
    print_result("14b. LLM Version (same text)", llm_result)


# ---------------------------------------------------------------------------
# Example 15: Bearer Token Auth
# ---------------------------------------------------------------------------
def example_15_bearer_token():
    try:
        token = get_bearer_token()
        result = translate(
            [{
                "text": "Hello",
                "language": "en",
                "targets": [{"language": "es", "deploymentName": DEPLOYMENT_NAME}],
            }],
            bearer_token=token,
        )
        print_result("15. Bearer Token Auth", result)
    except requests.HTTPError as e:
        print(f"\n  15. Bearer Token Auth — Failed: {e}")
        print("      (Bearer token exchange may not work with all resource types)\n")


# ---------------------------------------------------------------------------
# Example 16: Mixed NMT + LLM Targets in One Call
# ---------------------------------------------------------------------------
def example_16_mixed_engines():
    result = translate([{
        "text": "Good evening, how can I help you?",
        "language": "en",
        "targets": [
            {"language": "es"},                                           # NMT
            {"language": "fr", "deploymentName": DEPLOYMENT_NAME},        # LLM
        ],
    }])
    print_result("16. Mixed NMT + LLM Targets in One Call", result)


# ---------------------------------------------------------------------------
# Run All Examples
# ---------------------------------------------------------------------------
EXAMPLES = {
    "1":  ("Basic NMT",                     example_01_basic_nmt),
    "2":  ("LLM (GPT-4o)",                  example_02_llm),
    "3":  ("LLM + Tone + Gender",           example_03_tone_gender),
    "4":  ("Profanity NoAction",             example_04_profanity_noaction),
    "5":  ("Profanity Asterisk",             example_05_profanity_asterisk),
    "6":  ("Profanity Tag",                  example_06_profanity_tag),
    "7":  ("Profanity Deleted",              example_07_profanity_deleted),
    "8":  ("Auto-Detect Language",           example_08_auto_detect),
    "9":  ("Multi-Target",                   example_09_multi_target),
    "10": ("Multi-Input",                    example_10_multi_input),
    "11": ("HTML Text Type",                 example_11_html),
    "12": ("Adaptive (Reference Pairs)",     example_12_adaptive),
    "13": ("Kitchen Sink (All Options)",     example_13_kitchen_sink),
    "14": ("NMT vs LLM Comparison",          example_14_nmt_vs_llm),
    "15": ("Bearer Token Auth",              example_15_bearer_token),
    "16": ("Mixed NMT + LLM Targets",       example_16_mixed_engines),
}


def run_all():
    """Run all 16 examples sequentially."""
    print("\n" + "=" * 70)
    print("  Azure Translator Preview API — Python Examples")
    print(f"  Endpoint: {ENDPOINT}")
    print(f"  Deployment: {DEPLOYMENT_NAME}")
    print(f"  API Version: {API_VERSION}")
    print("=" * 70)

    for num in sorted(EXAMPLES.keys(), key=int):
        label, func = EXAMPLES[num]
        try:
            func()
        except requests.HTTPError as e:
            print(f"\n  Example {num} ({label}) — HTTP Error: {e}")
            try:
                print(f"  Response: {e.response.text}")
            except Exception:
                pass
        except Exception as e:
            print(f"\n  Example {num} ({label}) — Error: {e}")


def run_interactive():
    """Let the user pick which example to run."""
    print("\nAvailable examples:")
    for num in sorted(EXAMPLES.keys(), key=int):
        label, _ = EXAMPLES[num]
        print(f"  {num:>2}. {label}")
    print(f"  {'a':>2}. Run ALL")
    print(f"  {'q':>2}. Quit")

    while True:
        choice = input("\nPick an example (1-16, a=all, q=quit): ").strip().lower()
        if choice == "q":
            break
        elif choice == "a":
            run_all()
        elif choice in EXAMPLES:
            label, func = EXAMPLES[choice]
            try:
                func()
            except requests.HTTPError as e:
                print(f"\n  HTTP Error: {e}")
                try:
                    print(f"  Response: {e.response.text}")
                except Exception:
                    pass
            except Exception as e:
                print(f"\n  Error: {e}")
        else:
            print("  Invalid choice. Enter 1-16, 'a', or 'q'.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg == "all":
            run_all()
        elif arg in EXAMPLES:
            label, func = EXAMPLES[arg]
            try:
                func()
            except Exception as e:
                print(f"Error: {e}")
        else:
            print(f"Usage: python {sys.argv[0]} [all | 1-16]")
            print("  No argument = interactive menu")
            print("  all         = run all 16 examples")
            print("  1-16        = run specific example")
    else:
        run_interactive()
