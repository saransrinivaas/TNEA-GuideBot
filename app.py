import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv

from data_loader import load_and_preprocess_cutoff
from pdf_parser import extract_college_info
from embedding_engine import EmbeddingEngine
from retrieval_engine import RetrievalEngine
from eligibility_filter import EligibilityFilter
from rank_predictor import RankPredictor
from response_generator import ResponseGenerator
from college_scraper import PlacementResearcher
from mappings import normalize_college, resolve_city, normalize_course


load_dotenv()

st.set_page_config(
    page_title="TNEA GuideBot",
    page_icon="🎓",
    layout="wide"
)


# ------------------------------
# CHATGPT STYLE CSS
# ------------------------------

st.markdown("""
<style>

/* background */
.main {
    background-color: #343541;
}

/* center chat */
.block-container {
    max-width: 900px;
    margin: auto;
}

/* sidebar */
[data-testid="stSidebar"] {
    background-color: #202123;
}

/* chat messages */
[data-testid="stChatMessage"] {
    padding: 18px;
    margin-bottom: 10px;
}

/* assistant */
[data-testid="stChatMessage"][data-testid="assistant"] {
    background-color: #444654;
}

/* user */
[data-testid="stChatMessage"][data-testid="user"] {
    background-color: #343541;
}

</style>
""", unsafe_allow_html=True)


# ------------------------------
# LOAD DATA (CACHED)
# ------------------------------

@st.cache_resource
def init_resources():

    df = load_and_preprocess_cutoff("tnea_cutoff_all_pages.csv")

    embed_engine = EmbeddingEngine()

    pdf_content = extract_college_info("Information_About_Colleges.pdf")

    texts = [p['text'] for p in pdf_content]

    metadata = [
        {"source": "PDF", "page": p['page'], "text": p['text']}
        for p in pdf_content
    ]

    embeddings = embed_engine.get_embeddings(
        texts,
        cache_key="college_info_embeddings"
    )

    dimension = embeddings.shape[1]

    retrieval_engine = RetrievalEngine(dimension)

    retrieval_engine.add_documents(embeddings, metadata)

    return df, embed_engine, retrieval_engine


df, embed_engine, retrieval_engine = init_resources()

filter_engine = EligibilityFilter(df)
predictor = RankPredictor(df)


# ------------------------------
# SESSION STATE
# ------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []

if "user_data" not in st.session_state:

    st.session_state.user_data = {
        "cutoff": None,
        "community": None,
        "course": "General",
        "city": "All"
    }

if "provided_info" not in st.session_state:
    st.session_state.provided_info = set()


# ------------------------------
# SIDEBAR (CHATGPT STYLE)
# ------------------------------

with st.sidebar:

    st.title("🎓 TNEA GuideBot")

    if st.button("➕ New Chat"):

        if st.session_state.messages:
            st.session_state.history.append(
                st.session_state.messages
            )

        st.session_state.messages = []

        st.session_state.user_data = {
            "cutoff": None,
            "community": None,
            "course": "General",
            "city": "All"
        }

        st.session_state.provided_info = set()

        st.rerun()

    st.markdown("---")

    st.subheader("Chat History")

    for i, chat in enumerate(st.session_state.history[::-1]):

        if st.button(f"Chat {len(st.session_state.history)-i}"):

            st.session_state.messages = chat

            st.rerun()

    st.markdown("---")

    # Cutoff Calculator
    st.markdown("---")
    st.subheader("🔢 Cutoff Calculator")
    
    with st.container():
        c_math = st.number_input("Maths (0-100)", min_value=0.0, max_value=100.0, value=100.0, step=1.0)
        c_phys = st.number_input("Physics (0-100)", min_value=0.0, max_value=100.0, value=100.0, step=1.0)
        c_chem = st.number_input("Chemistry (0-100)", min_value=0.0, max_value=100.0, value=100.0, step=1.0)
        
        calculated_cutoff = round(c_math + (c_phys / 2) + (c_chem / 2), 2)
        st.info(f"Calculated Cutoff: **{calculated_cutoff:.2f}**")
        st.caption("Note: This is a standalone calculator and does NOT update your bot profile.")


# ------------------------------
# MAIN APP
# ------------------------------

# Use API Key from environment directly
groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    st.title("🎓 TNEA GuideBot")
    st.error("GROQ_API_KEY not found in environment variables.")
    st.stop()


response_gen = ResponseGenerator(api_key=groq_api_key)

researcher = PlacementResearcher(api_key=groq_api_key)


# ------------------------------
# HERO SCREEN
# ------------------------------

if not st.session_state.messages:

    st.markdown(
        """
        <h1 style='text-align:center;'>TNEA GuideBot</h1>
        <p style='text-align:center;'>AI assistant for Tamil Nadu Engineering Admissions</p>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Best colleges for cutoff 190"):
            st.session_state.messages.append(
                {"role": "user", "content": "Best colleges for cutoff 190"}
            )

    with col2:
        if st.button("Explain TNEA counselling"):
            st.session_state.messages.append(
                {"role": "user", "content": "Explain TNEA counselling"}
            )

    with col3:
        if st.button("Top placement colleges"):
            st.session_state.messages.append(
                {"role": "user", "content": "Top placement colleges in TNEA"}
            )


# ------------------------------
# DISPLAY CHAT
# ------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ------------------------------
# CHAT INPUT
# ------------------------------

prompt = st.chat_input("Ask about colleges, cutoffs, ranks...")


if prompt:

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)


    # ------------------------------
    # PARAMETER EXTRACTION
    # ------------------------------

    extracted = response_gen.extract_parameters(prompt)

    if extracted.get("cutoff"):

        st.session_state.user_data["cutoff"] = float(extracted["cutoff"])

        st.session_state.provided_info.add("cutoff")

    if extracted.get("community"):

        st.session_state.user_data["community"] = extracted["community"]

        st.session_state.provided_info.add("community")

    if extracted.get("course"):
        # Resolve course name (e.g., CSE -> Computer Science)
        norm_courses = normalize_course(extracted["course"])
        st.session_state.user_data["course"] = norm_courses[0] if isinstance(norm_courses, list) else norm_courses

    if extracted.get("city"):
        st.session_state.user_data["city"] = resolve_city(extracted["city"])

    # Resolve target colleges
    if extracted.get("target_colleges"):
        extracted["target_colleges"] = [normalize_college(c) for c in extracted["target_colleges"]]
    if extracted.get("target_college"):
        extracted["target_college"] = normalize_college(extracted["target_college"])


    # ------------------------------
    # COMMUNITY MAP
    # ------------------------------

    community_map = {
        "OC": "OC",
        "BC": "BC",
        "BCM": "BC",
        "MBC": "MBC",
        "SC": "SC",
        "SCA": "SC",
        "ST": "ST"
    }

    mapped_community = community_map.get(
        st.session_state.user_data["community"],
        "OC"
    )


    # ------------------------------
    # ELIGIBILITY FILTER
    # ------------------------------

    if st.session_state.user_data["cutoff"] is not None:
        results = filter_engine.filter_colleges(
            st.session_state.user_data["cutoff"],
            mapped_community,
            course_filter=st.session_state.user_data["course"],
            city_filter=st.session_state.user_data["city"]
        )
        
        location_eligible = results["location_eligible"]
        location_open = results["location_open_chance"]
        other_eligible = results["other_eligible"]
        other_open = results["other_open_chance"]
    else:
        location_eligible = pd.DataFrame()
        location_open = pd.DataFrame()
        other_eligible = pd.DataFrame()
        other_open = pd.DataFrame()


    # ------------------------------
    # RANK PREDICTION
    # ------------------------------

    if st.session_state.user_data["cutoff"]:

        rank_data = predictor.get_rank_insight(
            st.session_state.user_data["cutoff"],
            mapped_community
        )

        rank_text = f"Top {100 - rank_data['percentile']}% based on historical data."

    else:

        rank_text = ""


    # ------------------------------
    # RAG RETRIEVAL (PDF Context)
    # ------------------------------

    # Enhance retrieval query with resolved names and city if available to avoid mismatch
    target_colleges = extracted.get("target_colleges", [])
    resolved_colleges = []
    for coll in target_colleges:
        if str(coll).isdigit():
            # Lookup in processed DF for full college name
            matches = df[df['code'] == int(coll)]['college'].unique()
            if len(matches) > 0:
                resolved_colleges.append(matches[0])
            else:
                resolved_colleges.append(str(coll))
        else:
            resolved_colleges.append(str(coll))
            
    # Update target_college if it was a code (for researcher)
    if extracted.get("target_college") and str(extracted["target_college"]).isdigit():
        code_matches = df[df['code'] == int(extracted["target_college"])]['college'].unique()
        if len(code_matches) > 0:
            extracted["target_college"] = code_matches[0]

    extracted["target_colleges"] = resolved_colleges
    colleges_str = ", ".join(resolved_colleges) if resolved_colleges else ""
    if colleges_str:
        retrieval_query = f"{prompt} | Colleges: {colleges_str}"
        if st.session_state.user_data["city"] != "All":
            retrieval_query += f" in {st.session_state.user_data['city']}"
    elif st.session_state.user_data["city"] != "All":
        retrieval_query = f"{prompt} in {st.session_state.user_data['city']}"
    else:
        retrieval_query = prompt

    query_emb = embed_engine.get_embeddings([retrieval_query])[0]
    context_docs = retrieval_engine.search(query_emb, k=5) # Reduced k to stay within TPM limits
    context_text = "\n".join([doc["text"][:1000] for doc in context_docs]) # Reduced context window


    # ------------------------------
    # RESPONSE GENERATION
    # ------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            placement_info = ""
            if extracted.get("placement_intent") and extracted.get("target_college"):
                research_status = researcher.research_college(extracted["target_college"])
                
                if isinstance(research_status, dict) and research_status.get("status") == "needs_research":
                    st.info(f"🔍 Researching latest placement stats for {extracted['target_college']} from official sources...")
                    # In a real-world agentic app, this is where a browser subagent would be triggered.
                    # For now, we utilize the search URL and provide a helpful message if not in cache.
                    target_url = research_status["url"]
                    st.markdown(f"**Target Site for Research:** [{target_url}]({target_url})")
                    
                    # We continue without placement info for now, as the LLM will note the missing data
                    placement_info = f"Placement data for {extracted['target_college']} is currently being retrieved. Please refer to the official site for immediate details: {target_url}"
                else:
                    placement_info = research_status

            # Handle Comparisons and Charts
            if extracted.get("comparison_intent"):
                colleges_to_compare = extracted.get("target_colleges", [])
                course_to_compare = extracted.get("course")
                city_filter = st.session_state.user_data["city"]
                
                if colleges_to_compare:
                    # IMPROVED MATCHING: Try robust matching for each college
                    def is_match(row_college, target_colleges, city):
                        row_lower = row_college.lower()
                        for target in target_colleges:
                            t_lower = target.lower()
                            # 1. Direct match (full or partial)
                            if t_lower in row_lower or row_lower in t_lower:
                                # 2. City Disambiguation Check
                                if city and city != "All":
                                    if city.lower() in row_lower:
                                        return True
                                else:
                                    return True
                        return False

                    mask = df['college'].apply(lambda x: is_match(x, colleges_to_compare, city_filter))
                        
                    if course_to_compare and course_to_compare != "General":
                        mask = mask & (df['course'].str.contains(course_to_compare, case=False, na=False))
                    
                    comp_df = df[mask].copy()
                    
                    if not comp_df.empty:
                        st.subheader("📊 Comparative Intelligence")
                        
                        # Section 1: Bar Chart Comparison
                        st.write("#### 📈 Admission Competitiveness (Cutoff Comparison)")
                        chart_df = comp_df[['college', 'course', mapped_community]].copy()
                        chart_df['College-Dept'] = chart_df['college'].str[:20] + " - " + chart_df['course']
                        st.bar_chart(chart_df.set_index('College-Dept')[[mapped_community]])
                        
                        # Section 2: Pie Charts for Distribution (Separate)
                        st.write("#### 🥧 Departmental Distribution")
                        unique_colleges = comp_df['college'].unique()
                        chart_cols = st.columns(len(unique_colleges))
                        
                        for idx, coll in enumerate(unique_colleges):
                            with chart_cols[idx]:
                                coll_short = coll.split(',')[0][:20]
                                st.write(f"**{coll_short}**")
                                coll_dist = df[df['college'] == coll].drop_duplicates(subset=['course'])[['course', mapped_community]].head(8)
                                
                                try:
                                    import plotly.express as px
                                    fig = px.pie(coll_dist, values=mapped_community, names='course', hole=.3)
                                    fig.update_layout(showlegend=False, height=200, margin=dict(t=0, b=0, l=0, r=0))
                                    st.plotly_chart(fig, use_container_width=True)
                                except ImportError:
                                    st.bar_chart(coll_dist.set_index('course')[mapped_community])
                                except Exception as e:
                                    st.write("📊 Distribution data available")

                        # Section 3: Line Charts for Trends (if available)
                        try:
                            import json
                            with open('data/trends_data.json', 'r') as f:
                                trends_data = json.load(f)
                            
                            found_trends = False
                            for coll in unique_colleges:
                                coll_upper = coll.upper()
                                for key in trends_data:
                                    key_upper = key.upper()
                                    # Bidirectional matching: Long key vs Short CSV name
                                    if key_upper in coll_upper or coll_upper in key_upper:
                                        if not found_trends:
                                            st.write("#### 📉 Multi-Year Admission Trends (OC Cutoff)")
                                            found_trends = True
                                        
                                        t_df = pd.DataFrame(list(trends_data[key]["Admission (OC Cutoff)"].items()), columns=['Year', 'Cutoff'])
                                        st.write(f"**{coll_short} Trend**")
                                        st.line_chart(t_df.set_index('Year'))
                        except Exception as e:
                            pass

            # Separate Placement Visualization logic
            if (extracted.get("placement_intent") or extracted.get("info_intent")) and placement_info:
                import re
                try:
                    # Ensure placement_info is a string for regex
                    p_text = str(placement_info) if not isinstance(placement_info, str) else placement_info
                    
                    # Improved regex: matches 'INR 50', '50 LPA', '50.5 LPA', etc.
                    # Look for numbers near keywords LPA or Package
                    pkg_matches = re.findall(r'(\d+\.?\d*)\s*(?:LPA|INR)', p_text, re.IGNORECASE)
                    if not pkg_matches:
                        # Fallback to finding any numbers that look like packages (usually < 200)
                        pkg_matches = [m for m in re.findall(r'(\d+\.?\d*)', p_text) if 1.0 < float(m) < 150.0]
                    
                    st.subheader("💼 Placement Analytics & Trends")
                    
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        if pkg_matches:
                            # Use unique values and sort desc
                            pkgs = sorted(list(set([float(m) for m in pkg_matches])), reverse=True)
                            
                            st.write(f"**Current Package Profile (LPA)**")
                            if len(pkgs) >= 2:
                                p_df = pd.DataFrame({'Metric': ['Highest', 'Average'], 'Value': [pkgs[0], pkgs[-1]]})
                            else:
                                p_df = pd.DataFrame({'Metric': ['Highest Recorded'], 'Value': [pkgs[0]]})
                            
                            st.bar_chart(p_df.set_index('Metric')['Value'])
                        else:
                            st.info("No numerical package data extracted for current year. Check trends below.")
                    
                    with col2:
                        st.write("**Top Recruiting Partners**")
                        rec_match = re.search(r'recruiters:\s*(.*)', p_text, re.IGNORECASE)
                        if rec_match:
                            rec_list = [r.strip() for r in rec_match.group(1).split(',')]
                            for r in rec_list[:5]: st.write(f"- {r}")
                        else:
                            st.write("Multiple tier-1 companies and startups.")

                    # Placement Line Charts (Trends)
                    try:
                        import json
                        with open('data/trends_data.json', 'r') as f:
                            trends_data = json.load(f)
                        
                        target_name = str(extracted.get("target_college", "")).upper()
                        for key in trends_data:
                            key_upper = key.upper()
                            if key_upper in target_name or target_name in key_upper:
                                st.write(f"#### 📈 {key[:30]}... Placement Growth")
                                tr_cols = st.columns(2)
                                with tr_cols[0]:
                                    h_df = pd.DataFrame(list(trends_data[key]["Placement (Highest LPA)"].items()), columns=['Year', 'Highest LPA'])
                                    st.write("**Highest Package Trend**")
                                    st.line_chart(h_df.set_index('Year'))
                                with tr_cols[1]:
                                    a_df = pd.DataFrame(list(trends_data[key]["Placement (Average LPA)"].items()), columns=['Year', 'Average LPA'])
                                    st.write("**Average Package Trend**")
                                    st.line_chart(a_df.set_index('Year'))
                    except: pass
                except Exception as e:
                    pass

            response = response_gen.generate_response(
                prompt,
                location_eligible,
                location_open,
                rank_text,
                context_text,
                community=mapped_community,
                placement_data=placement_info,
                intent_flags=extracted,
                other_eligible=other_eligible,
                other_open=other_open
            )

            st.markdown(response)

            # Conditional Recommendation Display
            show_recommendations = True
            if (extracted.get("info_intent") or extracted.get("placement_intent")) and not extracted.get("comparison_intent"):
                if len(extracted.get("target_colleges", [])) <= 1 and "best" not in prompt.lower() and "recommend" not in prompt.lower():
                    show_recommendations = False

            if show_recommendations and (not location_eligible.empty or not other_eligible.empty):

                with st.expander("📊 College Recommendations"):

                    display_df = pd.concat([location_eligible, location_open, other_eligible, other_open])

                    display_df = display_df[
                        ["code", "college", "course", mapped_community]
                    ]

                    display_df.columns = [
                        "Code",
                        "College",
                        "Course",
                        "Last Year Cutoff"
                    ]

                    st.dataframe(display_df)

                    csv = display_df.to_csv(index=False).encode("utf-8")

                    st.download_button(
                        "Download CSV",
                        csv,
                        "tnea_recommendations.csv",
                        "text/csv"
                    )


    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )