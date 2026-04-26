import streamlit as st
import pickle
import pandas as pd
import requests
from rapidfuzz import process
from dotenv import load_dotenv
import os


# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="CineMatch | The Curated Archive",
    page_icon="🎞️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# CSS STYLING — Premium Cinematic Dark Mode
# ==========================================
def inject_custom_css():
    st.markdown("""
    <style>
        /* ── Google Fonts ── */
        @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;700&family=Cormorant+Garamond:ital,wght@0,300;0,400;1,300;1,400&family=DM+Sans:wght@300;400;500&display=swap');

        /* ─────────────────────────────────────────
           ROOT TOKENS
        ───────────────────────────────────────── */
        :root {
            --bg-void:     #0B0B0D;
            --bg-card:     #141417;
            --bg-input:    #1C1C21;
            --bg-glass:    rgba(20, 20, 23, 0.85);
            --gold:        #C9A84C;
            --gold-dim:    rgba(201, 168, 76, 0.18);
            --gold-glow:   rgba(201, 168, 76, 0.35);
            --text-prime:  #E8E6E0;
            --text-sub:    #8A8880;
            --text-muted:  #4A4845;
            --border:      rgba(201, 168, 76, 0.12);
            --border-soft: rgba(255,255,255,0.06);
        }

        /* ─────────────────────────────────────────
           GLOBAL RESET + DARK CANVAS
        ───────────────────────────────────────── */
        html, body, .stApp {
            background-color: var(--bg-void) !important;
            color: var(--text-prime);
        }

        /* Kill Streamlit chrome */
        #MainMenu, footer, header { visibility: hidden; }
        .block-container {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            max-width: 1400px;
        }

        /* ─────────────────────────────────────────
           FILM-GRAIN NOISE OVERLAY
           Uses an SVG data-URI turbulence filter to
           create an authentic celluloid texture.
        ───────────────────────────────────────── */
        .stApp::before {
            content: '';
            position: fixed;
            inset: 0;
            z-index: 0;
            pointer-events: none;
            opacity: 0.035;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
            background-size: 200px 200px;
        }

        /* ─────────────────────────────────────────
           HERO SECTION
        ───────────────────────────────────────── */
        .hero-wrap {
            position: relative;
            width: 100%;
            padding: 5rem 2rem 3.5rem;
            text-align: center;
            overflow: hidden;
        }

        /* Radial vignette glow behind the title */
        .hero-wrap::before {
            content: '';
            position: absolute;
            top: -40px;
            left: 50%;
            transform: translateX(-50%);
            width: 700px;
            height: 340px;
            background: radial-gradient(ellipse at center,
                rgba(201, 168, 76, 0.08) 0%,
                transparent 70%
            );
            pointer-events: none;
        }

        /* Fade-in on load */
        @keyframes heroFade {
            from { opacity: 0; transform: translateY(22px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        .hero-eyebrow {
            font-family: 'DM Sans', sans-serif;
            font-size: 0.72rem;
            font-weight: 500;
            letter-spacing: 0.45em;
            color: var(--gold);
            text-transform: uppercase;
            margin-bottom: 1.2rem;
            animation: heroFade 1s ease both;
            animation-delay: 0.1s;
        }

        .hero-title {
            font-family: 'Cinzel', serif;
            font-size: clamp(3.2rem, 7vw, 6.5rem);
            font-weight: 700;
            letter-spacing: 0.18em;
            color: var(--text-prime);
            text-transform: uppercase;
            line-height: 1;
            margin: 0 0 1rem;
            animation: heroFade 1s ease both;
            animation-delay: 0.25s;
        }

        .hero-subtitle {
            font-family: 'Cormorant Garamond', serif;
            font-style: italic;
            font-weight: 300;
            font-size: 1.25rem;
            color: var(--text-sub);
            letter-spacing: 0.22em;
            animation: heroFade 1s ease both;
            animation-delay: 0.4s;
        }

        

        /* ─────────────────────────────────────────
           SEARCH CONTAINER
        ───────────────────────────────────────── */
        .search-shell {
            animation: heroFade 1s ease both;
            animation-delay: 0.65s;
        }

        /* Text input — Netflix dark pill */
        .stTextInput > div > div > input {
            background-color: var(--bg-input) !important;
            border: 1px solid var(--border-soft) !important;
            border-radius: 4px 0 0 4px !important;
            padding: 14px 20px !important;
            color: var(--text-prime) !important;
            font-family: 'DM Sans', sans-serif !important;
            font-size: 1rem !important;
            font-weight: 300 !important;
            caret-color: var(--gold);
            transition: border-color 0.3s ease, box-shadow 0.3s ease !important;
            height: 52px !important;
        }
        .stTextInput > div > div > input:focus {
            border-color: var(--gold) !important;
            box-shadow: 0 0 0 3px var(--gold-dim), 0 0 18px var(--gold-glow) !important;
            outline: none !important;
        }
        .stTextInput > div > div > input::placeholder {
            color: var(--text-muted) !important;
            font-style: italic;
        }

        /* Button — warm gold CTA */
        .stButton > button {
            background: linear-gradient(135deg, #C9A84C 0%, #A8862E 100%) !important;
            color: #0B0B0D !important;
            font-family: 'DM Sans', sans-serif !important;
            font-size: 0.78rem !important;
            font-weight: 500 !important;
            letter-spacing: 0.2em !important;
            text-transform: uppercase !important;
            border: none !important;
            border-radius: 0 4px 4px 0 !important;
            height: 52px !important;
            width: 100% !important;
            cursor: pointer;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 20px rgba(201,168,76,0.25) !important;
        }
        .stButton > button:hover {
            background: linear-gradient(135deg, #D8B86A 0%, #C9A84C 100%) !important;
            box-shadow: 0 6px 28px rgba(201,168,76,0.45) !important;
            transform: translateY(-1px) !important;
        }
        .stButton > button:active {
            transform: scale(0.97) translateY(0) !important;
            box-shadow: 0 2px 10px rgba(201,168,76,0.25) !important;
        }

        /* ─────────────────────────────────────────
           FUZZY MATCH NOTICE
        ───────────────────────────────────────── */
        .match-notice {
            text-align: center;
            font-family: 'DM Sans', sans-serif;
            font-size: 0.82rem;
            color: var(--text-muted);
            letter-spacing: 0.08em;
            margin: 1.4rem 0 0.4rem;
        }
        .match-notice strong {
            color: var(--gold);
            font-weight: 500;
        }

        /* ─────────────────────────────────────────
           SECTION HEADING
        ───────────────────────────────────────── */
        .results-label {
            font-family: 'Cormorant Garamond', serif;
            font-style: italic;
            font-weight: 300;
            font-size: 1.55rem;
            color: var(--text-sub);
            text-align: center;
            letter-spacing: 0.12em;
            margin: 2.2rem 0 2rem;
        }
        .results-label em {
            color: var(--text-prime);
            font-style: normal;
            font-weight: 400;
        }

        /* ─────────────────────────────────────────
           MOVIE CARD — Netflix-style dark card
        ───────────────────────────────────────── */
        @keyframes cardReveal {
            from { opacity: 0; transform: translateY(24px) scale(0.97); }
            to   { opacity: 1; transform: translateY(0) scale(1); }
        }

        .card-wrap {
            position: relative;
            border-radius: 6px;
            overflow: hidden;
            background: var(--bg-card);
            border: 1px solid var(--border-soft);
            transition:
                transform 0.35s cubic-bezier(0.25, 0.46, 0.45, 0.94),
                box-shadow 0.35s ease,
                border-color 0.35s ease;
            cursor: pointer;
            animation: cardReveal 0.65s ease both;
        }
        .card-wrap:hover {
            transform: translateY(-8px) scale(1.03);
            box-shadow:
                0 20px 50px rgba(0,0,0,0.65),
                0 0 0 1px var(--gold-glow);
            border-color: rgba(201,168,76,0.3);
        }

        /* Poster image */
        .card-wrap img {
            width: 100%;
            display: block;
            aspect-ratio: 2 / 3;
            object-fit: cover;
            transition: filter 0.4s ease;
            filter: brightness(0.9) saturate(0.85);
        }
        .card-wrap:hover img {
            filter: brightness(1) saturate(1.1);
        }

        /* Gradient overlay — revealed on hover */
        .card-overlay {
            position: absolute;
            inset: 0;
            background: linear-gradient(
                to top,
                rgba(11,11,13,0.96) 0%,
                rgba(11,11,13,0.5) 40%,
                transparent 70%
            );
            opacity: 0;
            transition: opacity 0.35s ease;
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            padding: 18px 14px;
        }
        .card-wrap:hover .card-overlay {
            opacity: 1;
        }

        /* Title inside card overlay */
        .card-overlay-title {
            font-family: 'DM Sans', sans-serif;
            font-size: 0.88rem;
            font-weight: 500;
            color: var(--text-prime);
            letter-spacing: 0.04em;
            line-height: 1.35;
        }

        /* Thin gold bottom line under each card */
        .card-wrap::after {
            content: '';
            position: absolute;
            bottom: 0; left: 0; right: 0;
            height: 2px;
            background: linear-gradient(to right, transparent, var(--gold), transparent);
            opacity: 0;
            transition: opacity 0.35s ease;
        }
        .card-wrap:hover::after {
            opacity: 1;
        }

        /* Title below card */
        .card-title-below {
            font-family: 'DM Sans', sans-serif;
            font-size: 0.82rem;
            font-weight: 400;
            color: var(--text-sub);
            text-align: center;
            margin-top: 10px;
            line-height: 1.4;
            letter-spacing: 0.03em;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            padding: 0 4px;
            transition: color 0.3s ease;
        }

        /* ─────────────────────────────────────────
           ALERT / FEEDBACK MESSAGES
        ───────────────────────────────────────── */
        .cin-alert {
            margin: 2rem auto;
            max-width: 560px;
            padding: 18px 24px;
            border-radius: 4px;
            font-family: 'Cormorant Garamond', serif;
            font-style: italic;
            font-size: 1.05rem;
            text-align: center;
            letter-spacing: 0.05em;
        }
        .cin-alert-warn {
            background: rgba(201,168,76,0.07);
            border: 1px solid rgba(201,168,76,0.25);
            color: var(--gold);
        }
        .cin-alert-err {
            background: rgba(180, 50, 50, 0.07);
            border: 1px solid rgba(180, 50, 50, 0.25);
            color: #C97878;
        }

        /* ─────────────────────────────────────────
           SPINNER OVERRIDE
        ───────────────────────────────────────── */
        .stSpinner > div {
            border-top-color: var(--gold) !important;
        }

        /* ─────────────────────────────────────────
           FOOTER — cinematic end frame
        ───────────────────────────────────────── */
        .cin-footer {
            margin-top: 6rem;
            padding: 3rem 2rem 2.5rem;
            border-top: 1px solid var(--border-soft);
            text-align: center;
            position: relative;
        }

        /* Thin decorative gold rule at top of footer */
        .cin-footer::before {
            content: '';
            display: block;
            width: 800px;
            height: 1px;
            background: var(--gold);
            margin: 0 auto 2rem;
        }

        .footer-links {
            display: flex;
            justify-content: center;
            gap: 3rem;
            flex-wrap: wrap;
            margin-bottom: 1.8rem;
        }
        .footer-link {
            font-family: 'DM Sans', sans-serif;
            font-size: 0.72rem;
            font-weight: 400;
            letter-spacing: 0.25em;
            text-transform: uppercase;
            color: var(--text-muted);
            text-decoration: none;
            position: relative;
            transition: color 0.3s ease, letter-spacing 0.3s ease;
            cursor: pointer;
        }
        .footer-link::after {
            content: '';
            position: absolute;
            bottom: -3px; left: 0;
            width: 0; height: 1px;
            background: var(--gold);
            transition: width 0.3s ease;
        }
        .footer-link:hover {
            color: var(--gold);
            letter-spacing: 0.35em;
        }
        .footer-link:hover::after {
            width: 100%;
        }

        .footer-sep {
            color: var(--text-muted);
            font-size: 0.6rem;
        }

        .footer-copy {
            font-family: 'DM Sans', sans-serif;
            font-size: 0.68rem;
            color: var(--text-muted);
            letter-spacing: 0.12em;
            opacity: 0.6;
        }

        /* ─────────────────────────────────────────
           STREAMLIT COLUMN GAP PATCH
        ───────────────────────────────────────── */
        [data-testid="column"] { padding: 0 6px !important; }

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

load_dotenv()


API_KEY = os.getenv("API_KEY")   # ← Your TMDB key

def fetch_poster(movie_title):
    """Fetch TMDB poster URL for a given title."""
    url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie_title}"
    try:
        data = requests.get(url, timeout=5).json()
        poster_path = data['results'][0]['poster_path']
        return "https://image.tmdb.org/t/p/w500/" + poster_path
    except Exception:
        return "https://placehold.co/500x750/141417/4A4845/png?text=NO+RECORD"

def find_closest_movie(movie_name):
    """Fuzzy-match input to nearest title in the dataset."""
    movie_list = movies['title'].tolist()
    match = process.extractOne(movie_name, movie_list)
    return match[0] if match else None

def recommend(movie):
    """Return top-5 cosine-similarity recommendations."""
    movie = movie.lower()
    if movie not in movies['title'].values:
        return [], []
    idx = movies[movies['title'] == movie].index[0]
    distances = similarity[idx]
    movie_list = sorted(enumerate(distances), key=lambda x: x[1], reverse=True)[1:6]
    names, posters = [], []
    for i, _ in movie_list:
        title = movies.iloc[i].title
        names.append(title)
        posters.append(fetch_poster(title))
    return names, posters


# ==========================================
# UI COMPONENTS
# ==========================================

def render_hero():
    """Cinematic hero — eyebrow + large brand title + elegant subtitle."""
    st.markdown("""
        <div class="hero-wrap">
            <div class="hero-eyebrow">— Est. 2024  ·  The Curated Archive —</div>
            <h1 class="hero-title">CineMatch</h1>
            <p class="hero-subtitle">Curated Selections for the Discerning Viewer</p>
        </div>
        <hr class="gold-rule">
    """, unsafe_allow_html=True)


def render_footer():
    """Premium editorial footer with hover-reveal underline links."""
    st.markdown("""
        <div class="cin-footer">
            <div class="footer-links">
                <span class="footer-link">Home</span>
                <span class="footer-sep">·</span>
                <span class="footer-link">Manifesto</span>
                <span class="footer-sep">·</span>
                <span class="footer-link">Catalog</span>
                <span class="footer-sep">·</span>
                <span class="footer-link">About</span>
                <span class="footer-sep">·</span>
                <span class="footer-link">Subscribe</span>
            </div>
            <div class="footer-copy">
                © 2024 CINEMATCH — All rights reserved &nbsp;·&nbsp; The Curated Archive
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_movie_card(title, poster_url, idx):
    """
    Netflix-style dark card with:
      - Full-bleed poster image
      - Gradient overlay (title on hover)
      - Gold accent line on hover
      - Staggered reveal animation
    """
    delay = idx * 0.12   # staggered load-in

    card_html = f"""
    <div style="animation-delay: {delay}s;">
        <div class="card-wrap">
            <img src="{poster_url}" alt="{title}" loading="lazy">
            <div class="card-overlay">
                <div class="card-overlay-title">{title}</div>
            </div>
        </div>
        <div class="card-title-below">{title}</div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)


def render_alert(message, kind="warn"):
    """Gold warning or red error feedback box."""
    cls = "cin-alert-warn" if kind == "warn" else "cin-alert-err"
    st.markdown(f"<div class='cin-alert {cls}'>{message}</div>", unsafe_allow_html=True)


# ==========================================
# MAIN APP FLOW
# ==========================================

inject_custom_css()
render_hero()

# ── Search bar — centred with 3-column layout ──
_, mid, _ = st.columns([1, 2.2, 1])

with mid:
    st.markdown("<div class='search-shell'>", unsafe_allow_html=True)
    inp_col, btn_col = st.columns([4, 1.3])

    with inp_col:
        search = st.text_input(
            label="Search",
            placeholder="Search films, directors, or moods…",
            label_visibility="collapsed",
            key="search_input"
        )
    with btn_col:
        # Tiny spacer keeps button flush with input height
        st.markdown("<div style='margin-top:2px'></div>", unsafe_allow_html=True)
        search_btn = st.button("Search", key="search_btn")

    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Result flow ──
if search_btn:
    if not search.strip():
        render_alert("Please enter a title to query the archive.", "warn")

    else:
        closest = find_closest_movie(search.strip().lower())

        if not closest:
            render_alert("No record found in the archival index.", "err")

        else:
            # Fuzzy-match notice (only when adjusted)
            if search.strip().lower() != closest.lower():
                st.markdown(
                    f"<div class='match-notice'>"
                    f"Archive adjusted · Showing results for "
                    f"<strong>{closest.title()}</strong>"
                    f"</div>",
                    unsafe_allow_html=True
                )

            # Section heading
            st.markdown(
                f"<div class='results-label'>"
                f"Selections for &nbsp;<em>{closest.title()}</em>"
                f"</div>",
                unsafe_allow_html=True
            )

            with st.spinner("Accessing the vault…"):
                names, posters = recommend(closest)

            if names:
                cols = st.columns(5, gap="medium")
                for i, (title, poster) in enumerate(zip(names, posters)):
                    with cols[i]:
                        render_movie_card(title, poster, i)
            else:
                render_alert("The requested archive appears to be empty.", "err")

render_footer()