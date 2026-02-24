import streamlit as st
import tempfile
import os

from transcriber import transcribe_audio
from notes_generator import generate_notes
from ocr import extract_ocr_text


st.set_page_config(page_title="AI Lecture Notes Generator", layout="centered")

st.title("📚 AI Lecture Notes Generator")
st.write("Upload a video or audio file to generate structured notes.")

uploaded_file = st.file_uploader(
    "Upload Video or Audio",
    type=["mp4", "mkv", "mov", "avi", "mp3", "wav"]
)

if uploaded_file is not None:

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=uploaded_file.name) as tmp:
        tmp.write(uploaded_file.read())
        temp_path = tmp.name

    st.success("File uploaded successfully!")

    if st.button("Generate Notes"):
        with st.spinner("Processing... This may take a few minutes."):

            is_video = temp_path.lower().endswith(
                ('.mp4', '.mkv', '.mov', '.avi')
            )

            # OCR if video
            ocr_content = ""
            if is_video:
                st.info("🎥 Extracting on-screen text (OCR)...")
                ocr_content = extract_ocr_text(temp_path, interval_sec=10)

            # Transcribe audio
            st.info("🎙 Transcribing audio...")
            transcript = transcribe_audio(temp_path)

            # Merge
            combined_data = f"""
            --- TRANSCRIPT ---
            {transcript}
            
            --- ON-SCREEN TEXT (OCR) ---
            {ocr_content}
            """

            # Generate notes
            st.info("🧠 Generating notes...")
            notes = generate_notes(combined_data)

            # Display results
            st.success("✅ Notes Generated!")
            st.text_area("Generated Notes", notes, height=400)

            # Download button
            st.download_button(
                label="Download Notes",
                data=notes,
                file_name="notes.txt",
                mime="text/plain"
            )

        # Cleanup temp file
        os.remove(temp_path)