import os
import json
import pandas as pd
from groq import Groq

# Since the agent has a browser tool, we will use a subagent to do the actual research
# The PlacementResearcher class will orchestrate this.

class PlacementResearcher:
    def __init__(self, api_key=None, model="llama-3.1-8b-instant"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable not set.")
        self.client = Groq(api_key=self.api_key)
        self.model = model
        self.url_mapping_path = os.path.join("data", "college_urls.json")
        self.cache_path = os.path.join("data", "placement_cache.json")
        self.url_mapping = self._load_json(self.url_mapping_path)
        self.cache = self._load_json(self.cache_path)

    def _load_json(self, path):
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_cache(self):
        os.makedirs("data", exist_ok=True)
        with open(self.cache_path, "w", encoding="utf-8") as f:
            json.dump(self.cache, f, indent=4)

    def research_college(self, college_name, browser_subagent_output=None):
        """
        Retrieves placement data. If browser_subagent_output is provided (from app logic),
        it parses and caches it. Otherwise, it returns the target URL for research.
        """
        if not college_name:
            return "No college specified for placement research."

        # 1. Check Cache (with fuzzy/substring match)
        for cached_name in self.cache:
            if college_name.lower() in cached_name.lower() or cached_name.lower() in college_name.lower():
                return self.cache[cached_name]

        # 2. Get Official URL
        official_url = None
        for name, url in self.url_mapping.items():
            if college_name.lower() in name.lower() or name.lower() in college_name.lower():
                official_url = url
                break
        
        if not official_url:
            # Construct a high-quality search URL
            query = f"{college_name} placement statistics 2024 2025 highest average salary package recruiters"
            official_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"

        # If we have browser output, parse it
        if browser_subagent_output:
            self.cache[college_name] = browser_subagent_output
            self._save_cache()
            return browser_subagent_output

        return {
            "status": "needs_research",
            "url": official_url,
            "message": f"Targeting official website for {college_name}: {official_url}"
        }

if __name__ == "__main__":
    researcher = PlacementResearcher()
    print(researcher.research_college("CEG Chennai"))
