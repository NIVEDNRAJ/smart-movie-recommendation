Here is a professional, elegantly structured `README.md` file designed to match the premium, cinematic aesthetic of your project. 

You can save this directly as `README.md` in your project's root directory.

***

```markdown
# CINEMATCH | The Curated Archive

A cinematic, premium movie recommendation engine built with Streamlit. Inspired by the editorial elegance of A24, the immersive dark-mode of Netflix, and high-end UI design, CINEMATCH offers a refined archival experience for discovering films.

## ✨ Features

* **Cinematic Interface:** A fully custom, dark-mode UI featuring a radial vignette background, subtle film grain noise overlay, and premium typography (Playfair Display & Inter).
* **Fuzzy Archival Search:** Powered by `rapidfuzz`, the search engine gracefully handles typos and incomplete queries, ensuring the user always finds a signal.
* **Algorithmic Curation:** Recommends 5 visually striking, similar films based on a pre-computed machine learning similarity matrix.
* **Live Poster Fetching:** Integrates directly with the TMDB API to pull high-resolution movie posters in real-time.
* **Premium Micro-interactions:** Smooth hover states, custom focus rings, staggered load-in animations, and "frosted glass" contextual alerts.

---

## 🛠️ Prerequisites

Before running the archive, ensure you have the following installed:
* Python 3.8 or higher
* A valid [TMDB API Key](https://developer.themoviedb.org/docs/getting-started)

## 📦 Installation

**1. Clone the repository**
```bash
git clone [https://github.com/NIVEDNRAJ/smart-movie-recommendation.git](https://github.com/NIVEDNRAJ/smart-movie-recommendation.git)
cd cinematch
```

**2. Install dependencies**
Install the required Python libraries using pip:
```bash
pip install streamlit pandas requests rapidfuzz
```

**3. Configure the Archive Data**
Ensure you have generated your machine learning models and placed them in the root directory:
* `movies.pkl`: A serialized pandas DataFrame containing your movie database (must include a 'title' column).
* `similarity.pkl`: A serialized cosine similarity matrix array.

**4. Add your API Key**
Open `app.py` and replace the placeholder API key with your actual TMDB API v3 key:
```python
# app.py (Line 160 approx.)
API_KEY = "YOUR_TMDB_API_KEY_HERE"
```

---

## 🚀 Running the Application

To initialize the archive locally, run the following command in your terminal:

```bash
streamlit run app.py
```

The interface will deploy to `http://localhost:8501`.

---

## 📂 Project Structure

```text
cinematch/
│
├── app.py               # Main Streamlit application and UI logic
├── movies.pkl           # Serialized movie dataset (Required)
├── similarity.pkl       # Serialized ML similarity matrix (Required)
├── README.md            # Project documentation
└── requirements.txt     # Python dependencies (Optional but recommended)
```

---

## 🎨 Design System

* **Typography:** * *Headings:* Playfair Display (Serif)
  * *Interface:* Inter (Sans-serif) & DM Sans (Search Input)
* **Color Palette:**
  * *Background:* Deep Charcoal Radial Gradient (`#1A1A1A` to `#050505`)
  * *Text Prime:* Soft White (`#EAEAEA`)
  * *Accents:* Muted Gold (`#D4AF37` / `#C9A84C`)
* **Visual Texture:** CSS-generated SVG fractal noise overlay (opacity: 0.03).

---

## ⚖️ License

Distributed under the MIT License. See `LICENSE` for more information.
```