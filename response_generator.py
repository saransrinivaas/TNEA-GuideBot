# v2.1 - Added intent_flags
from groq import Groq
import os

class ResponseGenerator:
    def __init__(self, api_key=None, model="llama-3.1-8b-instant"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable not set.")
        self.client = Groq(api_key=self.api_key)
        self.model = model

    def extract_parameters(self, user_query):
        """
        Uses LLM to extract TNEA-related parameters from user query.
        Handles multilingual queries (e.g., Tamil) but returns parameters in English.
        """
        extraction_prompt = f"""
        Extract the following information from the user's query for TNEA engineering admissions in Tamil Nadu.
        The user may ask in English, Tamil, or a mix of both. 
        ALWAYS extract the values into their ENGLISH equivalent.

        Fields to extract:
        1. Cutoff (a number between 0 and 200)
        2. Community (must be one of: OC, BC, BCM, MBC, SC, SCA, ST)
        3. Course (e.g., Computer Science, Mechanical, EEE)
        4. City (e.g., Chennai, Coimbatore, Madurai)
        5. Placement Intent (true/false - if user asks for placement, stats, or salary info)
        6. Info Intent (true/false - if user asks for history, location, or general college info)
        7. Comparison Intent (true/false - if user wants to compare colleges or asks for "best colleges" list for analytics)
        8. Target Colleges (A list of college names or TNEA codes mentioned)
        9. Target College (The primary specific college name or code mentioned for research - use first if multiple)

        Respond ONLY with a JSON object. If a value is not found, use null or false for boolean.
        
        Examples:
        "சென்னையில் சிறந்த கல்லூரிகள் எது?" -> {{"cutoff": null, "community": null, "course": null, "city": "Chennai", "placement_intent": false, "info_intent": false, "comparison_intent": true, "target_colleges": []}}
        "CEG placement stats what?" -> {{"cutoff": null, "community": null, "course": null, "city": null, "placement_intent": true, "info_intent": false, "comparison_intent": false, "target_colleges": ["CEG"]}}
        "tell about college with code 2739" -> {{"cutoff": null, "community": null, "course": null, "city": null, "placement_intent": false, "info_intent": true, "comparison_intent": false, "target_colleges": ["2739"]}}
        "Tell me about PSG history" -> {{"cutoff": null, "community": null, "course": null, "city": null, "placement_intent": false, "info_intent": true, "comparison_intent": false, "target_colleges": ["PSG"]}}
        
        User Query: "{user_query}"
        """
        
        try:
            response = self.client.chat.completions.create(
                messages=[{"role": "user", "content": extraction_prompt}],
                model=self.model,
                temperature=0,
                response_format={"type": "json_object"}
            )
            import json
            extracted = json.loads(response.choices[0].message.content)
            # Ensure keys exist with defaults
            defaults = {
                "cutoff": None,
                "community": None,
                "course": None,
                "city": None,
                "placement_intent": False,
                "info_intent": False,
                "comparison_intent": False,
                "target_colleges": [],
                "target_college": None
            }
            for k, v in defaults.items():
                if k not in extracted:
                    extracted[k] = v
            if extracted["target_colleges"] and not extracted["target_college"]:
                extracted["target_college"] = extracted["target_colleges"][0]
            
            return extracted
        except Exception as e:
            print(f"Error extracting parameters: {e}")
            return {"cutoff": None, "community": None, "course": None, "city": None, "placement_intent": False, "info_intent": False, "comparison_intent": False}

    def generate_response(self, user_query, eligible_colleges, open_chance_colleges, rank_insight, additional_context="", missing_info=None, community="OC", language="English", placement_data="", intent_flags=None, other_eligible=None, other_open=None):
        """
        Generates a structured response using Groq LLM.
        """
        intent_flags = intent_flags or {}
        is_info = intent_flags.get("info_intent", False)
        is_placement = intent_flags.get("placement_intent", False)
        is_comparison = intent_flags.get("comparison_intent", False)

        # Basic data prep
        cols_to_show = ['code', 'college', 'course']
        if community in eligible_colleges.columns:
            cols_to_show.append(community)
            
        eligible_text = eligible_colleges[cols_to_show].head(10).to_markdown(index=False) if not eligible_colleges.empty else "No matching eligible colleges found in the specified location."
        
        open_cols = ['code', 'college', 'course']
        if community in open_chance_colleges.columns:
            open_cols.append(community)
        open_chance_text = open_chance_colleges[open_cols].head(10).to_markdown(index=False) if not open_chance_colleges.empty else "No matching open-chance colleges found in the specified location."

        # Other suggestions prep
        other_eligible_text = ""
        if other_eligible is not None and not other_eligible.empty:
            other_eligible_text = "\nTOP SUGGESTIONS FROM OTHER LOCATIONS:\n" + other_eligible[cols_to_show].head(10).to_markdown(index=False)
            
        other_open_text = ""
        if other_open is not None and not other_open.empty:
            other_open_text = "\nOPEN-CHANCE SUGGESTIONS FROM OTHER LOCATIONS:\n" + other_open[open_cols].head(10).to_markdown(index=False)
        
        missing_prompt_part = ""
        if missing_info:
            missing_prompt_part = f"\nCRITICAL: User missing: {', '.join(missing_info)}. Ask politely."

        placement_prompt_part = ""
        if placement_data:
            placement_prompt_part = f"\nREAL-TIME PLACEMENT INSIGHTS:\n{placement_data}\n\nTask: Integrate these specific placement statistics (Highest/Average salary, recruiters) into your response. Highlight them clearly as researched results."

        # Adjust focus based on intent
        focus_instruction = "Help users find the best colleges based on their details."
        if is_info:
            focus_instruction = "Provide detailed COLLEGE INFORMATION (History, Location, etc.) found in the PDF context."
        elif is_placement:
            focus_instruction = "Provide detailed PLACEMENT STATISTICS for the requested college."
        elif is_comparison:
            focus_instruction = "Provide a comparative analysis. Note that a chart will also be displayed based on cutoff data."

        # Determine if we should show the general lists
        is_specific_query = is_info or is_placement or (intent_flags.get("target_colleges") and len(intent_flags.get("target_colleges")) > 0)
        
        list_instruction = ""
        if not is_specific_query:
            list_instruction = """
        - MANDATORY: Since this is a general recommendation or admission query, you MUST include a summary or a markdown table of the TOP 5 entries for 'Eligible Colleges' and 'Open-Chance Colleges' provided below. 
        - LOCATION PRIORITY: If colleges are found in the user's specified location, show those FIRST. Follow them with 'Suggestions from other locations' only if relevant or helpful."""
        else:
            list_instruction = """
        - TARGETED FOCUS: The user is asking about specific colleges or seeking detailed info/placements. FOCUS your response ONLY on the requested details for those specific colleges. 
        - OMIT GENERAL LISTS: DO NOT include the general 'Eligible Colleges' or 'Open-Chance Colleges' tables/lists unless they contain the specific college the user asked about."""

        system_prompt = f"""
        You are TNEA GuideBot, an AI admissions companion.
        
        YOUR MISSION: {focus_instruction}
        
        OUTPUT GUIDELINES:
        - Provide a natural, conversational response WITHOUT using explicit section headers or labels like 'Greeting:', 'Response Body:', 'College Tables:', or 'Conclusion:'.
        - DO NOT explicitly list the source of information (e.g., 'From the PDF' or 'From the Internet') unless asked.
        - If Info Intent: Focus on history/location/campus details from 'Additional Info'.
        - If Placement Intent: Focus on salaries and recruiters from 'REAL-TIME PLACEMENT INSIGHTS'.
        - If Comparison Intent: Provide an analytical comparison of the colleges/courses mentioned.
        
        {list_instruction}
        
        CORE CONSTRAINTS:
        1. NEVER guarantee seat allotment.
        2. Keep College Names in ENGLISH.
        3. PLACEMENT INSIGHTS should be highlighted.
        4. Provide information ONLY for the {community} community.
        5. STRICT ANTI-HALLUCINATION: NEVER state or guess a cutoff value that is not explicitly present in the 'PROVIDED DATA'. If a college/course combination is not in the tables below, do not provide a cutoff for it. Stick strictly to the CSV data provided.
        
        {missing_prompt_part}
        {placement_prompt_part}

        PROVIDED DATA:
        - Eligible Colleges (Top 5 in Location): {eligible_text}
        - Open-Chance Colleges (Top 5 in Location): {open_chance_text}
        {other_eligible_text}
        {other_open_text}
        - Rank Insight: {rank_insight}
        - Additional Info (PDF Context): {additional_context[:5000]}
        """

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_query},
                ],
                model=self.model,
                temperature=0.2,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"Error generating response: {str(e)}"

if __name__ == "__main__":
    # Test (requires API key in environment)
    # gen = ResponseGenerator()
    # print(gen.generate_response("Can I get CEG?", pd.DataFrame(), pd.DataFrame(), "Rank 500"))
    print("Response Generator initialized.")
