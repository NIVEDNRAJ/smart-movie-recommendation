import streamlit as st
import pickle
import pandas as pd
import requests
from rapidfuzz import process

# ==========================================s
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="CineMatch | The Curated Archive", 
    page_icon="🎞️", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# CSS STYLING (Premium Classic Archive)
# ==========================================
def inject_custom_css():
    st.markdown("""
    <style>
        /* Main background - Light and clean */
        .stApp {
            background-color: #f4f4f4;
            color: #333333;
            font-family: 'Courier New', Courier, monospace;
        }
        
        /* Header styling */
        .main-header {
            text-align: center;
            font-family: 'Georgia', serif;
            margin-top: 2rem;
            margin-bottom: 1.5rem;
            letter-spacing: 2px;
        }
        .main-header h1 {
            color: #111;
            font-size: 3.8rem;
            font-weight: normal;
            text-transform: uppercase;
            margin-bottom: 0px;
            line-height: 1.1;
        }
        .main-header p {
            color: #555;
            font-style: italic;
            font-size: 1.2rem;
            margin-top: 10px;
            letter-spacing: 4px;
        }

        /* Subtle Archival Divider */
        .archive-divider {
            border-top: 1px solid #111;
            border-bottom: 1px solid #111;
            height: 4px;
            width: 150px;
            margin: 0 auto 3rem auto;
        }

        /* Search Bar & Button Layout */
        .stTextInput > div > div > input {
            background-color: #ffffff;
            border-radius: 0px;
            border: 1px solid #aaa;
            padding: 12px 15px;
            color: #111;
            font-family: 'Georgia', serif;
            font-size: 1.1rem;
            transition: border-color 0.3s ease;
        }
        .stTextInput > div > div > input:focus {
            border: 1px solid #111;
            box-shadow: 0 0 5px rgba(0,0,0,0.1);
        }
        
        .stButton > button {
            background-color: #111;
            color: #fff;
            font-family: 'Courier New', Courier, monospace;
            font-weight: bold;
            letter-spacing: 2px;
            border: 1px solid #111;
            border-radius: 0px;
            height: 49px; /* Matches modern text input height */
            width: 100%;
            transition: all 0.3s ease;
            text-transform: uppercase;
        }
        .stButton > button:hover {
            background-color: #fff;
            color: #111;
            border: 1px solid #111;
        }

        /* Thematic Feedback Messages */
        .archive-msg {
            padding: 15px;
            border: 1px solid #111;
            text-align: center;
            font-family: 'Georgia', serif;
            font-style: italic;
            margin: 20px auto;
            max-width: 600px;
            background-color: #fff;
            box-shadow: 2px 2px 0px rgba(0,0,0,0.05);
        }
        .msg-warn { border-left: 4px solid #d4af37; color: #555; }
        .msg-err { border-left: 4px solid #8b0000; color: #8b0000; }
        
        /* Did you mean / Context text */
        .context-text {
            text-align: center;
            font-family: 'Courier New', monospace;
            font-size: 0.9rem;
            color: #666;
            margin-bottom: 2rem;
        }
        .context-text strong {
            color: #111;
            background-color: #e8e8e8;
            padding: 2px 6px;
        }

        /* Section Heading */
        .section-heading {
            color: #111; 
            text-align: center; 
            font-family: 'Georgia', serif; 
            font-style: italic; 
            margin-bottom: 30px;
            font-size: 1.8rem;
            font-weight: normal;
        }

        /* Film Strip Movie Card */
        .film-frame {
            background-color: #111;
            padding: 30px 15px;
            position: relative;
            text-align: center;
            margin-bottom: 15px;
            border-radius: 2px;
            box-shadow: 0px 8px 15px rgba(0,0,0,0.1);
            overflow: hidden;
            transition: transform 0.4s cubic-bezier(0.165, 0.84, 0.44, 1), box-shadow 0.4s ease;
            /* Gentle load-in animation */
            animation: fadeInUp 0.8s ease-out forwards;
            opacity: 0;
            transform: translateY(15px);
        }
        
        .film-frame:hover {
            transform: translateY(-6px);
            box-shadow: 0px 15px 25px rgba(0,0,0,0.25);
        }
        
        @keyframes fadeInUp {
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* Film strip perforations */
        .film-frame::before, .film-frame::after {
            content: '';
            position: absolute;
            left: 0;
            right: 0;
            height: 12px;
            background: repeating-linear-gradient(
                to right,
                #f4f4f4 0,
                #f4f4f4 10px,
                transparent 10px,
                transparent 20px
            );
            opacity: 0.9;
        }
        .film-frame::before { top: 8px; }
        .film-frame::after { bottom: 8px; }

        /* Film strip numbering */
        .film-number {
            position: absolute;
            top: 25px;
            left: 15px;
            color: #d4af37;
            font-size: 10px;
            font-family: monospace;
            letter-spacing: 1px;
            z-index: 10;
        }

        /* Exact aspect ratios for images */
        .film-frame img {
            width: 100%;
            height: auto;
            aspect-ratio: 2 / 3;
            object-fit: cover;
            filter: grayscale(100%) contrast(1.1) sepia(10%);
            transition: filter 0.5s ease;
            display: block;
        }
        .film-frame:hover img {
            filter: grayscale(0%) contrast(1) sepia(0%);
        }

        /* Text beneath the film strip */
        .movie-title {
            color: #111;
            font-size: 1.05rem;
            font-family: 'Georgia', serif;
            font-weight: bold;
            text-align: center;
            margin-top: 12px;
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            padding: 0 5px;
        }

        /* Footer */
        .footer {
            background-color: #111;
            text-align: center;
            margin-top: 5rem;
            padding: 3rem 2rem;
            color: #aaa;
            font-size: 0.85rem;
            letter-spacing: 3px;
            font-family: 'Courier New', monospace;
            text-transform: uppercase;
            border-top: 4px solid #d4af37;
        }
        .footer span {
            margin: 0 15px;
            cursor: pointer;
            transition: color 0.3s ease;
        }
        .footer span:hover {
            color: #fff;
        }
    </style>
    """, unsafe_allow_html=True)

# ==========================================
# BACKEND LOGIC
# ==========================================
@st.cache_resource
def load_data():
    movies = pickle.load(open('movies.pkl', 'rb'))
    similarity = pickle.load(open('similarity.pkl', 'rb'))
    return movies, similarity

movies, similarity = load_data()

# 🔑 Paste your TMDB API key here
API_KEY = "429a6957bbf745a1031873f5f79eedaf"

def fetch_poster(movie_title):
    url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_title}"
    try:
        data = requests.get(url).json()
        poster_path = data['results'][0]['poster_path']
        full_path = "https://image.tmdb.org/t/p/w500/" + poster_path
        return full_path
    except:
        return "https://placehold.co/500x750/111111/FFFFFF/png?text=Archive+Missing"

def find_closest_movie(movie_name):
    movie_list = movies['title'].tolist()
    match = process.extractOne(movie_name, movie_list)
    if match:
        return match[0]   
    return None

def recommend(movie):
    movie = movie.lower()
    if movie not in movies['title'].values:
        return [], []
    
    index = movies[movies['title'] == movie].index[0]
    distances = similarity[index]
    
    movie_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
    
    recommended_movies = []
    recommended_posters = []
    
    for i in movie_list:
        title = movies.iloc[i[0]].title
        recommended_movies.append(title)
        recommended_posters.append(fetch_poster(title))
    
    return recommended_movies, recommended_posters

# ==========================================
# UI COMPONENTS
# ==========================================
def render_header():
    st.markdown("""
        <div class="main-header">
            <h1>CineMatch</h1>
            <p>The Curated Archive</p>
        </div>
        <div class="archive-divider"></div>
    """, unsafe_allow_html=True)

def render_footer():
    st.markdown("""
        <div class="footer">
            <span>Home</span> | 
            <span>Manifesto</span> | 
            <span>Catalog</span> | 
            <span>About</span> | 
            <span>Subscribe</span>
        </div>
    """, unsafe_allow_html=True)

def render_movie_card(title, poster_url, index):
    # Staggered animation delay for elegant loading
    delay = index * 0.15
    # Dynamic classic film numbering (e.g., 11A, 12A)
    film_num = f"{11 + index}A ▶  {12 + index}"
    
    card_html = f"""
    <div>
        <div class="film-frame" style="animation-delay: {delay}s;">
            <div class="film-number">{film_num}</div>
            <img src="{poster_url}" alt="{title}">
        </div>
        <div class="movie-title" title="{title}">{title}</div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)

def render_alert(message, type="warn"):
    css_class = "msg-warn" if type == "warn" else "msg-err"
    st.markdown(f"<div class='archive-msg {css_class}'>{message}</div>", unsafe_allow_html=True)

# ==========================================
# MAIN APP FLOW
# ==========================================
inject_custom_css()
render_header()

# Centered, prominent search layout
search_col1, search_col2, search_col3 = st.columns([1, 2, 1])

with search_col2:
    form_col1, form_col2 = st.columns([4, 1.2])
    with form_col1:
        search = st.text_input("Search", placeholder="Query the archive by title...", label_visibility="collapsed")
    with form_col2:
        # Markdown spacer aligns the button perfectly with the modern Streamlit input
        st.markdown("<div style='margin-top: 2px;'></div>", unsafe_allow_html=True)
        recommend_btn = st.button("Extract")

st.markdown("<br>", unsafe_allow_html=True)

if recommend_btn:
    if search:
        closest_match = find_closest_movie(search.lower())
        
        if closest_match:
            # Subtle fuzzy-match feedback
            if search.lower() != closest_match.lower():
                st.markdown(f"<div class='context-text'>Query adjusted. Extracting files for: <strong>{closest_match.title()}</strong></div>", unsafe_allow_html=True)
            
            st.markdown(f"<h3 class='section-heading'>Selections based on '{closest_match.title()}'</h3>", unsafe_allow_html=True)
            
            with st.spinner("Accessing vault..."):
                names, posters = recommend(closest_match)
                
            if names:
                grid_cols = st.columns(5, gap="large")
                for i in range(len(names)):
                    with grid_cols[i]:
                        render_movie_card(names[i], posters[i], i)
            else:
                render_alert("The requested archive appears to be empty.", "err")
                
        else:
            render_alert("Record not found in the current archival index.", "err")
    else:
        render_alert("Please provide a film title to query the archives.", "warn")

render_footer()