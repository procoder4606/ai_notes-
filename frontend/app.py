import streamlit as st
import os
import sys
import tempfile
from pathlib import Path

# Add parent directory to path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from transcriber import transcribe_audio
from notes_generator import generate_notes
from ocr import extract_ocr_text

# Page config
st.set_page_config(
    page_title="Video/Audio Note Generator",
    page_icon="📝",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .step-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        padding: 1rem;
        border-radius: 0.5rem;
        color: #155724;
    }
    .info-card {
        background-color: #fff;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">📝 Video/Audio Note Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI-powered transcription and note generation</div>', unsafe_allow_html=True)
st.markdown("---")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    ocr_interval = st.slider(
        "OCR Frame Interval (seconds)",
        min_value=5,
        max_value=30,
        value=10,
        help="How often to extract frames from video for OCR"
    )
    
    st.markdown("---")
    
    st.subheader("📊 Features")
    st.markdown("""
    - 🎵 **Audio Transcription**
    - 👁️ **OCR Text Extraction**
    - 🤖 **AI Note Generation**
    - 📥 **Export Notes**
    """)
    
    st.markdown("---")
    
    st.subheader("ℹ️ Supported Formats")
    st.markdown("""
    **Video:**
    - MP4, MKV, MOV, AVI
    
    **Audio:**
    - MP3, WAV, M4A, FLAC
    """)

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📤 Upload File")
    uploaded_file = st.file_uploader(
        "Choose a video or audio file",
        type=['mp4', 'mkv', 'mov', 'avi', 'mp3', 'wav', 'm4a', 'flac'],
        help="Upload your video or audio file to generate notes"
    )

with col2:
    if uploaded_file is not None:
        st.subheader("📋 File Information")
        st.markdown(f"""
        <div class="info-card">
        <b>Name:</b> {uploaded_file.name}<br>
        <b>Size:</b> {uploaded_file.size / (1024*1024):.2f} MB<br>
        <b>Type:</b> {uploaded_file.type}
        </div>
        """, unsafe_allow_html=True)

# Process button and results
if uploaded_file is not None:
    st.markdown("---")
    
    # Create columns for buttons
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        process_button = st.button("🚀 Generate Notes", type="primary", use_container_width=True)
    
    if process_button:
        # Get file extension
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
        is_video = file_extension in ['.mp4', '.mkv', '.mov', '.avi']
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        try:
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Create containers for results
            results_container = st.container()
            
            # Step 1: Processing input
            status_text.markdown(
                '<div class="step-box">📂 <b>Step 1/4:</b> Processing input file...</div>', 
                unsafe_allow_html=True
            )
            progress_bar.progress(10)
            
            # Step 2: OCR (if video)
            ocr_content = ""
            if is_video:
                status_text.markdown(
                    '<div class="step-box">🎥 <b>Step 2/4:</b> Extracting on-screen text from video...</div>', 
                    unsafe_allow_html=True
                )
                progress_bar.progress(25)
                
                with st.spinner(f"Analyzing video frames (every {ocr_interval} seconds)..."):
                    ocr_content = extract_ocr_text(tmp_file_path, interval_sec=ocr_interval)
                    
                if ocr_content.strip():
                    st.success(f"✓ Extracted text from video frames")
                else:
                    st.info("ℹ️ No text detected in video frames")
            else:
                progress_bar.progress(25)
            
            # Step 3: Transcription
            status_text.markdown(
                '<div class="step-box">🎵 <b>Step 3/4:</b> Transcribing audio...</div>', 
                unsafe_allow_html=True
            )
            progress_bar.progress(50)
            
            with st.spinner("Converting speech to text..."):
                transcript = transcribe_audio(tmp_file_path)
            
            st.success("✓ Audio transcription complete")
            
            # Step 4: Generate notes
            status_text.markdown(
                '<div class="step-box">🤖 <b>Step 4/4:</b> Generating comprehensive notes with AI...</div>', 
                unsafe_allow_html=True
            )
            progress_bar.progress(75)
            
            # Combine content
            combined_data = f"""
--- TRANSCRIPT ---
{transcript}

--- ON-SCREEN TEXT (OCR) ---
{ocr_content}
"""
            
            with st.spinner("AI is analyzing content and creating notes..."):
                notes = generate_notes(combined_data)
            
            # Complete
            progress_bar.progress(100)
            status_text.markdown(
                '<div class="success-box">✅ <b>Processing Complete!</b> Your notes are ready.</div>', 
                unsafe_allow_html=True
            )
            
            st.markdown("---")
            
            # Display results in tabs
            with results_container:
                tab1, tab2, tab3 = st.tabs(["📄 Notes", "📝 Transcript", "🖼️ OCR Text"])
                
                with tab1:
                    st.subheader("Generated Notes")
                    st.markdown(notes)
                    
                    # Download button for notes
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        st.download_button(
                            label="📥 Download Notes as TXT",
                            data=notes,
                            file_name=f"notes_{uploaded_file.name}.txt",
                            mime="text/plain",
                            use_container_width=True
                        )
                
                with tab2:
                    st.subheader("Audio Transcript")
                    if transcript:
                        st.text_area("Full Transcript", transcript, height=400, disabled=True)
                        st.download_button(
                            label="📥 Download Transcript",
                            data=transcript,
                            file_name=f"transcript_{uploaded_file.name}.txt",
                            mime="text/plain"
                        )
                    else:
                        st.info("No transcript available")
                
                with tab3:
                    st.subheader("Extracted Text from Video")
                    if ocr_content and ocr_content.strip():
                        st.text_area("OCR Text", ocr_content, height=400, disabled=True)
                        st.download_button(
                            label="📥 Download OCR Text",
                            data=ocr_content,
                            file_name=f"ocr_{uploaded_file.name}.txt",
                            mime="text/plain"
                        )
                    else:
                        st.info("No text detected in video frames" if is_video else "OCR is only available for video files")
            
            # Statistics
            st.markdown("---")
            st.subheader("📊 Processing Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("File Type", "Video" if is_video else "Audio")
            with col2:
                st.metric("Transcript Length", f"{len(transcript.split())} words")
            with col3:
                if ocr_content:
                    st.metric("OCR Words", f"{len(ocr_content.split())} words")
                else:
                    st.metric("OCR Words", "N/A")
            with col4:
                st.metric("Notes Length", f"{len(notes.split())} words")
        
        except Exception as e:
            st.error(f"❌ An error occurred during processing")
            with st.expander("🔍 Error Details"):
                st.exception(e)
        
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                try:
                    os.unlink(tmp_file_path)
                except:
                    pass

else:
    # Show instructions when no file is uploaded
    st.info("👆 Please upload a video or audio file to get started")
    
    # Feature cards
    st.markdown("### 🎯 How It Works")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="info-card">
        <h4>1️⃣ Upload</h4>
        Upload your video or audio file in any supported format
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="info-card">
        <h4>2️⃣ Process</h4>
        AI extracts audio, text, and generates comprehensive notes
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="info-card">
        <h4>3️⃣ Download</h4>
        Review and download your notes, transcript, and OCR text
        </div>
        """, unsafe_allow_html=True)
    
    # Example use cases
    st.markdown("---")
    st.markdown("### 💡 Perfect For")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        - 📚 Lecture recordings
        - 🎓 Educational videos
        - 🎙️ Podcast episodes
        - 💼 Meeting recordings
        """)
    
    with col2:
        st.markdown("""
        - 🎬 Tutorial videos
        - 📹 Webinars
        - 🗣️ Interviews
        - 📺 Presentations
        """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; padding: 1rem;'>"
    "Made with ❤️ using Streamlit | Powered by AI"
    "</div>",
    unsafe_allow_html=True
)