import pandas as pd
from unittest import mock
import sys

def test_intent_based_suppression():
    print("\nStarting Intent-Based Suppression Test...")
    gen = ResponseGenerator(api_key="fake_key")
    
    # Mock data
    loc_eligible = pd.DataFrame({'code': [1], 'college': ['CEG'], 'course': ['CS'], 'BC': [200]})
    loc_open = pd.DataFrame()
    
    with mock.patch('groq.resources.chat.completions.Completions.create') as mock_create:
        # Scenario: User asks about specific college info (CEG)
        print("Testing Info Intent (Specific College)...")
        gen.generate_response(
            "Tell me about CEG",
            loc_eligible,
            loc_open,
            "Rank insight",
            community="BC",
            intent_flags={"info_intent": True, "target_colleges": ["CEG"]}
        )
        
        args, kwargs = mock_create.call_args
        prompt = kwargs['messages'][0]['content']
        
        assert "OMIT GENERAL LISTS:" in prompt
        assert "TARGETED FOCUS:" in prompt
        assert "MANDATORY:" not in prompt
        print("Info Intent Test Passed.")

        # Scenario: General recommendation
        print("Testing General Recommendation Intent...")
        gen.generate_response(
            "Show me top colleges",
            loc_eligible,
            loc_open,
            "Rank insight",
            community="BC",
            intent_flags={"info_intent": False, "target_colleges": []}
        )
        
        args, kwargs = mock_create.call_args
        prompt = kwargs['messages'][0]['content']
        
        assert "MANDATORY:" in prompt
        assert "OMIT GENERAL LISTS:" not in prompt
        print("General Recommendation Test Passed.")

if __name__ == "__main__":
    from response_generator import ResponseGenerator
    try:
        test_intent_based_suppression()
        print("\nAll Verifications Successful!")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"\nVerification Failed: {e}")
        sys.exit(1)
