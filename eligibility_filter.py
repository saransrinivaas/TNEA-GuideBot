import pandas as pd
from mappings import resolve_multiple_courses, resolve_city

class EligibilityFilter:
    def __init__(self, cutoff_df):
        self.df = cutoff_df

    def filter_colleges(self, student_cutoff, community, course_filter=None, city_filter=None):
        """
        Applies deterministic counselling logic with acronym and city mapping support.
        Eligible if student_cutoff >= previous_year_closing_cutoff.
        """
        if community not in self.df.columns:
            raise ValueError(f"Community {community} not found in dataset.")
        
        filtered_df = self.df.copy()
        
        # Smart Course Filtering
        if course_filter and course_filter.strip():
            target_courses = resolve_multiple_courses(course_filter)
            if len(target_courses) == 1 and target_courses[0].upper() == course_filter.upper():
                # Fallback to fuzzy substring match if not a known acronym
                filtered_df = filtered_df[filtered_df['course'].str.contains(course_filter, case=False, na=False)]
            else:
                # Exact matches for the mapped acronyms
                filtered_df = filtered_df[filtered_df['course'].isin(target_courses)]
        
        # Determine eligibility
        if student_cutoff is None:
            return {
                "location_eligible": pd.DataFrame(),
                "location_open_chance": pd.DataFrame(),
                "other_eligible": pd.DataFrame(),
                "other_open_chance": pd.DataFrame()
            }

        # 1. Broad Eligibility Masks
        eligible_mask = (filtered_df[community] > 0) & (student_cutoff >= filtered_df[community])
        open_chance_mask = (filtered_df[community] == 0)

        # 2. Location Filtering (if city_filter provided)
        if city_filter and city_filter.strip() and city_filter != "All":
            resolved_city_name = resolve_city(city_filter)
            location_mask = filtered_df['college'].str.contains(resolved_city_name, case=False, na=False)
            
            location_eligible = filtered_df[eligible_mask & location_mask].sort_values(by='rank_priority').head(5)
            location_open = filtered_df[open_chance_mask & location_mask].sort_values(by='rank_priority').head(5)
            
            other_eligible = filtered_df[eligible_mask & ~location_mask].sort_values(by='rank_priority').head(5)
            other_open = filtered_df[open_chance_mask & ~location_mask].sort_values(by='rank_priority').head(5)
        else:
            # No city filter or "All"
            location_eligible = pd.DataFrame()
            location_open = pd.DataFrame()
            other_eligible = filtered_df[eligible_mask].sort_values(by='rank_priority').head(5)
            other_open = filtered_df[open_chance_mask].sort_values(by='rank_priority').head(5)
        
        return {
            "location_eligible": location_eligible,
            "location_open_chance": location_open,
            "other_eligible": other_eligible,
            "other_open_chance": other_open
        }

if __name__ == "__main__":
    from data_loader import load_and_preprocess_cutoff
    df = load_and_preprocess_cutoff("tnea_cutoff_all_pages.csv")
    filter_engine = EligibilityFilter(df)
    
    print("Testing 'CSE' in 'Trichy'...")
    results = filter_engine.filter_colleges(185, "BC", course_filter="CSE", city_filter="Trichy")
    print(f"Found {len(results['location_eligible'])} eligible colleges in Trichy.")
    if not results['location_eligible'].empty:
        print(results['location_eligible'][['college', 'course', 'BC']].head())
