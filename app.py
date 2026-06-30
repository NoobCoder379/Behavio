import streamlit as st
import google.generativeai as genai
import json

# =====================================================================
# 1. INITIALIZATION & CONFIGURATION
# =====================================================================
st.set_page_config(page_title="Meta-Typology Engine", page_icon="🧠", layout="centered")

# Initialize persistent session states to track user data across reruns
if "stage" not in st.session_state:
    st.session_state.stage = "sliders"
if "slider_data" not in st.session_state:
    st.session_state.slider_data = {}
if "selected_functions" not in st.session_state:
    st.session_state.selected_functions = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "question_count" not in st.session_state:
    st.session_state.question_count = 0
if "final_matrix" not in st.session_state:
    st.session_state.final_matrix = None

# Title Banner
st.title("🧠 Meta-Typology Archetype Engine")
st.markdown("Synthesize Jungian Functions, Enneagram Dynamics, Socionics, and Psychosophy into a high-leverage AI Operating Manual.")
st.write("---")

# =====================================================================
# STAGE 1: BEHAVIORAL SLIDERS
# =====================================================================
if st.session_state.stage == "sliders":
    st.header("Step 1: Behavioral Patterns")
    st.write("Adjust the sliders to capture your default baseline behavioral states.")
    
    energy = st.slider("Energy Focus: Deep Internal Processing vs. Dynamic Environmental Engagement", 1, 10, 5)
    data_gathering = st.slider("Information Style: Highly Conceptual/Abstract vs. Hyper-Concrete/Ground Data", 1, 10, 5)
    decisions = st.slider("Evaluation Style: Impersonal Systems Logic vs. Contextual Value Alignment", 1, 10, 5)
    execution = st.slider("Operational Mode: Highly Structured/Planned vs. Spontaneous/Emergent Adaptation", 1, 10, 5)
    drive = st.slider("Core Motivation: Peace & Security vs. Power, Control & Intensity", 1, 10, 5)
    
    if st.button("Proceed to Cognitive Mechanics ➔"):
        st.session_state.slider_data = {
            "Energy Focus (1-Internal, 10-External)": energy,
            "Information Style (1-Abstract, 10-Concrete)": data_gathering,
            "Evaluation Style (1-Logic, 10-Values)": decisions,
            "Operational Mode (1-Structured, 10-Spontaneous)": execution,
            "Core Motivation (1-Security, 10-Intensity)": drive
        }
        st.session_state.stage = "functions"
        st.rerun()

# =====================================================================
# STAGE 2: COGNITIVE FUNCTION GRID
# =====================================================================
elif st.session_state.stage == "functions":
    st.header("Step 2: Cognitive Mechanics Selection")
    st.write("Select the psychological processing modes that mirror your natural mental wiring.")
    
    functions_pool = {
        "Ti (Introverted Thinking)": "Analyzing internal frameworks, checking consistency, ordering principles.",
        "Te (Extroverted Thinking)": "Optimizing external systems, tracking logistics, scaling efficiency.",
        "Fi (Introverted Feeling)": "Evaluating core personal values, universal ethics, individual authenticity.",
        "Fe (Extroverted Feeling)": "Navigating group dynamics, cultural harmony, shared emotional states.",
        "Ni (Introverted Intuition)": "Synthesizing singular macro-insights, trends, deep unconscious symbols.",
        "Ne (Extroverted Intuition)": "Generating exploding webs of possibilities, alternatives, brainstorming concepts.",
        "Si (Introverted Sensing)": "Preserving historical data, institutional memory, internal bodily baselines.",
        "Se (Extroverted Sensing)": "Engaging real-time physics, physical reality, concrete execution and impact."
    }
    
    chosen = []
    # Display functions in a clean 2-column grid
    col1, col2 = st.columns(2)
    for i, (name, desc) in enumerate(functions_pool.items()):
        target_col = col1 if i % 2 == 0 else col2
        with target_col:
            st.markdown(f"**{name}**")
            st.caption(desc)
            if st.checkbox("Resonates with me", key=f"chk_{name}"):
                chosen.append(name)
                
    if st.button("Initialize AI Cross-Examination ➔"):
        if len(chosen) < 2:
            st.error("Please select at least 2 primary cognitive functions to seed the engine.")
        else:
            st.session_state.selected_functions = chosen
            st.session_state.stage = "chat"
            st.rerun()

# =====================================================================
# STAGE 3: AI CHAT VALIDATOR
# =====================================================================
elif st.session_state.stage == "chat":
    st.header("Step 3: AI Typologist Cross-Examination")
    st.write("The system is checking your slider data against your chosen cognitive functions to map out discrepancies.")

    # Check for API Key in Streamlit Secrets or sidebar
    api_key = st.sidebar.text_input("Enter Google Gemini API Key", type="password")
    
    if not api_key:
        st.info("Please enter your Gemini API key in the sidebar to power the dynamic validation stage.")
    else:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        # Formulate the baseline system prompt containing your psychological data
        system_prompt = f"""
        You are an elite master typologist specializing in deep synthesis across multiple frameworks: Classic Jungian, MBTI, Enneagram (Core, Tritypes, Subtypes), Socionics, Psychosophy (VLEF systems), Big 5 (SLOAN), and Alignment.
        
        The user has submitted the following data inputs:
        - Behavioral Sliders: {json.dumps(st.session_state.slider_data)}
        - Self-Selected Cognitive Functions: {json.dumps(st.session_state.selected_functions)}
        
        YOUR MISSION:
        1. Conduct a brief, high-leverage 3-question cross-examination chat.
        2. Ask exactly ONE situational question at a time. Look for structural blindspots or contradictions (e.g., if they claim high Ti but their sliders show extreme reactive emotionality, or if they behave like an Enneagram 8 but selected high conflict avoidance).
        3. After the user answers your 3rd question, you MUST stop chatting and output your entire final assessment in raw JSON format.
        
        Current turn: This is question number {st.session_state.question_count + 1} out of 3.
        """
        
        # Initialize conversation with systemic context if empty
        if not st.session_state.chat_history:
            with st.spinner("Analyzing profile inputs..."):
                initial_prompt = f"{system_prompt}\n\nIntroduce yourself briefly and ask your very first deep verification question based on my profile inputs."
                response = model.generate_content(initial_prompt)
                st.session_state.chat_history.append({"role": "assistant", "content": response.text})
        
        # Render clean chat log
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
                
        # Handle user input if we haven't wrapped up
        if st.session_state.question_count < 3:
            user_input = st.chat_input("Provide your situational response...")
            if user_input:
                st.session_state.chat_history.append({"role": "user", "content": user_input})
                st.session_state.question_count += 1
                
                if st.session_state.question_count == 3:
                    # Final compilation turn - command JSON extraction
                    with st.spinner("Synthesizing multi-typology frameworks into structured matrix..."):
                        final_prompt = f"""
                        {system_prompt}
                        
                        The user has answered all 3 questions. The dialogue history is here: {json.dumps(st.session_state.chat_history)}
                        
                        Synthesize everything and output a valid JSON object matching the exact keys down below. Do not include markdown codeblocks or wrapper text outside the raw JSON object structure:
                        {{
                            "Classic Jung": "Value here",
                            "MBTI": "Value here",
                            "Cognitive Stack": "Dominant - Aux - Tertiary - Inferior ordered string",
                            "Enneagram Core": "Value here",
                            "Tritype": "Value here",
                            "Subtype": "Value here",
                            "Socionics": "Value here",
                            "Psychosophy": "Value here",
                            "BIG 5": "Value here",
                            "Alignment": "Value here",
                            "Operating Manual": "Deep insights on how they work and recommendations on self improvement",
                            "Prompt Library": "A long system prompt the user can feed into their personal AI models to turn them into customized mentors matching their cognitive profile."
                        }}
                        """
                        response = model.generate_content(final_prompt)
                        try:
                            # Clean up potential markdown formatting wrapping the JSON string
                            raw_text = response.text.strip().replace("```json", "").replace("```", "")
                            st.session_state.final_matrix = json.loads(raw_text)
                            st.session_state.stage = "output"
                            st.rerun()
                        except Exception as e:
                            st.error("Error formatting the final synthesis payload. Please submit your last answer again.")
                else:
                    # Request next normal follow up question
                    with st.spinner("Processing cognitive patterns..."):
                        next_prompt = f"{system_prompt}\n\nDialogue history so far: {json.dumps(st.session_state.chat_history)}\n\nAsk your next high-impact verification question."
                        response = model.generate_content(next_prompt)
                        st.session_state.chat_history.append({"role": "assistant", "content": response.text})
                        st.rerun()

# =====================================================================
# STAGE 4: PERSONALIZED MATRIX & EXPORT
# =====================================================================
elif st.session_state.stage == "output":
    st.header("⚡ Your Core Meta-Typology Matrix")
    st.write("Your multi-system architecture has been successfully synthesized and calibrated.")
    
    matrix = st.session_state.final_matrix
    
    # Render the structured grid table based on your uploaded specification layout
    st.markdown("### Personality Metrics")
    table_rows = [
        ("Classic Jung", matrix.get("Classic Jung", "")),
        ("MBTI", matrix.get("MBTI", "")),
        ("Cognitive Stack", matrix.get("Cognitive Stack", "")),
        ("Enneagram Core", matrix.get("Enneagram Core", "")),
        ("Tritype", matrix.get("Tritype", "")),
        ("Subtype", matrix.get("Subtype", "")),
        ("Socionics", matrix.get("Socionics", "")),
        ("Psychosophy", matrix.get("Psychosophy", "")),
        ("BIG 5", matrix.get("BIG 5", "")),
        ("Alignment", matrix.get("Alignment", ""))
    ]
    
    for label, val in table_rows:
        col_lbl, col_val = st.columns([1, 2])
        with col_lbl:
            st.markdown(f"**{label}**")
        with col_val:
            st.info(val)
            
    st.write("---")
    
    # Render the Deep Operating Manual
    st.subheader("🛠️ Deep Operating Manual")
    st.write(matrix.get("Operating Manual", "No data generated."))
    
    st.write("---")
    
    # Render Custom AI Prompt Library
    st.subheader("📋 Custom AI Mentor Prompt Library")
    st.write("Copy the engineered system prompt block below and paste it directly into ChatGPT, Claude, or another instance of Gemini to turn it into a native, custom-tailored persona mentor.")
    
    st.code(matrix.get("Prompt Library", "No prompt built."), language="markdown")
    
    if st.button("🔄 Restart Evaluation Profile Engine"):
        st.session_state.clear()
        st.rerun()
