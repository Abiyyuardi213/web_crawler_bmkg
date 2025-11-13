from flask import Flask, render_template, request
from src import scraper, parser, comparator

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/scrape", methods=["POST"])
def scrape():
    print("🚀 Mulai scraping...")
    _, single_time = scraper.scrape_single()
    _, multi_time = scraper.scrape_multi()

    weather_data = parser.parse_all()
    comparison = {
        "single": round(single_time, 2),
        "multi": round(multi_time, 2),
        **comparator.compare(single_time, multi_time)
    }

    print("✅ Scraping selesai.")
    return render_template("result.html", weather=weather_data, comparison=comparison)

if __name__ == "__main__":
    app.run(debug=True)
