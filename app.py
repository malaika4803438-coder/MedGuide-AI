import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="MedGuide AI", page_icon="🏥")
st.title("🏥 MedGuide AI — Smart Triage Agent")
st.write("Describe your symptoms in English or Roman Urdu to get instant guidance.")

api_key = st.sidebar.text_input("Enter your Gemini API Key:", type="password")
symptoms = st.text_area("Aap kya mehsoos kar rahe hain? (Enter symptoms, age, duration):", height=120)

if st.button("Analyze Symptoms"):
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar first.")
    elif not symptoms:
        st.warning("Please describe your symptoms.")
    else:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = f"""
            You are an expert medical triage AI agent for Pakistan. Analyze the following patient input:
            "{symptoms}"

            Provide a clear, structured response with:
            1. **Urgency Level:** (Low / Medium / High - Emergency)
            2. **Recommended Specialist:** (e.g., General Physician, Cardiologist, ENT)
            3. **Immediate Next Steps:** (2-3 safe, practical steps)
            4. **Quick Summary for Doctor:** (1 concise sentence)

            Add a brief disclaimer that this is AI guidance and not a final medical diagnosis.
            """
            with st.spinner("Agent is analyzing your symptoms..."):
                response = model.generate_content(prompt)
                st.success("Analysis Complete!")
                st.markdown(response.text)
        except Exception as e:
            st.error(f"Error: {e}")
