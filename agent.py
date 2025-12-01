import streamlit as st
import google.generativeai as genai

# ==========================================
# 🔑 اپنی API KEY یہاں پیسٹ کریں
# (جب ہم اسے آن لائن کریں گے تو طریقہ تھوڑا بدل جائے گا، فی الحال یہاں پیسٹ کریں)
MY_SECRET_KEY = "یہاں_اپنی_API_KEY_پیسٹ_کریں"
# ==========================================

# API Setup
try:
    # This line checks if we are on the Cloud (Secure way)
    api_key = st.secrets["GOOGLE_API_KEY"]
except:
    # This line works on your Local Computer
    api_key = MY_SECRET_KEY

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-1.5-flash')

# --- PAGE SETUP ---
st.set_page_config(page_title="Ultra YouTube Studio", page_icon="🌙", layout="wide")

# --- LANGUAGES LIST ---
LANGUAGES = [
    "English", "Urdu", "Hindi", "Roman Urdu", "Spanish", "French", "German", 
    "Arabic", "Chinese", "Japanese", "Russian", "Portuguese", "Turkish", "Persian", 
    "Bengali", "Punjabi", "Pashto", "Indonesian", "Italian", "Dutch"
]

# --- SESSION STATE ---
if 'generated' not in st.session_state:
    st.session_state.generated = {'title': "", 'script': "", 'desc': "", 'prompts': ""}
if 'translated' not in st.session_state:
    st.session_state.translated = {'title': "", 'script': "", 'desc': "", 'prompts': ""}
if 'theme' not in st.session_state:
    st.session_state.theme = "Midnight Blue"

# --- TOP BAR (THEME TOGGLE) ---
c1, c2 = st.columns([6, 1])
with c1:
    st.title("🎬 Ultra YouTube Agent")
with c2:
    # Theme Toggle Logic
    mode = st.radio("Theme", ["🌌 Midnight", "🌑 Black", "☀️ Light"], horizontal=True, label_visibility="collapsed")

# --- CSS STYLING (THEME ENGINE) ---
# This changes colors based on selection
if "Midnight" in mode:
    main_bg = "#0e1117" # Deep Blue
    block_bg = "#1f2937"
    text_color = "white"
elif "Black" in mode:
    main_bg = "#000000" # Pitch Black
    block_bg = "#111111"
    text_color = "white"
else:
    main_bg = "#ffffff" # White
    block_bg = "#f0f2f6"
    text_color = "black"

st.markdown(f"""
<style>
    .stApp {{ background-color: {main_bg}; color: {text_color}; }}
    .stTextInput input, .stTextArea textarea, .stSelectbox, .stNumberInput {{ 
        background-color: {block_bg} !important; 
        color: {text_color} !important; 
    }}
    .content-box {{
        background-color: {block_bg};
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #333;
        margin-bottom: 10px;
    }}
    h1, h2, h3 {{ color: {text_color} !important; }}
    p, label {{ color: {text_color} !important; }}
    .stButton>button {{ width: 100%; border-radius: 8px; }}
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Studio Settings")
    input_lang = st.selectbox("Input Language", LANGUAGES, index=0)
    target_lang = st.selectbox("Translate To", LANGUAGES, index=1) # Urdu Default
    
    st.divider()
    st.subheader("📝 Details")
    tone = st.selectbox("Tone", ["Engaging", "Funny", "Serious", "Emotional"])
    word_count = st.number_input("Word Count", value=800, step=100)
    negative = st.text_area("Don't Include", "No background music.")

# --- HELPER FUNCTION ---
def translate(text):
    if not text: return ""
    try:
        return model.generate_content(f"Translate to {target_lang} (Keep formatting same):\n{text}").text
    except: return "Error"

# =========================================================
# 1. TITLES SECTION (Split View)
# =========================================================
st.subheader("1. Titles & Hooks")
topic = st.text_input("Video Topic:", placeholder="Enter topic...")

c_btn1, c_btn2 = st.columns([1, 4])
with c_btn1:
    if st.button("Generate Titles ✨"):
        if topic:
            p = f"Generate 5 Viral Titles for '{topic}' in {input_lang} with SEO Score."
            st.session_state.generated['title'] = model.generate_content(p).text
            st.session_state.translated['title'] = "" # Reset

if st.session_state.generated['title']:
    col_orig, col_trans = st.columns(2)
    with col_orig:
        st.markdown(f'<div class="content-box">{st.session_state.generated["title"]}</div>', unsafe_allow_html=True)
    with col_trans:
        if st.button("Translate 🔁", key="tr_title"):
            st.session_state.translated['title'] = translate(st.session_state.generated['title'])
        if st.session_state.translated['title']:
            st.markdown(f'<div class="content-box">{st.session_state.translated["title"]}</div>', unsafe_allow_html=True)

# =========================================================
# 2. MAIN GENERATOR
# =========================================================
st.divider()
st.subheader("2. Full Script & Assets")
final_title = st.text_input("Final Title:", value=topic)

if st.button("🚀 Generate Everything", type="primary"):
    if final_title:
        with st.spinner("Processing..."):
            # Script
            p1 = f"Write {word_count} word script for '{final_title}' in {input_lang}. Tone: {tone}. Constraints: {negative}."
            st.session_state.generated['script'] = model.generate_content(p1).text
            
            # SEO
            p2 = f"SEO Description, 20 Tags, 5 Hashtags for '{final_title}'."
            st.session_state.generated['desc'] = model.generate_content(p2).text
            
            # Prompts
            p3 = f"3 Thumbnail Prompts (Detailed) AND 3 Animation Prompts for '{final_title}'."
            st.session_state.generated['prompts'] = model.generate_content(p3).text
            
            # Clear old translations
            st.session_state.translated = {k: "" for k in st.session_state.translated}

# =========================================================
# 3. DISPLAY RESULTS (Split View)
# =========================================================

# Helper to show sections
def show_section(title, key, height=300):
    if st.session_state.generated[key]:
        st.markdown(f"### {title}")
        c1, c2 = st.columns(2)
        with c1:
            st.info("Original")
            st.text_area("Orig", st.session_state.generated[key], height=height, key=f"o_{key}", label_visibility="collapsed")
        with c2:
            st.warning(f"Translation ({target_lang})")
            if st.button(f"Translate {title} 🔁", key=f"btn_{key}"):
                st.session_state.translated[key] = translate(st.session_state.generated[key])
            if st.session_state.translated[key]:
                st.text_area("Trans", st.session_state.translated[key], height=height, key=f"t_{key}", label_visibility="collapsed")

show_section("📜 Script", "script", 400)
show_section("🔍 SEO & Tags", "desc", 200)
show_section("🎨 Visual Prompts", "prompts", 200)

# --- DOWNLOAD ---
if st.session_state.generated['script']:
    st.divider()
    full_data = f"TOPIC: {final_title}\n\nSCRIPT:\n{st.session_state.generated['script']}\n\nSEO:\n{st.session_state.generated['desc']}"
    st.download_button("📥 Download File", full_data, file_name="project.txt")
