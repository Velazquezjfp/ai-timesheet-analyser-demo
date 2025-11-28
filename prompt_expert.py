# --- Imports ---
import os
import google.generativeai as genai
from dotenv import load_dotenv
import tempfile

# --- Configuration ---
load_dotenv()  # Load environment variables from .env file
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Initialize the Gemini API
genai.configure(api_key=GOOGLE_API_KEY)

# Initialize the Gemini model
llm_model = genai.GenerativeModel('gemini-2.0-flash')  # or another Gemini model if needed


def prompt_llm(activity):
    
    prompt = f"""

    You are an expert in classifying activities as 'Accepted' or 'Rejected'.

    Make use of the following rules and examples to decide how to classify it and include a 'reason' in the final verdict,
    if unsure explain clearly why is ambiguous and recommend a possible change based on the information provided. 

    **Activity to classify: {activity}**

    **Guidelines, cases and examples:**

    **General rules:**

    * Strictly no people names are accepted.
    * Technical activities are commonly accepted.
    * Administrative or activities not directly related to IT/technical work are commonly rejected.

    **Specific Cases with examples:**

    **Accepted Activities:**

    * **General Software Development:** Includes software development, version control, updates, issue resolution, workshops, testing, and interfaces.
        * Example: "Developed technical documentation for a software module" - Accepted (Technical activity).
        * Example: "Performed software version control and repository management" - Accepted (Technical activity).
        * Example: "Troubleshot and resolved software issues" - Accepted (Technical activity).
    * **Workshops and Knowledge Sharing:** Includes moderation, facilitation, coaching, mentoring, brainstorming, and providing guidance in a workshop setting.
        * Example: "Facilitated knowledge sharing and collaboration among workshop participants" - Accepted (Technical activity).
    * **Presentations:** Includes project presentations, demonstrations, and general presentations.
        * Example: "Presented project scope, requirements, and timelines" - Accepted (Technical activity).
    * **Software Interfaces:** Includes technical support, testing, design, development, maintenance, updates, and training for software interfaces.
        * Example: "Developed responsive and mobile-friendly interfaces for various devices" - Accepted (Technical activity).
    * **Technical Solutions:** Includes implementation, design, and training for technical solutions.
        * Example: "Designed and implemented technical solutions for scalability and expansion of systems" - Accepted (Technical activity).

    "Rejected Activities:

    * Preparation Tasks: Activities focused solely on preparation.
        * Example: "Supported the preparation of invoices for the billing cycle" - Rejected (Administrative activity).
    * Templates: Activities focused solely on using or simple updates of templates.
        * Example: "Updated decision templates based on best practice research" - Rejected (Administrative activity).
    * Internal Project Reports: Activities focused on contributions, creation, revising, or feedback on internal project reports.
        * Example: "Incorporated feedback and revised the internal project controlling report" - Rejected (Administrative activity).
    * Scheduling: Activities focused on the creation or updates of schedules.
        * Example: "Created a rotation schedule for staff to cover different shifts" - Rejected (Administrative activity).

    Respond specifically and strictly like this in JSON format, using these parameters:

    "answer":"rejected or accepted or rejected if no activity is provided",
    "reason":"This explanation should be in English. The reason should not exceed 20 words and clearly state why a decision was made, or 'No activity provided' if no activity was provided."

"""
    answer = llm_model.generate_content(prompt)
    return answer