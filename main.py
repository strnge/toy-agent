import os
from dotenv import load_dotenv
from google import genai

def main():
    print("Hello from agent-allan!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("couldn't find api key - are you sure you set it in your .env?")

    client = genai.Client(api_key=api_key)

    prompt = '"Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."'
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    if response.usage_metadata is None:
        raise RuntimeError("failed api response - are you rate limited?")
    print(f"User prompt: {prompt}\nPrompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}\nResponse: {response.text}")


if __name__ == "__main__":
    main()
