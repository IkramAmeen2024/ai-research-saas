"""
AI Research SaaS - Professional Research Assistant
A Streamlit application that searches the web, verifies sources using AI,
and provides bilingual summaries (English/Bengali).
"""

import streamlit as st
import os
from duckduckgo_search import DDGS
import google.generativeai as genai
from datetime import datetime
import json
import re

# ============================================
# PAGE CONFIGURATION
# ============================================
st.set_page_config(
    page_title="AI Research Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# CUSTOM CSS - Modern Dark Theme (Perplexity-style)
# ============================================
st.markdown("""
<style>
    /* Global Theme */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    
    /* Typography */
    h1, h2, h3 {
        color: #f0f6fc;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Main Container */
    .main-container {
        max-width: 900px;
        margin: 0 auto;
        padding: 2rem;
    }
    
    /* Search Input Styling */
    .stTextInput > div > div > input {
        background-color: #21262d;
        border: 1px solid #30363d;
        border-radius: 12px;
        color: #f0f6fc;
        font-size: 16px;
        padding: 16px 20px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #58a6ff;
        box-shadow: 0 0 0 3px rgba(88, 166, 255, 0.1);
    }
    
    /* Cards */
    .research-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 16px;
        padding: 24px;
        margin: 16px 0;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .research-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
        border-color: #58a6ff;
    }
    
    .source-card {
        background-color: #0d1117;
        border: 1px solid #21262d;
        border-radius: 12px;
        padding: 16px;
        margin: 12px 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .source-card:hover {
        border-color: #3fb950;
        background-color: #161b22;
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #238636;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background-color: #2ea043;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(46, 160, 67, 0.3);
    }
    
    .stButton > button:disabled {
        background-color: #30363d;
        color: #8b949e;
    }
    
    /* Toggle Switch */
    .stToggle > div {
        background-color: #21262d;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #161b22;
    }
    
    /* Language Badge */
    .lang-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        margin-right: 8px;
    }
    
    .lang-en {
        background-color: #1f6feb;
        color: white;
    }
    
    .lang-bn {
        background-color: #8957e5;
        color: white;
    }
    
    /* Verification Badge */
    .verified-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 12px;
        background-color: rgba(46, 160, 67, 0.1);
        border: 1px solid #3fb950;
        border-radius: 20px;
        color: #3fb950;
        font-size: 13px;
        font-weight: 600;
    }
    
    /* Copy Button */
    .copy-btn {
        background-color: #21262d;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 8px 16px;
        color: #c9d1d9;
        cursor: pointer;
        font-size: 14px;
        transition: all 0.2s;
    }
    
    .copy-btn:hover {
        background-color: #30363d;
        border-color: #58a6ff;
        color: #58a6ff;
    }
    
    /* Loading Animation */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    .loading-text {
        animation: pulse 1.5s ease-in-out infinite;
        color: #58a6ff;
    }
    
    /* Divider */
    hr {
        border-color: #30363d;
        margin: 24px 0;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 24px;
        color: #8b949e;
        font-size: 14px;
        border-top: 1px solid #21262d;
        margin-top: 48px;
    }
    
    /* Mode Indicator */
    .mode-indicator {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 16px;
        background-color: #21262d;
        border-radius: 8px;
        font-size: 14px;
        color: #c9d1d9;
        margin-bottom: 16px;
    }
    
    /* Error Message */
    .error-box {
        background-color: rgba(248, 81, 73, 0.1);
        border: 1px solid #f85149;
        border-radius: 12px;
        padding: 16px;
        color: #f85149;
    }
    
    /* Success Message */
    .success-box {
        background-color: rgba(46, 160, 67, 0.1);
        border: 1px solid #3fb950;
        border-radius: 12px;
        padding: 16px;
        color: #3fb950;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #0d1117;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #484f58;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# CONFIGURATION & INITIALIZATION
# ============================================

# Initialize Gemini AI
GEMINI_API_KEY = "AIzaSyCdGqDCBZzqy1meMGSaT-sMcVYJ-QxbfT4"
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Model
model = genai.GenerativeModel('gemini-1.5-flash')

# Session State Management
if 'language' not in st.session_state:
    st.session_state.language = 'English'
if 'deep_mode' not in st.session_state:
    st.session_state.deep_mode = False
if 'research_history' not in st.session_state:
    st.session_state.research_history = []

# ============================================
# HELPER FUNCTIONS
# ============================================

def search_web(query, max_results=5):
    """
    Search the web using DuckDuckGo and return results.
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results
    except Exception as e:
        st.error(f"Search error: {str(e)}")
        return []

def verify_and_rank_sources(search_results, query):
    """
    Use Gemini AI to verify search results and select top 3 reliable sources.
    """
    # Prepare source data for AI analysis
    sources_text = ""
    for i, result in enumerate(search_results, 1):
        sources_text += f"""
Source {i}:
Title: {result.get('title', 'N/A')}
URL: {result.get('href', 'N/A')}
Snippet: {result.get('body', 'N/A')}
---
"""
    
    prompt = f"""
You are a research verification expert. Analyze these search results for the query: "{query}"

{sources_text}

TASK:
1. Evaluate each source for credibility, relevance, and quality
2. Identify the top 3 most reliable sources
3. Return ONLY a JSON array with this exact format:
[
  {{
    "rank": 1,
    "index": <original_index>,
    "title": "<title>",
    "url": "<url>",
    "reason": "<brief verification reason>",
    "reliability_score": <1-10>
  }}
]

Rules:
- Prefer: academic sites (.edu), government (.gov), major news outlets, established organizations
- Avoid: content farms, unverified blogs, outdated sources
- Ensure selected sources directly answer the query
- Return ONLY valid JSON, no markdown formatting
"""

    try:
        response = model.generate_content(prompt)
        # Extract JSON from response
        json_match = re.search(r'\[.*\]', response.text, re.DOTALL)
        if json_match:
            verified_sources = json.loads(json_match.group())
            return verified_sources
        else:
            # Fallback: return first 3 results if parsing fails
            return [
                {
                    "rank": i+1,
                    "index": i,
                    "title": search_results[i].get('title', 'Unknown'),
                    "url": search_results[i].get('href', '#'),
                    "reason": "Selected as fallback",
                    "reliability_score": 5
                }
                for i in range(min(3, len(search_results)))
            ]
    except Exception as e:
        st.error(f"Verification error: {str(e)}")
        return []

def generate_summary(verified_sources, query, language, deep_mode=False):
    """
    Generate AI summary in specified language based on verified sources.
    """
    # Prepare content from verified sources
    content = ""
    for source in verified_sources:
        content += f"Source: {source['title']}\nURL: {source['url']}\n\n"
    
    length_instruction = "comprehensive 800-1000 word" if deep_mode else "concise 300-400 word"
    
    language_instruction = {
        'English': 'English',
        'Bengali': 'Bengali (বাংলা)'
    }.get(language, 'English')
    
    prompt = f"""
Based on these verified sources about "{query}":

{content}

Generate a {length_instruction} research summary in {language_instruction}.

Requirements:
1. Start with a clear, engaging title
2. Provide key findings and insights
3. Include specific facts and data where available
4. Maintain objective, professional tone
5. Structure with clear sections using markdown headers
6. End with a brief conclusion
7. If Bengali: Use natural, professional Bengali language

Format: Use markdown with ## for main sections and ### for subsections.
"""

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating summary: {str(e)}"

def get_favicon_url(domain):
    """
    Generate favicon URL from domain.
    """
    return f"https://www.google.com/s2/favicons?domain={domain}&sz=32"

def extract_domain(url):
    """
    Extract domain from URL.
    """
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        return parsed.netloc.replace('www.', '')
    except:
        return url

def copy_to_clipboard(text):
    """
    Create JavaScript for copying text to clipboard.
    """
    return f"""
    <script>
        navigator.clipboard.writeText(`{text.replace('`', '\\`')}`);
    </script>
    """

# ============================================
# UI COMPONENTS
# ============================================

def render_header():
    """
    Render the application header.
    """
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 2rem 0;">
            <h1 style="font-size: 3rem; margin-bottom: 0.5rem;">
                <span style="color: #58a6ff;">🔍</span> AI Research
            </h1>
            <p style="color: #8b949e; font-size: 1.1rem; margin-top: 0;">
                Professional Research Assistant with Real-Time Verification
            </p>
        </div>
        """, unsafe_allow_html=True)

def render_sidebar():
    """
    Render the sidebar with settings and information.
    """
    with st.sidebar:
        st.markdown("""
        <div style="padding: 1rem 0;">
            <h2 style="color: #f0f6fc; margin-bottom: 1.5rem;">⚙️ Settings</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Language Selection
        st.markdown("**🌐 Language / ভাষা**")
        language = st.radio(
            "Select Language",
            options=['English', 'Bengali'],
            index=0 if st.session_state.language == 'English' else 1,
            label_visibility="collapsed"
        )
        st.session_state.language = language
        
        st.markdown("---")
        
        # Deep Research Mode
        st.markdown("**🔬 Research Mode**")
        deep_mode = st.toggle(
            "Deep Research Mode",
            value=st.session_state.deep_mode,
            help="Enable for comprehensive 800-1000 word summaries"
        )
        st.session_state.deep_mode = deep_mode
        
        if deep_mode:
            st.markdown("""
            <div class="mode-indicator">
                <span style="color: #8957e5;">●</span> Deep Research Active
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # How It Works
        with st.expander("📖 How It Works", expanded=False):
            st.markdown("""
            **1. Search**
            - Enter your research topic
            - We search 5 live web sources
            
            **2. Verify**
            - AI analyzes source credibility
            - Top 3 reliable sources selected
            
            **3. Summarize**
            - Professional summary generated
            - Available in English & Bengali
            
            **4. Deliver**
            - Clean, cited research card
            - One-click copy functionality
            """)
        
        # Contact Support
        with st.expander("📧 Contact Support", expanded=False):
            st.markdown("""
            **Need Help?**
            
            📩 Email: support@airesearch.app
            
            🐛 Report bugs or request features
            
            💡 Suggest improvements
            
            ---
            
            *Response time: 24-48 hours*
            """)
        
        st.markdown("---")
        
        # History
        if st.session_state.research_history:
            st.markdown("**🕐 Recent Searches**")
            for item in st.session_state.research_history[-5:]:
                st.markdown(f"""
                <div style="padding: 8px; background: #21262d; border-radius: 6px; margin: 4px 0; font-size: 13px;">
                    {item[:40]}...
                </div>
                """, unsafe_allow_html=True)

def render_search_section():
    """
    Render the main search interface.
    """
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        query = st.text_input(
            "",
            placeholder="Enter your research topic or question...",
            key="search_input",
            label_visibility="collapsed"
        )
        
        col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
        with col_btn2:
            search_clicked = st.button(
                "🔍 Start Research",
                use_container_width=True,
                type="primary"
            )
        
        return query, search_clicked

def render_research_card(query, summary, verified_sources, language):
    """
    Render the research results card.
    """
    # Language badge
    lang_class = "lang-en" if language == "English" else "lang-bn"
    lang_text = "EN" if language == "English" else "বাংলা"
    
    st.markdown(f"""
    <div class="research-card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <span class="lang-badge {lang_class}">{lang_text}</span>
            <div class="verified-badge">
                <span>✓</span> AI Verified ({len(verified_sources)} Sources)
            </div>
        </div>
        
        <h2 style="margin-bottom: 20px; color: #f0f6fc; font-size: 1.5rem;">
            Research: {query}
        </h2>
        
        <div style="color: #c9d1d9; line-height: 1.8; font-size: 16px;">
            {summary}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Sources Section
    st.markdown("""
    <h3 style="margin-top: 32px; margin-bottom: 16px; color: #f0f6fc;">
        📚 Verified Sources
    </h3>
    """, unsafe_allow_html=True)
    
    for source in verified_sources:
        domain = extract_domain(source['url'])
        favicon = get_favicon_url(domain)
        
        st.markdown(f"""
        <a href="{source['url']}" target="_blank" style="text-decoration: none;">
            <div class="source-card">
                <img src="{favicon}" width="24" height="24" style="border-radius: 4px;">
                <div style="flex: 1;">
                    <div style="color: #58a6ff; font-weight: 600; font-size: 15px; margin-bottom: 4px;">
                        {source['title'][:60]}{'...' if len(source['title']) > 60 else ''}
                    </div>
                    <div style="color: #8b949e; font-size: 13px;">
                        {domain} • Reliability: {source['reliability_score']}/10
                    </div>
                </div>
                <span style="color: #3fb950; font-size: 20px;">↗</span>
            </div>
        </a>
        """, unsafe_allow_html=True)
    
    # Copy Button
    full_content = f"""Research: {query}

{summary}

Sources:
""" + "\n".join([f"{i+1}. {s['title']} - {s['url']}" for i, s in enumerate(verified_sources)])

    col1, col2, col3 = st.columns([1, 1, 1])
    with col_btn2:
        if st.button("📋 Copy to Clipboard", use_container_width=True, key="copy_btn"):
            st.session_state.clipboard_content = full_content
            st.markdown("""
            <script>
                navigator.clipboard.writeText(`""" + full_content.replace('`', '\\`') + """`);
            </script>
            """, unsafe_allow_html=True)
            st.success("✓ Copied to clipboard!")

def render_footer():
    """
    Render the application footer.
    """
    st.markdown("""
    <div class="footer">
        <p>🔍 AI Research Assistant • Built with Streamlit & Gemini AI</p>
        <p style="font-size: 12px; margin-top: 8px;">
            Sources verified in real-time • Professional-grade research tool
        </p>
    </div>
    """, unsafe_allow_html=True)

# ============================================
# MAIN APPLICATION LOGIC
# ============================================

def main():
    """
    Main application entry point.
    """
    # Render UI Components
    render_header()
    render_sidebar()
    
    # Search Section
    query, search_clicked = render_search_section()
    
    # Processing Logic
    if search_clicked and query.strip():
        # Add to history
        if query not in st.session_state.research_history:
            st.session_state.research_history.append(query)
        
        # Progress indicators
        progress_container = st.container()
        
        with progress_container:
            col1, col2, col3 = st.columns([1, 3, 1])
            with col2:
                # Step 1: Search
                with st.status("🔍 Searching the web...", expanded=True) as status:
                    search_results = search_web(query)
                    if not search_results:
                        st.error("No results found. Please try a different query.")
                        return
                    st.success(f"Found {len(search_results)} sources")
                    status.update(label="✓ Search complete", state="complete")
                
                # Step 2: Verify
                with st.status("🤖 Verifying source quality...", expanded=True) as status:
                    verified_sources = verify_and_rank_sources(search_results, query)
                    if not verified_sources:
                        st.error("Could not verify sources. Please try again.")
                        return
                    st.success(f"Selected top {len(verified_sources)} reliable sources")
                    status.update(label="✓ Verification complete", state="complete")
                
                # Step 3: Generate Summary
                with st.status(f"📝 Generating {st.session_state.language} summary...", expanded=True) as status:
                    summary = generate_summary(
                        verified_sources, 
                        query, 
                        st.session_state.language,
                        st.session_state.deep_mode
                    )
                    status.update(label="✓ Summary generated", state="complete")
        
        # Display Results
        render_research_card(
            query, 
            summary, 
            verified_sources, 
            st.session_state.language
        )
        
    elif search_clicked and not query.strip():
        st.markdown("""
        <div class="error-box" style="max-width: 600px; margin: 20px auto;">
            ⚠️ Please enter a research topic or question to begin.
        </div>
        """, unsafe_allow_html=True)
    
    # Initial State Message
    if not search_clicked and not st.session_state.research_history:
        st.markdown("""
        <div style="text-align: center; padding: 3rem 1rem; color: #8b949e;">
            <p style="font-size: 1.2rem; margin-bottom: 1rem;">
                👋 Welcome to AI Research Assistant
            </p>
            <p>
                Enter any topic above to get started with AI-verified research<br>
                in English or Bengali (বাংলা)
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Render Footer
    render_footer()

# ============================================
# RUN APPLICATION
# ============================================
if __name__ == "__main__":
    main()
