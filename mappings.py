# Mapping common acronyms to TNEA department names
COURSE_MAP = {
    "CSE": ["COMPUTER SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND ENGINEERING (SS)", "M.Tech. Computer Science and Engineering (Integrated 5 years)", "Computer Science and Technology"],
    "CS": ["COMPUTER SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND ENGINEERING (SS)", "M.Tech. Computer Science and Engineering (Integrated 5 years)", "Computer Science and Technology", "COMPUTER SCIENCE AND BUSSINESS SYSTEM"],
    "CSC": ["COMPUTER SCIENCE AND ENGINEERING", "COMPUTER SCIENCE AND ENGINEERING (SS)", "M.Tech. Computer Science and Engineering (Integrated 5 years)", "Computer Science and Technology"],
    "ECE": ["ELECTRONICS AND COMMUNICATION ENGINEERING", "ELECTRONICS AND COMMUNICATION ENGINEERING (SS)", "Electronics and Computer Engineering", "Electronics Engineering (VLSI Design and Technology)"],
    "EC": ["ELECTRONICS AND COMMUNICATION ENGINEERING", "ELECTRONICS AND COMMUNICATION ENGINEERING (SS)", "Electronics and Computer Engineering", "Electronics Engineering (VLSI Design and Technology)"],
    "EEE": ["ELECTRICAL AND ELECTRONICS ENGINEERING", "ELECTRICAL AND ELECTRONICS ENGINEERING (SS)", "Electrical and Electronics (SANDWICH) (SS)"],
    "EE": ["ELECTRICAL AND ELECTRONICS ENGINEERING", "ELECTRICAL AND ELECTRONICS ENGINEERING (SS)", "Electrical and Electronics (SANDWICH) (SS)"],
    "IT": ["INFORMATION TECHNOLOGY", "INFORMATION TECHNOLOGY (SS)"],
    "MECH": ["MECHANICAL ENGINEERING", "MECHANICAL ENGINEERING (SS)", "MECHANICAL ENGINEERING (TAMIL MEDIUM)", "MECHANICAL AND AUTOMATION ENGINEERING", "Mechatronics Engineering"],
    "CIVIL": ["CIVIL ENGINEERING", "CIVIL ENGINEERING (SS)", "CIVIL ENGINEERING (TAMIL MEDIUM)"],
    "AIDS": ["ARTIFICIAL INTELLIGENCE AND DATA SCIENCE", "ARTIFICIAL INTELLIGENCE AND DATA SCIENCE (SS)", "Artificial Intelligence and Data Science"],
    "AIML": ["ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING", "Artificial Intelligence and Machine Learning", "COMPUTER SCIENCE AND ENGINEERING (AI AND MACHINE LEARNING)"],
    "CSBS": ["COMPUTER SCIENCE AND BUSSINESS SYSTEM", "Computer Science and Business System (SS)"],
    "BIOTECH": ["BIO TECHNOLOGY", "BIO TECHNOLOGY (SS)", "INDUSTRIAL BIO TECHNOLOGY"],
    "BME": ["BIO MEDICAL ENGINEERING", "BIO MEDICAL ENGINEERING (SS)"],
    "AGRI": ["AGRICULTURAL ENGINEERING"],
    "AERO": ["AERONAUTICAL ENGINEERING", "AEROSPACE ENGINEERING"],
    "AUTO": ["AUTOMOBILE ENGINEERING", "AUTOMOBILE ENGINEERING (SS)"],
    "ROBOTICS": ["ROBOTICS AND AUTOMATION", "ROBOTICS AND AUTOMATION (SS)"],
}

# Common City Aliases
CITY_MAP = {
    "TRICHY": "TIRUCHIRAPPALLI",
    "TUTICORIN": "THOOTHUKUDI",
    "MADRAS": "CHENNAI",
    "CBE": "COIMBATORE",
}

# Common College Aliases
COLLEGE_ALIASES = {
    "CEG": "University Departments of Anna University Chennai - CEG Campus",
    "MIT": "University Departments of Anna University Chennai - MIT Campus",
    "ACT": "University Departments of Anna University Chennai - ACT Campus",
    "SAP": "University Departments of Anna University Chennai - SAP Campus",
    "PSG": "PSG College of Technology",
    "PSG TECH": "PSG College of Technology",
    "PSG ITECH": "PSG Institute of Technology and Applied Research",
    "SSN": "Sri Sivasubramaniya Nadar College of Engineering",
    "CIT": "Coimbatore Institute of Technology",
    "GCT": "Government College of Technology",
    "KCT": "Kumaraguru College of Technology",
    "SKCET": "Sri Krishna College of Engineering and Technology (Autonomous), Sugunapuram, Kuniamuthur Post, Coimbatore-641008.",
    "SKCT": "Sri Krishna College of Technology (Autonomous), Kovaipudur Post, Coimbatore - 641 042.",
    "SKEC": "Sri Krishna Engineering College, Panapakkam, Vellore District.",
    "SRI KRISHNA ENGINEERING COLLEGE": "Sri Krishna Engineering College, Panapakkam, Vellore District.",
    "VREC": "Velammal Engineering College",
    "REC": "Rajalakshmi Engineering College",
    "SVCE": "Sri Venkateswara College of Engineering",
    "RMK": "RMK Engineering College",
    "RMD": "RMD Engineering College",
    "SAEC": "S.A. Engineering College",
}

def resolve_city(query):
    if not query: return "All"
    query = query.upper().strip()
    return CITY_MAP.get(query, query)

def normalize_college(query):
    query = query.upper().strip()
    # Check for direct alias
    if query in COLLEGE_ALIASES:
        return COLLEGE_ALIASES[query]
    return query

def normalize_course(query):
    if not query: return "General"
    query = query.upper().strip()
    if query in COURSE_MAP:
        return COURSE_MAP[query]
    return [query]

def resolve_multiple_courses(query):
    """
    Expands a query like 'CSE' into all related TNEA technical names.
    """
    query = query.upper().strip()
    target_courses = []
    
    # Check direct acronyms first
    if query in COURSE_MAP:
        target_courses.extend(COURSE_MAP[query])
    else:
        # Fallback to substring matching if it's not a known acronym
        target_courses.append(query)
        
    return target_courses
