import numpy as np

class RankPredictor:
    def __init__(self, cutoff_df):
        self.df = cutoff_df

    def calculate_likelihood(self, student_cutoff, community, college_code, course_name):
        """
        Calculates admission likelihood percentage based on the gap between 
        student cutoff and historical closing cutoff.
        """
        # Find the historical cutoff for the specific college and course
        target_row = self.df[(self.df['code'] == college_code) & (self.df['course'] == course_name)]
        
        if student_cutoff is None:
            return 0, "No student cutoff provided."

        if target_row.empty:
            return 0, "College/Course combination not found in historical data."
            
        historical_cutoff = target_row[community].values[0]
        
        if historical_cutoff == 0:
            return 50, "Open-chance seat. Admission depends on availability and ranking priority."
            
        gap = student_cutoff - historical_cutoff
        
        # Simple likelihood formula: 
        # Likelihood decreases as gap goes negative.
        # Likelihood increases as gap goes positive.
        if gap >= 5:
            likelihood = 99
        elif gap >= 0:
            likelihood = 80 + (gap * 3.8) # 80% to 99% for 0 to 5 gap
        elif gap >= -5:
            likelihood = 50 + (gap * 6) # 20% to 50% for -5 to 0 gap
        else:
            likelihood = 10
            
        return round(min(max(likelihood, 1), 99), 2), f"Gap: {round(gap, 2)}"

    def get_rank_insight(self, student_cutoff, community):
        """
        Provides a relative rank position insight.
        Since we don't have the full rank list mapped yet, 
        we use the cutoff distribution as a proxy.
        """
        if community not in self.df.columns:
            return {"percentile": 0, "total_competitors_proxy": 0}

        community_cutoffs = self.df[self.df[community] > 0][community].unique()
        community_cutoffs.sort()
        
        if student_cutoff is None or len(community_cutoffs) == 0:
            return {
                "percentile": 0,
                "total_competitors_proxy": len(community_cutoffs)
            }

        # Find percentile position
        pos = np.searchsorted(community_cutoffs, student_cutoff)
        percentile = (pos / len(community_cutoffs)) * 100
        
        return {
            "percentile": round(percentile, 2),
            "total_competitors_proxy": len(community_cutoffs)
        }

if __name__ == "__main__":
    from data_loader import load_and_preprocess_cutoff
    df = load_and_preprocess_cutoff("tnea_cutoff_all_pages.csv")
    predictor = RankPredictor(df)
    likelihood, msg = predictor.calculate_likelihood(199.5, "BC", 1, "COMPUTER SCIENCE AND ENGINEERING")
    print(f"Likelihood: {likelihood}% ({msg})")
    insight = predictor.get_rank_insight(190, "BC")
    print(f"Rank Insight: Top {100 - insight['percentile']}% of students by cutoff.")
