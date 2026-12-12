
from flask import Flask, jsonify, render_template_string, request
import requests
import time

app = Flask(__name__)

API = "https://vpic.nhtsa.dot.gov/api/vehicles"
cache = {}

def get_data(url):
    now = time.time()

    if url in cache and now - cache[url]["time"] < 3600:
        return cache[url]["data"]

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        data = response.json()
        cache[url] = {"time": now, "data": data}
        return data
    except requests.RequestException:
        return None


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/api/makes")
def makes():
    data = get_data(f"{API}/GetAllMakes?format=json")

    if not data:
        return jsonify({"error": "Vehicle database is temporarily unavailable"}), 503

    results = data.get("Results", [])
    results.sort(key=lambda item: item.get("MakeName", "").lower())

    return jsonify([
        {"id": item.get("Make_ID"), "name": item.get("MakeName")}
        for item in results
    ])


@app.route("/api/models")
def models():
    make = request.args.get("make", "").strip()
    year = request.args.get("year", "").strip()

    if not make:
        return jsonify({"error": "Select a manufacturer first"}), 400

    if not make.replace(" ", "").isalnum():
        return jsonify({"error": "Invalid manufacturer"}), 400

    if year:
        if not year.isdigit() or not 1995 <= int(year) <= 2026:
            return jsonify({"error": "Invalid model year"}), 400
        url = f"{API}/GetModelsForMakeYear/make/{make}/modelyear/{year}?format=json"
    else:
        url = f"{API}/GetModelsForMake/{make}?format=json"

    data = get_data(url)

    if not data:
        return jsonify({"error": "Could not load models"}), 503

    results = data.get("Results", [])

    return jsonify([
        {
            "name": item.get("Model_Name", "Unknown model"),
            "make": item.get("Make_Name", make)
        }
        for item in results
    ])


HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Caraholic.revvs | The Automotive World</title>

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --red: #e50920;
    --dark: #080808;
    --panel: #141414;
    --muted: #999;
}

body {
    background: var(--dark);
    color: white;
    font-family: Arial, sans-serif;
}

html {
    scroll-behavior: smooth;
}

header {
    height: 75px;
    padding: 0 7%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(5,5,5,.96);
    border-bottom: 1px solid #242424;
    position: sticky;
    top: 0;
    z-index: 10;
}

.logo {
    font-size: 22px;
    font-weight: 900;
    letter-spacing: -1px;
}

.logo span {
    color: var(--red);
}

nav {
    display: flex;
    gap: 25px;
}

nav a {
    color: #ddd;
    text-decoration: none;
    font-size: 13px;
}

nav a:hover {
    color: var(--red);
}

.hero {
    min-height: 570px;
    padding: 100px 8%;
    display: flex;
    align-items: center;
    background:
    linear-gradient(90deg, #080808 5%, rgba(8,8,8,.88) 42%, rgba(8,8,8,.25)),
    linear-gradient(0deg, #080808, transparent 35%),
    url("https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=1800&q=85")
    center/cover;
}

.hero-content {
    max-width: 620px;
}

.tag {
    color: var(--red);
    font-weight: bold;
    letter-spacing: 4px;
    font-size: 12px;
    margin-bottom: 20px;
}

.hero h1 {
    font-size: clamp(42px, 7vw, 76px);
    line-height: 1.02;
    font-weight: 900;
    margin-bottom: 22px;
}

.hero h1 span {
    color: var(--red);
}

.hero p {
    color: #bbb;
    line-height: 1.8;
    max-width: 470px;
    margin-bottom: 30px;
}

.btn {
    display: inline-block;
    background: var(--red);
    color: white;
    text-decoration: none;
    padding: 15px 25px;
    border: none;
    font-weight: bold;
    cursor: pointer;
    border-radius: 3px;
}

.btn:hover {
    background: #b80016;
}

section {
    padding: 75px 8%;
}

.section-title {
    font-size: 32px;
    margin-bottom: 12px;
}

.section-title span {
    color: var(--red);
}

.section-subtitle {
    color: var(--muted);
    margin-bottom: 35px;
    line-height: 1.6;
}

.features {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 18px;
}

.feature-card {
    background: var(--panel);
    border: 1px solid #292929;
    padding: 27px;
    border-radius: 5px;
    transition: .25s;
}

.feature-card:hover {
    border-color: var(--red);
    transform: translateY(-5px);
}

.feature-card .symbol {
    color: var(--red);
    font-size: 30px;
    margin-bottom: 18px;
}

.feature-card h3 {
    margin-bottom: 10px;
}

.feature-card p {
    color: #999;
    font-size: 13px;
    line-height: 1.7;
}

.search-section {
    background: #0e0e0e;
}

.search-box {
    background: var(--panel);
    border: 1px solid #303030;
    padding: 25px;
    border-radius: 6px;
}

.search-grid {
    display: grid;
    grid-template-columns: 2fr 1fr auto;
    gap: 12px;
}

select, input {
    width: 100%;
    padding: 15px;
    background: #080808;
    color: white;
    border: 1px solid #383838;
    border-radius: 3px;
    outline: none;
}

select:focus, input:focus {
    border-color: var(--red);
}

.results {
    margin-top: 25px;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 13px;
}

.car-result {
    padding: 20px;
    background: #191919;
    border-left: 3px solid var(--red);
    border-radius: 3px;
}

.car-result h3 {
    font-size: 16px;
    margin-bottom: 8px;
}

.car-result p {
    color: #999;
    font-size: 12px;
}

.status {
    color: #aaa;
    margin-top: 18px;
    font-size: 13px;
}

.featured {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 18px;
}

.car-card {
    min-height: 230px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 23px;
    background: linear-gradient(0deg, #080808, transparent),
    #1b1b1b;
    border: 1px solid #292929;
    border-radius: 5px;
}

.car-card h3 {
    font-size: 22px;
}

.car-card p {
    color: #aaa;
    font-size: 13px;
    margin-top: 8px;
}

footer {
    text-align: center;
    padding: 35px 15px;
    background: #050505;
    border-top: 1px solid #222;
    color: #777;
    font-size: 12px;
    line-height: 2;
}

footer strong {
    color: white;
}

@media(max-width: 650px) {
    header {
        padding: 0 5%;
    }

    nav {
        gap: 12px;
    }

    nav a {
        font-size: 11px;
    }

    .hero {
        min-height: 500px;
        padding: 70px 6%;
    }

    section {
        padding: 55px 6%;
    }

    .search-grid {
        grid-template-columns: 1fr;
    }
}
</style>
</head>

<body>

<header>
    <div class="logo">CARAHOLIC<span>.REVVS</span></div>

    <nav>
        <a href="#home">HOME</a>
        <a href="#explore">EXPLORE</a>
        <a href="#search">CARS</a>
    </nav>
</header>

<main>

<div class="hero" id="home">
    <div class="hero-content">
        <div class="tag">THE WORLD OF AUTOMOBILES</div>

        <h1>DRIVEN BY<br> <span>PASSION.</span></h1>

        <p>
            Discover legendary machines, explore automotive
            engineering and experience the world of cars.
            This is more than a website. This is a lifestyle.
        </p>

        <a href="#search" class="btn">EXPLORE CARS ↗</a>
    </div>
</div>

<section id="explore">
    <div class="tag">WHAT WE OFFER</div>
    <h2 class="section-title">ENTER THE <span>AUTOMOTIVE WORLD</span></h2>
    <p class="section-subtitle">
        One destination for everything automotive.
    </p>

    <div class="features">
        <div class="feature-card">
            <div class="symbol">01</div>
            <h3>Car Database</h3>
            <p>Explore manufacturers and vehicle models from our connected database.</p>
        </div>

        <div class="feature-card">
            <div class="symbol">02</div>
            <h3>Car Discovery</h3>
            <p>Find vehicles by manufacturer and model year.</p>
        </div>

        <div class="feature-card">
            <div class="symbol">03</div>
            <h3>Car Culture</h3>
            <p>A place for automotive enthusiasts, engineering and design.</p>
        </div>

        <div class="feature-card">
            <div class="symbol">04</div>
            <h3>Coming Soon</h3>
            <p>Comparisons, specifications and a custom car configurator.</p>
        </div>
    </div>
</section>

<section class="search-section" id="search">
    <div class="tag">VEHICLE DATABASE</div>
    <h2 class="section-title">FIND YOUR <span>MACHINE.</span></h2>
    <p class="section-subtitle">
        Choose a manufacturer and model year to discover available vehicles.
    </p>

    <div class="search-box">
        <div class="search-grid">
            <select id="make">
                <option value="">Loading manufacturers...</option>
            </select>

            <select id="year">
                <option value="">All available years</option>
            </select>

            <button class="btn" onclick="searchCars()">SEARCH</button>
        </div>

        <div class="status" id="status">
            Connecting to vehicle database...
        </div>

        <div class="results" id="results"></div>
    </div>
</section>

<section>
    <div class="tag">THE COLLECTION</div>
    <h2 class="section-title">BUILT FOR <span>ENTHUSIASTS.</span></h2>
    <p class="section-subtitle">
        A few icons that represent automotive passion.
    </p>

    <div class="featured">
        <div class="car-card">
            <h3>Japanese Legends</h3>
            <p>Precision. Performance. Culture.</p>
        </div>

        <div class="car-card">
            <h3>German Engineering</h3>
            <p>Power meets perfection.</p>
        </div>

        <div class="car-card">
            <h3>American Muscle</h3>
            <p>Raw power. Timeless attitude.</p>
        </div>

        <div class="car-card">
            <h3>Hypercar World</h3>
            <p>Engineering beyond limits.</p>
        </div>
    </div>
</section>

</main>

<footer>
    <strong>CARAHOLIC.REVVS</strong><br>
    BUILT WITH PASSION FOR AUTOMOBILES.<br>
    © 2026 CARAHOLIC.REVVS
</footer>

<script>
const makeSelect = document.getElementById("make");
const yearSelect = document.getElementById("year");
const results = document.getElementById("results");
const statusText = document.getElementById("status");

for (let y = 2026; y >= 1996; y--) {
    const option = document.createElement("option");
    option.value = y;
    option.textContent = y;
    yearSelect.appendChild(option);
}

async function loadMakes() {
    try {
        const response = await fetch("/api/makes");

        if (!response.ok) throw new Error("Database unavailable");

        const makes = await response.json();

        makeSelect.innerHTML = '<option value="">Select manufacturer</option>';

        makes.forEach(item => {
            const option = document.createElement("option");
            option.value = item.name;
            option.textContent = item.name;
            makeSelect.appendChild(option);
        });

        statusText.textContent =
            makes.length + " manufacturers loaded. Choose one to begin.";

    } catch (error) {
        makeSelect.innerHTML = '<option value="">Could not load manufacturers</option>';
        statusText.textContent = "Unable to connect. Please refresh and try again.";
    }
}

async function searchCars() {
    const make = makeSelect.value;
    const year = yearSelect.value;

    if (!make) {
        statusText.textContent = "Please select a manufacturer first.";
        return;
    }

    results.innerHTML = "";
    statusText.textContent = "Searching vehicle database...";

    try {
        const params = new URLSearchParams({make, year});
        const response = await fetch("/api/models?" + params);

        const cars = await response.json();

        if (!response.ok) throw new Error(cars.error || "Search failed");

        if (cars.length === 0) {
            statusText.textContent = "No models found for this selection.";
            return;
        }

        statusText.textContent = cars.length + " models found.";

        cars.forEach(car => {
            const card = document.createElement("div");
            card.className = "car-result";

            const title = document.createElement("h3");
            title.textContent = car.name;

            const detail = document.createElement("p");
            detail.textContent = car.make + (year ? " • " + year : "");

            card.appendChild(title);
            card.appendChild(detail);
            results.appendChild(card);
        });

    } catch (error) {
        statusText.textContent = error.message;
    }
}

loadMakes();
</script>

</body>
</html>
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
