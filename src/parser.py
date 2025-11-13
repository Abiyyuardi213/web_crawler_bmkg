from src.utils import load_json, save_json

def parse_all():
    data = load_json("data/processed/weather.json")
    return data
