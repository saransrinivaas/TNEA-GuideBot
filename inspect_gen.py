from response_generator import ResponseGenerator
import inspect

gen = ResponseGenerator(api_key="fake")
sig = inspect.signature(gen.generate_response)
print(f"Signature: {sig}")
print(f"Parameters: {list(sig.parameters.keys())}")
if 'intent_flags' in sig.parameters:
    print("SUCCESS: intent_flags IS in the signature.")
else:
    print("FAILURE: intent_flags IS NOT in the signature.")
