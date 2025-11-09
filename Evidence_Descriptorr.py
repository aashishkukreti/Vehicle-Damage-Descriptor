import streamlit as st
from openai import OpenAI
from PIL import Image
import base64
import io
import os

# --- Streamlit Page Setup ---
st.set_page_config(page_title="Vehicle Damage Descriptor", page_icon="🚗")

st.title("🚗 Vehicle Damage Descriptor")
st.markdown("Upload a **vehicle image** below. You will get evidence descroption that you can use for your claim.")

# --- Load API Key Securely ---
openai_api_key = os.getenv("OPENAI_API_KEY")

# Fallback to Streamlit secrets (useful for Streamlit Cloud)
if not openai_api_key:
    try:
        openai_api_key = st.secrets["OPENAI_API_KEY"]
    except Exception:
        st.error("⚠️ OpenAI API key not found. Please set it as an environment variable or in Streamlit secrets.")
        st.stop()

# --- File Upload ---
uploaded_file = st.file_uploader("Upload a vehicle image", type=["jpg", "jpeg", "png"])

# --- Generate Button ---
if st.button("Generate Damage Description"):

    if not uploaded_file:
        st.warning("Please upload a vehicle image first.")
        st.stop()

    # Display uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Vehicle Image", width="stretch")

    # Initialize OpenAI client
    client = OpenAI(api_key=openai_api_key)

    # Convert image to base64
    image_bytes = uploaded_file.getvalue()
    base64_image = base64.b64encode(image_bytes).decode("utf-8")

    # --- System Prompt ---
    prompt = """
You are an arbitration claim assistant for vehicle purchases.
Your task is to describe visible vehicle damage based only on the image provided.

**Guidelines:**
1. Mention the vehicle body part where damage is observed.
2. Mention the severity of the damage
3. Begin with a (2-4 sentence) overall summary.
4. Explain the damage using descriptive, markdown-formatted language focusing on affected part and severity.
5. Keep response under 300 words.
6. Make it scannable and clear.
7. Only describe what’s visible from the provided picture.
8. Output only the damage description — nothing else.
"""

    # --- Call GPT-4o or GPT-4o-mini ---
    with st.spinner("Analyzing image..."):
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Use "gpt-4o" for higher accuracy
            messages=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Provide a concise damage description for this vehicle image."},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            },
                        },
                    ],
                },
            ],
        )

    # --- Display Result ---
    description = response.choices[0].message.content.strip()
    st.markdown("### 🧾 Evidence Description")
    st.markdown(description)
