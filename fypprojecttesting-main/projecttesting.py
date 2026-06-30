import re
import os
import csv
import json
import hmac
import hashlib
import secrets
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

import streamlit as st

try:
    import ollama
except ImportError:
    ollama = None


st.set_page_config(
    page_title="MyCar Advisor Malaysia",
    page_icon="🚗",
    layout="wide",
)


CAR_DATABASE: List[Dict] = [
    {
        "name": "Perodua Myvi 1.5 AV",
        "brand": "Perodua",
        "type": "Hatchback",
        "price_rm": 59500,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 21.1,
        "boot_space_l": 277,
        "maintenance_level": "Low",
        "best_for": ["city driving", "students", "first car", "low maintenance", "fuel saving"],
        "pros": [
            "Affordable ownership cost",
            "Easy to drive in Malaysian cities",
            "Good fuel efficiency",
            "Strong resale value",
        ],
        "cons": [
            "Limited boot space for large families",
            "Not ideal for frequent long-distance cargo use",
        ],
        "why_this_car": "The Myvi is a practical all-rounder for Malaysians who want low running cost, easy parking, and dependable daily transport.",
        "usage_recommendation": "Best for daily city commutes, campus travel, and small families that want good fuel savings.",
        "maintenance_advice": [
            "Service engine oil and filter every 10,000 km or as stated in the service booklet.",
            "Check tyre pressure monthly because city driving and hot weather can affect it.",
            "Rotate tyres every 10,000 km to maintain even wear.",
            "Inspect battery health before festive long-distance travel.",
        ],
    },
    {
        "name": "Perodua Bezza 1.3 AV",
        "brand": "Perodua",
        "type": "Sedan",
        "price_rm": 49980,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 22.0,
        "boot_space_l": 508,
        "maintenance_level": "Low",
        "best_for": ["e-hailing", "fuel saving", "budget buyers", "city driving", "small family"],
        "pros": [
            "Very fuel efficient",
            "Large boot for a budget sedan",
            "Low maintenance cost",
            "Practical for e-hailing use",
        ],
        "cons": [
            "Simple cabin design",
            "Performance is focused on efficiency, not sporty driving",
        ],
        "why_this_car": "The Bezza suits owners who prioritize fuel savings, low monthly cost, and a useful sedan boot for daily tasks.",
        "usage_recommendation": "Recommended for budget-conscious drivers, Grab drivers, and owners who do a lot of daily mileage.",
        "maintenance_advice": [
            "Monitor brake pad wear more often if used for e-hailing or heavy urban traffic.",
            "Keep the cabin air filter clean because frequent city use can build up dust quickly.",
            "Use regular scheduled servicing to preserve fuel economy.",
            "Check alignment after pothole impacts during rainy seasons.",
        ],
    },
    {
        "name": "Proton Saga 1.3 Premium S",
        "brand": "Proton",
        "type": "Sedan",
        "price_rm": 44800,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 15.2,
        "boot_space_l": 420,
        "maintenance_level": "Low",
        "best_for": ["budget buyers", "first car", "small family", "highway driving"],
        "pros": [
            "Affordable purchase price",
            "Comfortable ride quality",
            "Stable for highway use",
            "Spacious enough for daily family use",
        ],
        "cons": [
            "Fuel economy is not class-leading",
            "Interior technology is more basic than newer models",
        ],
        "why_this_car": "The Saga is a strong value choice when comfort and purchase price matter more than advanced features.",
        "usage_recommendation": "Good for first-time owners, family errands, and mixed town-highway driving on a tight budget.",
        "maintenance_advice": [
            "Inspect suspension and tyres regularly if driving on uneven roads.",
            "Change engine oil according to service intervals to protect long-term reliability.",
            "Watch coolant level before long balik kampung trips.",
            "Clean wiper blades and check washer fluid during monsoon periods.",
        ],
    },
    {
        "name": "Proton X50 1.5 TGDi Flagship",
        "brand": "Proton",
        "type": "SUV",
        "price_rm": 113300,
        "seats": 5,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 15.3,
        "boot_space_l": 330,
        "maintenance_level": "Medium",
        "best_for": ["young professionals", "small family", "highway driving", "technology lovers"],
        "pros": [
            "Modern safety and infotainment features",
            "Strong turbocharged performance",
            "Comfortable elevated driving position",
            "Popular compact SUV choice in Malaysia",
        ],
        "cons": [
            "Higher ownership cost than entry-level cars",
            "Rear space is less generous than larger SUVs",
        ],
        "why_this_car": "The X50 stands out for drivers who want a stylish SUV feel, advanced features, and stronger performance for mixed city-highway use.",
        "usage_recommendation": "Recommended for professionals or small families who want comfort, safety tech, and occasional interstate travel ability.",
        "maintenance_advice": [
            "Use quality fuel and follow turbo-engine servicing intervals closely.",
            "Check tyres and brakes before long highway journeys because the vehicle is often driven faster.",
            "Keep software and infotainment updates current through authorized service centers when available.",
            "Inspect air-conditioning performance regularly in hot weather conditions.",
        ],
    },
    {
        "name": "Honda City 1.5 RS e:HEV",
        "brand": "Honda",
        "type": "Sedan",
        "price_rm": 111900,
        "seats": 5,
        "transmission": "e-CVT",
        "fuel_type": "Hybrid",
        "fuel_economy_km_l": 27.8,
        "boot_space_l": 519,
        "maintenance_level": "Medium",
        "best_for": ["fuel saving", "professionals", "small family", "technology lovers", "city driving"],
        "pros": [
            "Excellent fuel efficiency",
            "Smooth urban driving experience",
            "Large boot space",
            "Good safety package",
        ],
        "cons": [
            "Higher upfront price",
            "Hybrid system may be less familiar to some owners",
        ],
        "why_this_car": "The City e:HEV makes sense for owners who drive often in traffic and want premium efficiency without moving to a larger SUV.",
        "usage_recommendation": "Best for urban commuters and professionals who want lower fuel use with sedan practicality.",
        "maintenance_advice": [
            "Follow Honda hybrid service intervals carefully.",
            "Have the high-voltage system checked only by qualified technicians.",
            "Keep 12V battery and software diagnostics in good condition.",
            "Maintain proper tyre pressure to maximize hybrid efficiency.",
        ],
    },
    {
        "name": "Toyota Corolla Cross 1.8V",
        "brand": "Toyota",
        "type": "SUV",
        "price_rm": 137000,
        "seats": 5,
        "transmission": "CVT",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 15.4,
        "boot_space_l": 440,
        "maintenance_level": "Medium",
        "best_for": ["family", "highway driving", "comfort", "suv buyers", "daily use"],
        "pros": [
            "Comfortable and practical family SUV",
            "Strong reliability image",
            "Good ride height and visibility",
            "Reasonable boot space",
        ],
        "cons": [
            "More expensive than local-brand alternatives",
            "Not the sportiest option in its segment",
        ],
        "why_this_car": "The Corolla Cross is a sensible SUV pick for buyers who value comfort, reliability, and easy everyday family usability.",
        "usage_recommendation": "Recommended for family commuting, school runs, and comfortable weekend highway trips.",
        "maintenance_advice": [
            "Service CVT fluid according to Toyota guidance.",
            "Inspect tyres, especially if frequently carrying passengers and luggage.",
            "Clean the cabin filter and air-con system regularly in humid conditions.",
            "Check brake condition before long holiday travel.",
        ],
    },
    {
        "name": "Mitsubishi Xpander Plus",
        "brand": "Mitsubishi",
        "type": "MPV",
        "price_rm": 99800,
        "seats": 7,
        "transmission": "Automatic",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 14.5,
        "boot_space_l": 495,
        "maintenance_level": "Medium",
        "best_for": ["large family", "7-seater", "school runs", "road trips", "flexible seating"],
        "pros": [
            "Seven-seat practicality",
            "Flexible cabin arrangement",
            "Comfortable family-focused ride",
            "Good value for a people mover",
        ],
        "cons": [
            "Less powerful when fully loaded",
            "Fuel use is higher than compact sedans",
        ],
        "why_this_car": "The Xpander is a practical answer for Malaysian families who need extra seats without moving to a very expensive SUV.",
        "usage_recommendation": "Best for parents, carpooling, family trips, and owners who need flexible seat folding for cargo.",
        "maintenance_advice": [
            "Check rear tyre and brake wear because MPVs often carry heavier loads.",
            "Inspect suspension if the car is regularly used with full passengers.",
            "Clean air vents and rear cabin areas to keep passenger comfort high.",
            "Check spare tyre condition before interstate trips.",
        ],
    },
    {
        "name": "Perodua Alza 1.5 AV",
        "brand": "Perodua",
        "type": "MPV",
        "price_rm": 75800,
        "seats": 7,
        "transmission": "D-CVT",
        "fuel_type": "Petrol",
        "fuel_economy_km_l": 18.9,
        "boot_space_l": 137,
        "maintenance_level": "Low",
        "best_for": ["large family", "7-seater", "budget family", "school runs", "fuel saving"],
        "pros": [
            "Affordable seven-seater",
            "Efficient for an MPV",
            "Modern safety features",
            "Easy ownership cost",
        ],
        "cons": [
            "Boot space is limited when all seats are in use",
            "Not intended for sporty driving",
        ],
        "why_this_car": "The Alza is ideal when you need seven seats, manageable monthly cost, and good fuel efficiency for family use.",
        "usage_recommendation": "Recommended for growing families who want practical seating for daily errands and weekend trips.",
        "maintenance_advice": [
            "Monitor tyre pressure carefully when the car is fully loaded.",
            "Fold and operate seats gently to keep cabin mechanisms in good shape.",
            "Follow routine servicing to maintain D-CVT smoothness.",
            "Check rear air-conditioning performance if carrying many passengers often.",
        ],
    },
]


GREETING_KEYWORDS = {"hello", "hi", "hey", "good morning", "good afternoon", "good evening", "greetings"}
MAINTENANCE_KEYWORDS = {"maintain", "maintenance", "service", "repair", "engine oil", "tyre", "battery", "brake"}
COMPARE_KEYWORDS = {"compare", "comparison", "versus", "vs"}
WHY_KEYWORDS = {"why", "explain", "reason", "why this car"}
USAGE_KEYWORDS = {"usage", "recommend", "recommendation", "daily", "commute", "highway", "city", "family", "student"}
SEAT_KEYWORDS = {"seat", "seats", "seater", "7 seater", "5 seater"}
INFO_KEYWORDS = {"info", "information", "details", "spec", "specification", "about"}
OLLAMA_DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:latest")
CSV_DATASET_PATH = Path(__file__).with_name("Malaysia_Final_CarList_Compiled.csv")
USER_DATA_PATH = Path(__file__).with_name("users.json")

KNOWN_FIVE_SEATER_MODELS = {
    "axia",
    "bezza",
    "city",
    "corolla cross",
    "kancil",
    "myvi",
    "saga",
    "vios",
    "viva",
    "x50",
}
KNOWN_SEVEN_SEATER_MODELS = {
    "alza",
    "alphard",
    "aruz",
    "avanza",
    "br-v",
    "brv",
    "estima",
    "exora",
    "fortuner",
    "innova",
    "livina",
    "serena",
    "sienta",
    "sorento",
    "santa fe",
    "vellfire",
    "wish",
    "xpander",
}



def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def parse_int(value) -> Optional[int]:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.upper() == "NA":
        return None
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None


def infer_listing_body_type(description: str, listing_type: str) -> str:
    normalized = normalize_text(f"{description} {listing_type}")
    if "hatchback" in normalized:
        return "Hatchback"
    if "sedan" in normalized:
        return "Sedan"
    if "suv" in normalized:
        return "SUV"
    if "mpv" in normalized or "wagon" in normalized:
        return "MPV"
    return listing_type or "Listing"


def infer_listing_seats(make: str, model: str, description: str, body_type: str) -> int:
    normalized_model = normalize_text(model)
    if normalized_model in KNOWN_FIVE_SEATER_MODELS:
        return 5
    if normalized_model in KNOWN_SEVEN_SEATER_MODELS:
        return 7

    normalized = normalize_text(f"{make} {model} {description} {body_type}")
    has_explicit_seven_seat_text = re.search(r"\b(7\s*-?\s*seat(?:er)?s?|seven\s+seat(?:er)?s?)\b", normalized)
    has_known_seven_seater_name = any(
        re.search(rf"\b{re.escape(keyword)}\b", normalized)
        for keyword in KNOWN_SEVEN_SEATER_MODELS
    )
    if has_explicit_seven_seat_text or has_known_seven_seater_name:
        return 7
    return 5


@st.cache_data(show_spinner=False)
def load_csv_listings() -> List[Dict]:
    if not CSV_DATASET_PATH.exists():
        return []

    listings = []
    with CSV_DATASET_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            make = row.get("Make", "").strip()
            model = row.get("Model", "").strip()
            year = parse_int(row.get("Year"))
            description = row.get("Desc", "").strip()
            listing_type = row.get("Car.Type", "").strip()
            body_type = infer_listing_body_type(description, listing_type)
            name_parts = [str(year) if year else "", make, model]
            name = " ".join(part for part in name_parts if part).strip() or description

            listings.append(
                {
                    "source": "CSV listing",
                    "name": name,
                    "description": description,
                    "brand": make,
                    "model": model,
                    "year": year,
                    "type": body_type,
                    "seats": infer_listing_seats(make, model, description, body_type),
                    "listing_type": listing_type,
                    "price_rm": parse_int(row.get("Price")),
                    "engine_cap": row.get("Engine.Cap", "").strip(),
                    "transmission": row.get("Transm", "").strip(),
                    "mileage": parse_int(row.get("Mileage")),
                    "color": row.get("Color", "").strip(),
                    "updated": row.get("Updated", "").strip(),
                    "link": row.get("Link", "").strip(),
                }
            )
    return listings


def find_car_by_name(user_text: str) -> Optional[Dict]:
    normalized = normalize_text(user_text)
    for car in CAR_DATABASE:
        if normalize_text(car["name"]) in normalized:
            return car
    for car in CAR_DATABASE:
        brand_model = normalize_text(" ".join(car["name"].split()[:2]))
        if brand_model in normalized:
            return car
    return None


def find_relevant_listings(user_text: str, limit: int = 8) -> List[Dict]:
    normalized = normalize_text(user_text)
    tokens = {token for token in re.findall(r"[a-z0-9]+", normalized) if len(token) > 1}
    if not tokens:
        return []

    scored_listings = []
    for listing in load_csv_listings():
        searchable = normalize_text(
            f"{listing['name']} {listing['description']} {listing['brand']} {listing['model']} "
            f"{listing['year'] or ''} {listing['type']} {listing['transmission']} {listing['color']}"
        )
        score = sum(1 for token in tokens if token in searchable)
        if listing["brand"] and normalize_text(listing["brand"]) in normalized:
            score += 3
        if listing["model"] and normalize_text(listing["model"]) in normalized:
            score += 5
        if score:
            scored_listings.append((score, listing))

    scored_listings.sort(key=lambda item: (-item[0], item[1]["price_rm"] or 10**12))
    return [listing for _, listing in scored_listings[:limit]]


def extract_two_cars(user_text: str) -> List[Dict]:
    normalized = normalize_text(user_text)
    matches = []
    for car in CAR_DATABASE:
        if normalize_text(car["name"]) in normalized:
            matches.append(car)
    if len(matches) >= 2:
        return matches[:2]
    for car in CAR_DATABASE:
        brand_model = normalize_text(" ".join(car["name"].split()[:2]))
        if brand_model in normalized and car not in matches:
            matches.append(car)
    return matches[:2]


def format_currency(value: int) -> str:
    return f"RM {value:,.0f}"


def display_model_name(name: str, brand: str = "") -> str:
    cleaned_name = name.strip()
    cleaned_brand = brand.strip()
    if cleaned_brand and normalize_text(cleaned_name).startswith(normalize_text(cleaned_brand)):
        cleaned_name = cleaned_name[len(cleaned_brand):].strip()

    cleaned_name = re.sub(r"\b\d{3,4}\s*cc\b", "", cleaned_name, flags=re.IGNORECASE)
    cleaned_name = re.sub(r"\b\d+(?:\.\d+)?\b.*$", "", cleaned_name).strip()
    cleaned_name = re.sub(r"\s+", " ", cleaned_name).strip(" -()")
    return cleaned_name or name.strip()


def seat_count_response(user_text: str, selected_car: Optional[Dict]) -> Optional[str]:
    normalized = normalize_text(user_text)
    is_seat_count_question = (
        "how many" in normalized
        or "number of seat" in normalized
        or re.search(r"\b(seat|seats|seater|seaters)\b.*\b(have|has|got)\b", normalized)
    )
    if not is_seat_count_question:
        return None

    if selected_car:
        model_name = display_model_name(selected_car["name"], selected_car["brand"])
        return f"{model_name} had {selected_car['seats']} seaters."

    listings = find_relevant_listings(user_text, limit=1)
    if listings:
        listing = listings[0]
        model_name = display_model_name(listing["model"] or listing["name"], listing["brand"])
        return f"{model_name} had {listing['seats']} seaters."

    return None


def format_car_card(car: Dict) -> str:
    return (
        f"**{car['name']}**\n\n"
        f"- Brand: {car['brand']}\n"
        f"- Type: {car['type']}\n"
        f"- Price: {format_currency(car['price_rm'])}\n"
        f"- Seats: {car['seats']}\n"
        f"- Transmission: {car['transmission']}\n"
        f"- Fuel: {car['fuel_type']}\n"
        f"- Fuel economy: {car['fuel_economy_km_l']} km/L\n"
        f"- Boot space: {car['boot_space_l']} L\n"
        f"- Maintenance level: {car['maintenance_level']}\n"
        f"- Best for: {', '.join(car['best_for'])}"
    )


def greeting_response() -> str:
    return (
        "Hello! I am your Malaysian Car Advisory Chatbot. "
        "I can help with car information, explain why a car suits you, compare cars, suggest cars by driving usage, recommend by seat count, and give maintenance advice."
    )


def explain_why_car(car: Dict) -> str:
    pros = "\n".join([f"- {item}" for item in car["pros"][:3]])
    return (
        f"**Why choose {car['name']}?**\n\n"
        f"{car['why_this_car']}\n\n"
        f"Top strengths:\n{pros}"
    )


def compare_cars(car1: Dict, car2: Dict) -> str:
    better_price = car1["name"] if car1["price_rm"] < car2["price_rm"] else car2["name"]
    better_economy = car1["name"] if car1["fuel_economy_km_l"] > car2["fuel_economy_km_l"] else car2["name"]
    more_seats = car1["name"] if car1["seats"] > car2["seats"] else car2["name"]
    larger_boot = car1["name"] if car1["boot_space_l"] > car2["boot_space_l"] else car2["name"]

    return (
        f"**Car Comparison: {car1['name']} vs {car2['name']}**\n\n"
        f"| Category | {car1['name']} | {car2['name']} |\n"
        f"|---|---|---|\n"
        f"| Price | {format_currency(car1['price_rm'])} | {format_currency(car2['price_rm'])} |\n"
        f"| Type | {car1['type']} | {car2['type']} |\n"
        f"| Seats | {car1['seats']} | {car2['seats']} |\n"
        f"| Fuel Economy | {car1['fuel_economy_km_l']} km/L | {car2['fuel_economy_km_l']} km/L |\n"
        f"| Boot Space | {car1['boot_space_l']} L | {car2['boot_space_l']} L |\n"
        f"| Maintenance Level | {car1['maintenance_level']} | {car2['maintenance_level']} |\n\n"
        f"Quick summary:\n"
        f"- Better price value: {better_price}\n"
        f"- Better fuel economy: {better_economy}\n"
        f"- More seating capacity: {more_seats}\n"
        f"- Larger boot space: {larger_boot}"
    )


def recommend_by_usage(user_text: str) -> str:
    normalized = normalize_text(user_text)
    recommendations = []

    if any(word in normalized for word in ["city", "traffic", "daily", "commute", "student"]):
        recommendations = [car for car in CAR_DATABASE if "city driving" in car["best_for"] or "students" in car["best_for"]]
        reason = "For city driving and daily commuting, fuel efficiency, low maintenance, and easy parking matter most."
    elif any(word in normalized for word in ["family", "kids", "school", "large family"]):
        recommendations = [car for car in CAR_DATABASE if car["seats"] >= 7 or "family" in car["best_for"]]
        reason = "For family use, practical seating, comfort, and cargo flexibility are usually the main priorities."
    elif any(word in normalized for word in ["highway", "balik kampung", "long distance", "road trip"]):
        recommendations = [car for car in CAR_DATABASE if "highway driving" in car["best_for"] or "road trips" in car["best_for"]]
        reason = "For highway usage, stability, comfort, and enough power for overtaking are important."
    elif any(word in normalized for word in ["ehailing", "grab"]):
        recommendations = [car for car in CAR_DATABASE if "e-hailing" in car["best_for"]]
        reason = "For e-hailing, low fuel cost, reliable servicing, and passenger practicality are key."
    else:
        recommendations = sorted(CAR_DATABASE, key=lambda x: (x["price_rm"], -x["fuel_economy_km_l"]))[:3]
        reason = "Without a specific driving pattern, these are balanced options with practical ownership value."

    top = recommendations[:3]
    lines = [reason, ""]
    for car in top:
        lines.append(
            f"- **{car['name']}**: {car['usage_recommendation']} Price: {format_currency(car['price_rm'])}."
        )
    return "\n".join(lines)


def wants_complete_dataset_answer(user_text: str) -> bool:
    normalized = normalize_text(user_text)
    return any(word in normalized for word in ["all", "every", "complete", "full", "entire", "dataset"])


def has_real_value(value: str) -> bool:
    return bool(value and value.strip() and value.strip().upper() not in {"-", "NA", "N/A"})


def summarize_listing_group(name: str, listings: List[Dict]) -> str:
    sorted_listings = sorted(listings, key=lambda listing: listing["price_rm"] or 10**12)
    sample = sorted_listings[0]
    prices = [listing["price_rm"] for listing in sorted_listings if listing["price_rm"] is not None]
    if prices:
        price_text = (
            format_currency(min(prices))
            if min(prices) == max(prices)
            else f"{format_currency(min(prices))} - {format_currency(max(prices))}"
        )
    else:
        price_text = "Price not listed"
    transmissions = sorted({listing["transmission"] for listing in sorted_listings if has_real_value(listing["transmission"])})
    transmission_text = ", ".join(transmissions) if transmissions else "transmission not listed"
    engine_caps = sorted({listing["engine_cap"] for listing in sorted_listings if has_real_value(listing["engine_cap"])})
    engine_text = ", ".join(engine_caps[:3]) if engine_caps else "engine capacity not listed"
    if len(engine_caps) > 3:
        engine_text += f" (+{len(engine_caps) - 3} more)"
    listing_word = "listing" if len(listings) == 1 else "listings"
    return (
        f"- **{name}**: {sample['type']}, {price_text}, {transmission_text}, "
        f"{engine_text}, {len(listings)} {listing_word}."
    )


def recommend_by_seats(user_text: str) -> str:
    normalized = normalize_text(user_text)
    seat_match = re.search(r"(\d+)\s*-?\s*seat|\b(\d+)\s*-?\s*seater", normalized)
    desired_seats = None
    if seat_match:
        desired_seats = int(next(group for group in seat_match.groups() if group))
    elif "family" in normalized or "large" in normalized:
        desired_seats = 7
    else:
        desired_seats = 5

    curated_matches = [car for car in CAR_DATABASE if car["seats"] == desired_seats]
    csv_matches = [
        listing
        for listing in load_csv_listings()
        if listing["seats"] == desired_seats and listing["price_rm"] is not None
    ]
    csv_matches = sorted(csv_matches, key=lambda listing: (listing["name"], listing["price_rm"] or 10**12))

    if not curated_matches and not csv_matches:
        return f"I could not find a {desired_seats}-seat car in the current dataset."

    csv_groups: Dict[str, List[Dict]] = {}
    for listing in csv_matches:
        csv_groups.setdefault(listing["name"], []).append(listing)
    grouped_csv_matches = sorted(
        csv_groups.items(),
        key=lambda item: (min(listing["price_rm"] or 10**12 for listing in item[1]), item[0]),
    )

    lines = [
        f"I automatically detected **{len(curated_matches)} curated** and "
        f"**{len(csv_matches)} CSV listing** matches for **{desired_seats}-seat** cars."
    ]

    if curated_matches:
        lines.append("\n**Cars suggestions:**")
    for car in curated_matches:
        lines.append(
            f"- **{car['name']}**: {car['type']}, {format_currency(car['price_rm'])}, best for {', '.join(car['best_for'][:3])}."
        )

    if csv_matches:
        lines.append(
            f"\n**{desired_seats} seaters suggestion and year selling price "
            f"({len(grouped_csv_matches)} unique cars detected):**"
        )

    complete_answer = wants_complete_dataset_answer(user_text) or desired_seats == 5
    groups_to_show = grouped_csv_matches if complete_answer else grouped_csv_matches[:20]
    for name, listings in groups_to_show:
        lines.append(summarize_listing_group(name, listings))

    if csv_matches and not complete_answer and len(grouped_csv_matches) > len(groups_to_show):
        lines.append(
            f"\nShowing {len(groups_to_show)} of {len(grouped_csv_matches)} unique CSV cars. "
            f"Ask for all {desired_seats}-seater cars to show the complete detected set."
        )

    return "\n".join(lines)


def maintenance_response(car: Optional[Dict]) -> str:
    if car:
        tips = "\n".join([f"- {tip}" for tip in car["maintenance_advice"]])
        return f"**Maintenance advice for {car['name']}**\n\n{tips}"

    general_tips = [
        "Follow the manufacturer service schedule and keep service records.",
        "Check tyre pressure once a month and before long trips.",
        "Inspect engine oil, coolant, brake fluid, and washer fluid regularly.",
        "Test battery health before rainy season and long-distance travel.",
        "Replace worn wipers and monitor brake condition for safety.",
    ]
    tips = "\n".join([f"- {tip}" for tip in general_tips])
    return f"**General maintenance advice for Malaysian car owners**\n\n{tips}"


def car_info_response(car: Dict) -> str:
    pros = "\n".join([f"- {item}" for item in car["pros"]])
    cons = "\n".join([f"- {item}" for item in car["cons"]])
    return (
        f"{format_car_card(car)}\n\n"
        f"**Advantages**\n{pros}\n\n"
        f"**Things to consider**\n{cons}"
    )


def csv_listing_response(user_text: str) -> Optional[str]:
    listings = find_relevant_listings(user_text, limit=5)
    if not listings:
        return None

    lines = ["**Matching cars from the CSV dataset:**"]
    for listing in listings:
        price = format_currency(listing["price_rm"]) if listing["price_rm"] else "Price not listed"
        mileage = f"{listing['mileage']:,} km" if listing["mileage"] is not None else "Mileage not listed"
        lines.append(
            (
                f"- **{listing['name']}**: {price}, {listing['transmission'] or 'transmission not listed'}, "
                f"{listing['engine_cap'] or 'engine capacity not listed'}, {mileage}, "
                f"{listing['color'] or 'color not listed'}, updated {listing['updated'] or 'date not listed'}."
            )
        )
    return "\n".join(lines)


def format_listing_line(listing: Dict) -> str:
    price = format_currency(listing["price_rm"]) if listing["price_rm"] else "Price not listed"
    mileage = f"{listing['mileage']:,} km" if listing["mileage"] is not None else "Mileage not listed"
    return (
        f"{listing['name']} | Brand: {listing['brand']} | Model: {listing['model']} | "
        f"Type: {listing['type']} | Seats: {listing['seats']} | Listing type: {listing['listing_type']} | "
        f"Price: {price} | Engine: {listing['engine_cap']} | Transmission: {listing['transmission']} | "
        f"Mileage: {mileage} | Color: {listing['color']} | Updated: {listing['updated']}"
    )


def build_ollama_car_context(user_text: str = "") -> str:
    car_lines = []
    for car in CAR_DATABASE:
        car_lines.append(
            (
                f"{car['name']} | Brand: {car['brand']} | Type: {car['type']} | "
                f"Price: {format_currency(car['price_rm'])} | Seats: {car['seats']} | "
                f"Transmission: {car['transmission']} | Fuel: {car['fuel_type']} | "
                f"Fuel economy: {car['fuel_economy_km_l']} km/L | Boot: {car['boot_space_l']} L | "
                f"Maintenance: {car['maintenance_level']} | Best for: {', '.join(car['best_for'])} | "
                f"Why: {car['why_this_car']}"
            )
        )

    csv_listings = load_csv_listings()
    context_parts = [
        "Curated advisory cars:",
        "\n".join(car_lines),
    ]

    if csv_listings:
        relevant_listings = find_relevant_listings(user_text, limit=20)
        seat_match = re.search(r"(\d+)\s*-?\s*seat|\b(\d+)\s*-?\s*seater", normalize_text(user_text))
        if seat_match:
            desired_seats = int(next(group for group in seat_match.groups() if group))
            relevant_listings = [
                listing
                for listing in csv_listings
                if listing["seats"] == desired_seats and listing["price_rm"] is not None
            ][:20]
        listings_for_context = relevant_listings or csv_listings[:20]
        context_parts.append(
            f"CSV listing dataset: {len(csv_listings)} Malaysian car listings are loaded from Malaysia_Final_CarList_Compiled.csv."
        )
        context_parts.append("Relevant CSV listings:")
        context_parts.append("\n".join(format_listing_line(listing) for listing in listings_for_context))

    return "\n\n".join(context_parts)


def get_rule_based_response(user_text: str) -> str:
    normalized = normalize_text(user_text)
    selected_car = find_car_by_name(user_text)
    direct_seat_answer = seat_count_response(user_text, selected_car)

    if direct_seat_answer:
        return direct_seat_answer

    if any(keyword in normalized for keyword in GREETING_KEYWORDS):
        return greeting_response()

    if any(keyword in normalized for keyword in COMPARE_KEYWORDS):
        cars = extract_two_cars(user_text)
        if len(cars) == 2:
            return compare_cars(cars[0], cars[1])
        return "Please mention two car models from the list, for example: compare Perodua Myvi 1.5 AV vs Proton Saga 1.3 Premium S."

    if any(keyword in normalized for keyword in WHY_KEYWORDS):
        if selected_car:
            return explain_why_car(selected_car)
        return "Please tell me which car you want explained, for example: why should I choose Perodua Alza 1.5 AV?"

    if any(keyword in normalized for keyword in MAINTENANCE_KEYWORDS):
        return maintenance_response(selected_car)

    if any(keyword in normalized for keyword in SEAT_KEYWORDS):
        return recommend_by_seats(user_text)

    if any(keyword in normalized for keyword in USAGE_KEYWORDS):
        return recommend_by_usage(user_text)

    if selected_car or any(keyword in normalized for keyword in INFO_KEYWORDS):
        if selected_car:
            return car_info_response(selected_car)
        listing_answer = csv_listing_response(user_text)
        if listing_answer:
            return listing_answer
        return "Please mention a car model name so I can show its details."

    listing_answer = csv_listing_response(user_text)
    if listing_answer:
        return listing_answer

    return (
        "I can help with:\n"
        "- Greetings\n"
        "- Car information\n"
        "- Why this car explanation\n"
        "- Car comparison\n"
        "- Driving usage recommendations\n"
        "- Seat-based recommendations\n"
        "- Maintenance advice\n\n"
        "Try asking something like:\n"
        "- Tell me about Proton X50 1.5 TGDi Flagship\n"
        "- Why should I choose Perodua Myvi 1.5 AV?\n"
        "- Compare Honda City 1.5 RS e:HEV vs Toyota Corolla Cross 1.8V\n"
        "- Recommend a car for city driving\n"
        "- Suggest a 7-seater car\n"
        "- Maintenance advice for Perodua Alza 1.5 AV"
    )


def get_ollama_response(user_text: str, model_name: str) -> str:
    if ollama is None:
        raise RuntimeError("The ollama Python package is not installed. Run: pip install -r requirements.txt")

    system_prompt = (
        "You are MyCar Advisor Malaysia, a helpful chatbot for Malaysian car owners. "
        "Answer using the provided car dataset as your main source. "
        "Support greetings, car information, why-this-car explanations, car comparison, "
        "driving usage recommendations, seat-based recommendations, and maintenance advice. "
        "For seat-based recommendations, always combine suitable cars from both the curated advisory cars and the CSV listing dataset when available. "
        "If the user asks outside the dataset, say what you can answer from the dataset and ask a useful follow-up. "
        "Keep answers practical, concise, and formatted in Markdown.\n\n"
        "Car dataset:\n"
        f"{build_ollama_car_context(user_text)}"
    )

    response = ollama.chat(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text},
        ],
        options={"temperature": 0.3},
    )
    return response["message"]["content"].strip()


def get_chatbot_response(user_text: str, use_ollama: bool = False, model_name: str = OLLAMA_DEFAULT_MODEL) -> str:
    direct_seat_answer = seat_count_response(user_text, find_car_by_name(user_text))
    if direct_seat_answer:
        return direct_seat_answer

    if any(keyword in normalize_text(user_text) for keyword in SEAT_KEYWORDS):
        return recommend_by_seats(user_text)

    if use_ollama:
        try:
            return get_ollama_response(user_text, model_name)
        except Exception as error:
            fallback = get_rule_based_response(user_text)
            return (
                f"**Ollama is currently unavailable, so I used the built-in chatbot response.**\n\n"
                f"Reason: `{error}`\n\n"
                f"{fallback}"
            )

    return get_rule_based_response(user_text)


def build_car_table() -> List[Dict]:
    rows = []
    for car in CAR_DATABASE:
        rows.append(
            {
                "source": "Curated advisory",
                "name": car["name"],
                "brand": car["brand"],
                "model": "",
                "year": "",
                "type": car["type"],
                "listing_type": "",
                "price_rm": car["price_rm"],
                "seats": car["seats"],
                "transmission": car["transmission"],
                "fuel_type": car["fuel_type"],
                "fuel_economy_km_l": car["fuel_economy_km_l"],
                "maintenance_level": car["maintenance_level"],
                "engine_cap": "",
                "mileage": "",
                "color": "",
                "updated": "",
            }
        )

    for listing in load_csv_listings():
        rows.append(
            {
                "source": listing["source"],
                "name": listing["name"],
                "brand": listing["brand"],
                "model": listing["model"],
                "year": listing["year"] or "",
                "type": listing["type"],
                "listing_type": listing["listing_type"],
                "price_rm": listing["price_rm"] or "",
                "seats": listing["seats"],
                "transmission": listing["transmission"],
                "fuel_type": "",
                "fuel_economy_km_l": "",
                "maintenance_level": "",
                "engine_cap": listing["engine_cap"],
                "mileage": listing["mileage"] if listing["mileage"] is not None else "",
                "color": listing["color"],
                "updated": listing["updated"],
            }
        )

    return rows


def filter_cars(max_budget: int, seats_needed: int, car_type: str) -> List[Dict]:
    results = []
    for car in CAR_DATABASE:
        if car["price_rm"] <= max_budget and car["seats"] >= seats_needed:
            if car_type == "Any" or car["type"] == car_type:
                results.append(car)
    return sorted(results, key=lambda x: (x["price_rm"], -x["fuel_economy_km_l"]))


def default_welcome_message() -> str:
    return (
        "Welcome to MyCar Advisor Malaysia. Ask me about car details, comparisons, why a car suits you, driving-use recommendations, seat-based suggestions, or maintenance tips."
    )


def load_user_store() -> Dict:
    if not USER_DATA_PATH.exists():
        return {"users": {}}
    try:
        with USER_DATA_PATH.open("r", encoding="utf-8") as user_file:
            data = json.load(user_file)
    except (json.JSONDecodeError, OSError):
        return {"users": {}}

    if not isinstance(data, dict) or not isinstance(data.get("users"), dict):
        return {"users": {}}
    return data


def save_user_store(data: Dict) -> None:
    with USER_DATA_PATH.open("w", encoding="utf-8") as user_file:
        json.dump(data, user_file, indent=2)


def hash_password(password: str, salt: Optional[str] = None) -> Dict[str, str]:
    password_salt = salt or secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        password_salt.encode("utf-8"),
        120000,
    ).hex()
    return {"salt": password_salt, "password_hash": password_hash}


def verify_password(password: str, salt: str, password_hash: str) -> bool:
    attempted_hash = hash_password(password, salt)["password_hash"]
    return hmac.compare_digest(attempted_hash, password_hash)


def validate_registration(username: str, password: str, confirm_password: str, users: Dict) -> Optional[str]:
    if not username or not password or not confirm_password:
        return "Username and password are required."
    if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", username):
        return "Username must be 3-20 characters and only use letters, numbers, or underscore."
    if username.lower() in (existing_username.lower() for existing_username in users):
        return "This username is already registered. Please choose another username."
    if len(password) < 6:
        return "Password must be at least 6 characters."
    if password != confirm_password:
        return "Password and confirm password do not match."
    return None


def user_chat_defaults() -> Dict:
    default_chat = {
        "id": 1,
        "title": "New chat",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": [{"role": "assistant", "content": default_welcome_message()}],
    }
    return {"next_chat_id": 2, "chat_sessions": [default_chat]}


def save_current_user_chats() -> None:
    username = st.session_state.get("logged_in_user")
    if not username:
        return

    data = load_user_store()
    user = data["users"].get(username)
    if not user:
        return

    user["next_chat_id"] = st.session_state.get("next_chat_id", 1)
    user["chat_sessions"] = [dict(chat) for chat in st.session_state.get("chat_sessions", [])]
    save_user_store(data)


def load_user_chats(username: str) -> None:
    data = load_user_store()
    user = data["users"].get(username, {})
    chat_data = user_chat_defaults()
    chat_sessions = user.get("chat_sessions") or chat_data["chat_sessions"]
    next_chat_id = user.get("next_chat_id") or (max((chat.get("id", 0) for chat in chat_sessions), default=0) + 1)

    st.session_state.next_chat_id = next_chat_id
    st.session_state.chat_sessions = chat_sessions
    latest_chat = st.session_state.chat_sessions[0]
    st.session_state.current_chat_id = latest_chat["id"]
    st.session_state.messages = [dict(message) for message in latest_chat["messages"]]


def login_user(username: str, password: str) -> Optional[str]:
    if not username or not password:
        return "Please enter username and password."

    data = load_user_store()
    user = data["users"].get(username)
    if not user or not verify_password(password, user.get("salt", ""), user.get("password_hash", "")):
        return "Invalid username or password."

    st.session_state.logged_in_user = username
    load_user_chats(username)
    return None


def register_user(username: str, password: str, confirm_password: str) -> Optional[str]:
    data = load_user_store()
    username = username.strip()
    validation_error = validate_registration(username, password, confirm_password, data["users"])
    if validation_error:
        return validation_error

    password_data = hash_password(password)
    chat_data = user_chat_defaults()
    data["users"][username] = {
        "salt": password_data["salt"],
        "password_hash": password_data["password_hash"],
        "next_chat_id": chat_data["next_chat_id"],
        "chat_sessions": chat_data["chat_sessions"],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    save_user_store(data)
    return None


def logout_user() -> None:
    save_current_user_chats()
    for key in ["logged_in_user", "next_chat_id", "chat_sessions", "current_chat_id", "messages"]:
        st.session_state.pop(key, None)


def build_chat_title(messages: List[Dict]) -> str:
    for message in messages:
        if message["role"] == "user":
            title = message["content"].strip()
            return title[:40] + "..." if len(title) > 40 else title
    return "New chat"


def create_chat_session(messages: Optional[List[Dict]] = None) -> Dict:
    session_messages = messages or [{"role": "assistant", "content": default_welcome_message()}]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    chat_id = st.session_state.next_chat_id
    st.session_state.next_chat_id += 1
    return {
        "id": chat_id,
        "title": build_chat_title(session_messages),
        "timestamp": timestamp,
        "messages": [dict(message) for message in session_messages],
    }


def sync_active_chat_session() -> None:
    active_chat_id = st.session_state.current_chat_id
    for chat in st.session_state.chat_sessions:
        if chat["id"] == active_chat_id:
            chat["messages"] = [dict(message) for message in st.session_state.messages]
            chat["title"] = build_chat_title(chat["messages"])
            chat["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            break
    save_current_user_chats()


def start_new_chat() -> None:
    new_chat = create_chat_session()
    st.session_state.chat_sessions.insert(0, new_chat)
    st.session_state.current_chat_id = new_chat["id"]
    st.session_state.messages = [dict(message) for message in new_chat["messages"]]
    save_current_user_chats()


def load_chat(chat_id: int) -> None:
    for chat in st.session_state.chat_sessions:
        if chat["id"] == chat_id:
            st.session_state.current_chat_id = chat_id
            st.session_state.messages = [dict(message) for message in chat["messages"]]
            break


def clear_chat_history() -> None:
    st.session_state.chat_sessions = []
    start_new_chat()
    save_current_user_chats()


def initialize_session() -> None:
    if "logged_in_user" not in st.session_state:
        return
    if "chat_sessions" not in st.session_state:
        load_user_chats(st.session_state.logged_in_user)
        return
    if "next_chat_id" not in st.session_state:
        st.session_state.next_chat_id = 1
    if not st.session_state.chat_sessions:
        first_chat = create_chat_session()
        st.session_state.chat_sessions = [first_chat]
        st.session_state.current_chat_id = first_chat["id"]
        st.session_state.messages = [dict(message) for message in first_chat["messages"]]
    elif "messages" not in st.session_state or "current_chat_id" not in st.session_state:
        latest_chat = st.session_state.chat_sessions[0]
        st.session_state.current_chat_id = latest_chat["id"]
        st.session_state.messages = [dict(message) for message in latest_chat["messages"]]


def auth_ui() -> bool:
    if st.session_state.get("logged_in_user"):
        return True

    st.title("MyCar Advisor Malaysia")
    st.subheader("Login or Register")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            error = login_user(username.strip(), password)
            if error:
                st.error(error)
            else:
                st.success("Login successful.")
                st.rerun()

    with register_tab:
        with st.form("register_form"):
            username = st.text_input("Username", key="register_username")
            password = st.text_input("Password", type="password", key="register_password")
            confirm_password = st.text_input("Confirm password", type="password", key="register_confirm_password")
            submitted = st.form_submit_button("Register", use_container_width=True)

        if submitted:
            error = register_user(username, password, confirm_password)
            if error:
                st.error(error)
            else:
                st.success("Account registered. You can login now.")

    return False


def sidebar_ui() -> None:
    st.sidebar.title("MyCar Advisor Malaysia")
    st.sidebar.caption("FYP Streamlit chatbot for Malaysian car owners")
    st.sidebar.caption(f"Logged in as **{st.session_state.logged_in_user}**")
    if st.sidebar.button("Logout", use_container_width=True):
        logout_user()
        st.rerun()

    st.sidebar.subheader("Chat history")
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("New chat", use_container_width=True):
            start_new_chat()
            st.rerun()
    with col2:
        if st.button("Clear history", use_container_width=True):
            clear_chat_history()
            st.rerun()

    for chat in st.session_state.chat_sessions:
        button_label = f"{chat['title']}\n{chat['timestamp']}"
        button_type = "primary" if chat["id"] == st.session_state.current_chat_id else "secondary"
        chat_key = f"chat_{st.session_state.logged_in_user}_{chat['id']}"
        if st.sidebar.button(button_label, key=chat_key, use_container_width=True, type=button_type):
            load_chat(chat["id"])
            st.rerun()

    max_budget = st.sidebar.slider("Maximum budget (RM)", 40000, 150000, 90000, 5000)
    seats_needed = st.sidebar.selectbox("Minimum seats", [4, 5, 7], index=1)
    car_type = st.sidebar.selectbox("Preferred type", ["Any", "Hatchback", "Sedan", "SUV", "MPV"])

    st.sidebar.subheader("Quick recommendations")
    results = filter_cars(max_budget, seats_needed, car_type)
    if results:
        for car in results[:3]:
            st.sidebar.markdown(
                f"**{car['name']}**  \n{format_currency(car['price_rm'])} | {car['seats']} seats | {car['type']}"
            )
    else:
        st.sidebar.info("No cars match the current filters.")

    st.sidebar.subheader("Ollama AI")
    st.sidebar.checkbox(
        "Use Ollama responses",
        value=True,
        key="use_ollama",
        help="Requires Ollama to be installed, running locally, and the selected model to be pulled.",
    )
    st.sidebar.text_input(
        "Ollama model",
        value=OLLAMA_DEFAULT_MODEL,
        key="ollama_model",
        help="Example: llama3.1, llama3.2, mistral, gemma2",
    )
    if st.session_state.use_ollama:
        st.sidebar.caption("Start Ollama locally before chatting: `ollama serve` and `ollama pull <model>`.")

    st.sidebar.subheader("Suggested prompts")
    prompt_examples = [
        "Hello",
        "Tell me about Perodua Myvi 1.5 AV",
        "Why should I choose Honda City 1.5 RS e:HEV?",
        "Compare Proton X50 1.5 TGDi Flagship vs Toyota Corolla Cross 1.8V",
        "Recommend a car for family use",
        "Suggest a 7-seater car",
        "Maintenance advice for Proton Saga 1.3 Premium S",
    ]
    for example in prompt_examples:
        st.sidebar.code(example)


def main_ui() -> None:
    st.title("MyCar Advisor Malaysia")
    st.write(
        "A Streamlit chatbot for Malaysian car owners. This demo is designed for public sharing and covers greetings, car information, why-this-car explanations, car comparison, driving usage recommendations, seat-based recommendations, and maintenance advice."
    )

    st.subheader("Chatbot")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input("Ask about Malaysian cars...")
    if user_prompt:
        st.session_state.messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        response = get_chatbot_response(
            user_prompt,
            use_ollama=st.session_state.get("use_ollama", False),
            model_name=st.session_state.get("ollama_model", OLLAMA_DEFAULT_MODEL),
        )
        st.session_state.messages.append({"role": "assistant", "content": response})
        sync_active_chat_session()
        with st.chat_message("assistant"):
            st.markdown(response)


def main() -> None:
    if not auth_ui():
        return
    initialize_session()
    sidebar_ui()
    main_ui()


if __name__ == "__main__":
    main()
