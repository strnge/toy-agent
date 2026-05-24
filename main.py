import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import model_name, system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from call_function import call_function

def main():
    try:
        print("Hello from agent-allan!")
        load_dotenv()
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key is None:
            raise RuntimeError("couldn't find api key - are you sure you set it in your .env?")

        client = genai.Client(api_key=api_key)

        
        parser = argparse.ArgumentParser(description="Chatbot")
        parser.add_argument("user_prompt", type=str, help="User prompt")
        parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
        args = parser.parse_args()
        messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
        available_functions = types.Tool(
            function_declarations=[schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file],
        )
        for _ in range(20):
            response = client.models.generate_content(
                model=model_name,
                contents=messages,
                config=genai.types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                    ),
            )
            if response.usage_metadata is None:
                raise RuntimeError("failed api response - are you rate limited?")
            response_results = []
            if args.verbose:
                print(f"User prompt: {args.user_prompt}\nPrompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}\nResponse: {response.text}")
            if response.candidates is not None:
                for candidate in response.candidates:
                    messages.append(candidate.content)
            if response.function_calls is not None:
                for call in response.function_calls:
                    result = call_function(call)
                    if result.parts is None:
                        raise Exception("Malformed function call response - empty parts field")
                    if result.parts[0].function_response is None:
                        raise Exception("Malformed function call response - empty FunctionResponse field")
                    if result.parts[0].function_response.response is None:
                        raise Exception("Malformed function call response - empty response")
                    if args.verbose:
                        print(f"-> {result.parts[0].function_response.response}")
                    response_results.append(result.parts[0])
                messages.append(types.Content(role="user", parts=response_results))
            else:
                print(response.text)
                exit(0)
        print("Too many iterations by Agent - try providing a prompt with a more conrete goal")
        exit(1)
    except Exception as e:
        print(e)

if __name__ == "__main__":
    main()
