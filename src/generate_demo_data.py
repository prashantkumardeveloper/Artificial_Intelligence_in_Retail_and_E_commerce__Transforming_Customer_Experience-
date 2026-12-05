"""Synthetic retail dataset generator and SQLite database seeder.

Generates clearly labelled synthetic demonstration data aligned with the
feature-construction protocol described in Prajapati et al. (2024), Section IV-A.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import APP_CONFIG
from src.database import get_connection, init_db

CATALOG_SEED = [
    # Electronics (8)
    ("PRD-101", "AeroSound ANC Wireless Headphones", "Electronics", "SonicPulse", 5999.0, 2299.0, 4.7, 428, 34, 0, "wireless bluetooth headphones anc noise-cancelling audio", "Over-ear active noise-cancelling headphones with 40h battery life and USB-C fast charging.", 6150.0),
    ("PRD-102", "Apex Chrono Pro Smartwatch", "Electronics", "ApexTech", 8499.0, 3800.0, 4.6, 312, 18, 0, "smartwatch fitness tracker amoled waterproof gps", "AMOLED fitness smartwatch with SpO2 sensor, GPS tracking, and 7-day battery.", 8799.0),
    ("PRD-103", "Lumina 4K UltraSharp Webcam", "Electronics", "OptiView", 3499.0, 1450.0, 4.4, 189, 42, 0, "webcam 4k streaming office microphone usb", "4K UHD desktop webcam with dual noise-reducing microphones and auto light correction.", 3599.0),
    ("PRD-104", "VoltCore 20000mAh PD Power Bank", "Electronics", "VoltCore", 2199.0, 920.0, 4.5, 514, 65, 0, "power bank fast charging usb-c portable battery", "65W USB-C Power Delivery portable charger compatible with laptops and smartphones.", 2299.0),
    ("PRD-105", "KeyStrike Mechanical RGB Keyboard", "Electronics", "KeyStrike", 4299.0, 1750.0, 4.8, 276, 9, 0, "mechanical keyboard gaming wireless rgb tactile", "Hot-swappable wireless mechanical keyboard with tactile switches and aluminum frame.", 4499.0),
    ("PRD-106", "SwiftGlide Ergonomic Vertical Mouse", "Electronics", "ErgoCraft", 1899.0, 760.0, 4.3, 164, 51, 0, "mouse wireless ergonomic vertical office", "6-button wireless ergonomic mouse designed to reduce wrist strain during long work sessions.", 1999.0),
    ("PRD-107", "CineBeam Pocket LED Projector", "Electronics", "LumeCast", 14999.0, 7200.0, 4.2, 97, 7, 0, "projector portable hd home theater wifi", "Compact Wi-Fi mini projector with 1080p support, auto keystone, and built-in speakers.", 15499.0),
    ("PRD-108", "ThunderDock USB-C 9-in-1 Hub", "Electronics", "ApexTech", 2799.0, 1100.0, 4.5, 221, 39, 0, "usb-c hub hdmi ethernet adapter laptop", "Multi-port aluminum hub with 4K HDMI, Gigabit Ethernet, SD reader, and 100W PD.", 2899.0),
    # Fashion (7)
    ("PRD-201", "UrbanStride Breathable Running Sneakers", "Fashion", "StrideLab", 3799.0, 1480.0, 4.6, 388, 29, 0, "running shoes sneakers breathable lightweight sports", "Lightweight mesh running shoes with responsive EVA cushioning and high-grip outsole.", 3999.0),
    ("PRD-202", "NordicWeave Merino Crewneck Sweater", "Fashion", "NordicWeave", 2999.0, 1150.0, 4.5, 142, 22, 0, "sweater wool winter knitwear casual", "Soft temperature-regulating merino wool blend sweater for office and casual wear.", 3199.0),
    ("PRD-203", "MetroPack Water-Resistant Laptop Backpack", "Fashion", "UrbanVault", 2499.0, 960.0, 4.7, 463, 44, 0, "backpack laptop waterproof travel commuter", "16-inch padded laptop backpack with anti-theft pocket and water-resistant nylon shell.", 2599.0),
    ("PRD-204", "ClassicFit Stretch Chino Trousers", "Fashion", "VerveWear", 1799.0, 680.0, 4.3, 215, 58, 0, "trousers chinos cotton formal casual", "Tailored stretch cotton twill chinos offering all-day comfort and wrinkle resistance.", 1899.0),
    ("PRD-205", "Solstice Polarized Aviator Sunglasses", "Fashion", "Solstice", 1499.0, 520.0, 4.4, 179, 31, 0, "sunglasses polarized uv protection eyewear", "UV400 polarized sunglasses with lightweight stainless steel frame and hard case.", 1599.0),
    ("PRD-206", "CloudStep Memory Foam Walking Loafers", "Fashion", "StrideLab", 2299.0, 890.0, 4.2, 134, 47, 0, "loafers walking shoes comfort slip-on", "Slip-on everyday loafers featuring contoured memory foam insoles.", 2399.0),
    ("PRD-207", "MonsoonShield Packable Rain Jacket", "Fashion", "TrailPeak", 3199.0, 1290.0, 4.6, 198, 12, 0, "jacket waterproof windbreaker outdoor rain", "Seam-sealed breathable rain shell that packs into its own chest pocket.", 3399.0),
    # Home & Kitchen (7)
    ("PRD-301", "BrewMaster Espresso & Pour-Over Maker", "Home & Kitchen", "KettlerHome", 7499.0, 3400.0, 4.7, 254, 16, 0, "coffee maker espresso kitchen appliance", "15-bar compact espresso machine with steam wand and stainless steel portafilter.", 7799.0),
    ("PRD-302", "CrispAir 5L Digital Air Fryer", "Home & Kitchen", "KettlerHome", 5499.0, 2400.0, 4.6, 392, 24, 0, "air fryer digital kitchen oil-free cooking", "1500W digital air fryer with 8 preset cooking modes and dishwasher-safe basket.", 5699.0),
    ("PRD-303", "PureMist HEPA-13 Room Air Purifier", "Home & Kitchen", "BreatheWell", 8999.0, 4100.0, 4.8, 305, 19, 1, "air purifier hepa essential clean air", "True HEPA-13 air purifier capturing 99.97% of allergens, dust, and PM2.5 particles.", 9299.0),
    ("PRD-304", "HydroFlask Insulated Stainless Steel Bottle", "Home & Kitchen", "HydroSteel", 899.0, 320.0, 4.7, 620, 82, 1, "water bottle stainless steel insulated essential", "1L double-wall vacuum insulated stainless steel flask keeping drinks cold for 24 hours.", 949.0),
    ("PRD-305", "ChefForge 3-Piece Ceramic Nonstick Skillet Set", "Home & Kitchen", "ChefForge", 3299.0, 1350.0, 4.4, 178, 33, 0, "cookware pan skillet ceramic induction", "PFOA-free ceramic nonstick frying pans compatible with induction and gas stoves.", 3499.0),
    ("PRD-306", "LumaDesk LED Smart Study Lamp", "Home & Kitchen", "LumeCast", 1599.0, 610.0, 4.5, 244, 48, 0, "desk lamp led dimmable eye-care study", "Stepless dimming LED desk lamp with 5 color temperatures and wireless charging base.", 1699.0),
    ("PRD-307", "VelvetDream Bamboo Cooling Bedsheet Set", "Home & Kitchen", "RestWell", 2699.0, 1050.0, 4.6, 211, 27, 0, "bedsheet bamboo bedding queen cooling", "300-thread-count organic bamboo viscose queen sheet set with deep pockets.", 2799.0),
    # Health & Wellness (6)
    ("PRD-401", "VitalCheck Digital Blood Pressure Monitor", "Health & Wellness", "MediCare", 2499.0, 1020.0, 4.7, 340, 28, 1, "blood pressure monitor medical essential health", "Clinically validated upper-arm automatic BP monitor with irregular heartbeat alert.", 2599.0),
    ("PRD-402", "OxySense Pulse Oximeter & Thermometer Kit", "Health & Wellness", "MediCare", 1299.0, 490.0, 4.6, 412, 54, 1, "oximeter thermometer healthcare essential medical", "Dual health diagnostic kit featuring OLED fingertip oximeter and infrared thermometer.", 1349.0),
    ("PRD-403", "VitaBoost Daily Multivitamin & Omega-3 Pack", "Health & Wellness", "NutriCore", 999.0, 350.0, 4.5, 287, 73, 1, "vitamins supplements immunity wellness essential", "90-day supply of essential daily multivitamins, vitamin D3, and purified omega-3.", 1049.0),
    ("PRD-404", "DeepRelief Percussion Massage Gun", "Health & Wellness", "FlexRecover", 4499.0, 1850.0, 4.6, 231, 15, 0, "massage gun muscle recovery wellness therapy", "Quiet brushless deep-tissue percussive massager with 6 interchangeable heads.", 4699.0),
    ("PRD-405", "AeroHumid Ultrasonic Cool Mist Humidifier", "Health & Wellness", "BreatheWell", 2199.0, 880.0, 4.4, 166, 37, 1, "humidifier wellness essential respiratory", "3.5L whisper-quiet ultrasonic humidifier with automatic shutoff and essential oil tray.", 2299.0),
    ("PRD-406", "OrthoAlign Ergonomic Lumbar Support Cushion", "Health & Wellness", "ErgoCraft", 1399.0, 520.0, 4.5, 294, 46, 0, "lumbar pillow ergonomic posture back support", "High-density memory foam lumbar cushion for office chairs and car seats.", 1499.0),
    # Beauty & Personal Care (6)
    ("PRD-501", "DermaGlow Vitamin C + Hyaluronic Serum", "Beauty & Personal Care", "DermaGlow", 849.0, 290.0, 4.6, 512, 61, 0, "skincare serum vitamin c hyaluronic face", "Dermatologist-tested 15% Vitamin C brightening serum with plant-derived hyaluronic acid.", 899.0),
    ("PRD-502", "SilkWave Ionic Ceramic Hair Dryer", "Beauty & Personal Care", "SilkWave", 2899.0, 1180.0, 4.5, 194, 26, 0, "hair dryer ionic ceramic styling", "1800W salon-grade ionic hair dryer minimizing frizz and heat damage.", 2999.0),
    ("PRD-503", "SonicClean Waterproof Facial Cleansing Brush", "Beauty & Personal Care", "DermaGlow", 1699.0, 640.0, 4.3, 148, 38, 0, "facial brush skincare cleanser silicone", "Food-grade silicone sonic facial cleanser with 5 intensity levels.", 1799.0),
    ("PRD-504", "TrimPro Titanium Beard & Hair Grooming Kit", "Beauty & Personal Care", "GroomTech", 2199.0, 870.0, 4.7, 367, 21, 0, "trimmer grooming beard waterproof", "Self-sharpening titanium blade trimmer with 90-minute cordless runtime.", 2299.0),
    ("PRD-505", "HydraBarrier SPF 50 Mineral Sunscreen", "Beauty & Personal Care", "DermaGlow", 699.0, 240.0, 4.6, 439, 77, 1, "sunscreen spf50 skincare essential", "Broad-spectrum lightweight zinc oxide sunscreen leaving zero white cast.", 749.0),
    ("PRD-506", "AromaZen Botanical Soy Candle & Diffuser Set", "Beauty & Personal Care", "RestWell", 1199.0, 440.0, 4.4, 152, 41, 0, "aromatherapy candle lavender home spa", "Hand-poured lavender and eucalyptus soy candle paired with reed diffuser.", 1299.0),
    # Sports & Fitness (6)
    ("PRD-601", "ZenGrip Pro Natural Rubber Yoga Mat", "Sports & Fitness", "FlexRecover", 1999.0, 760.0, 4.8, 334, 43, 0, "yoga mat non-slip fitness exercise", "6mm high-density eco-rubber yoga mat with alignment markings and carry strap.", 2099.0),
    ("PRD-602", "IronFlex Adjustable Dumbbell Pair (24kg)", "Sports & Fitness", "IronFlex", 6999.0, 3100.0, 4.7, 208, 8, 0, "dumbbells weights home gym strength", "Space-saving dial-adjustable dumbbells ranging from 2.5kg to 24kg per hand.", 7299.0),
    ("PRD-603", "PulseBand Resistance Loop & Pull-Up Set", "Sports & Fitness", "FlexRecover", 1199.0, 430.0, 4.5, 276, 64, 0, "resistance bands workout fitness strength", "5-level natural latex resistance band set with door anchor and carry pouch.", 1249.0),
    ("PRD-604", "AeroCycle Smart Speed Jump Rope", "Sports & Fitness", "StrideLab", 899.0, 310.0, 4.4, 185, 57, 0, "jump rope cardio fitness counter", "Weighted bearing jump rope with built-in digital calorie and jump counter.", 949.0),
    ("PRD-605", "TrailBlaze Hydration Running Belt", "Sports & Fitness", "TrailPeak", 1099.0, 390.0, 4.3, 141, 36, 0, "running belt hydration outdoor marathon", "Bounce-free reflective running waist pack with dual 250ml soft flasks.", 1149.0),
    ("PRD-606", "ProSpin Carbon Pickleball Paddle Set", "Sports & Fitness", "StrideLab", 3499.0, 1420.0, 4.6, 118, 19, 0, "pickleball paddle sports carbon outdoor", "Raw T700 carbon fiber pickleball set with 2 paddles, 4 balls, and sling bag.", 3699.0),
]

FIRST_NAMES = [
    "Aarav", "Ananya", "Vivaan", "Diya", "Aditya", "Ishita", "Rohan", "Kavya",
    "Arjun", "Meera", "Kabir", "Sneha", "Siddharth", "Pooja", "Vikram", "Neha",
    "Karan", "Riya", "Nikhil", "Tanvi", "Harsh", "Shreya", "Pranav", "Nandini",
    "Manish", "Sakshi", "Dev", "Aishwarya", "Gaurav", "Kritika",
]
LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Gupta", "Singh", "Kumar", "Mehta", "Nair",
    "Reddy", "Joshi", "Malhotra", "Kapoor", "Iyer", "Desai", "Chopra", "Bansal",
]
CITIES = ["Chandigarh", "Bengaluru", "Mumbai", "New Delhi", "Hyderabad", "Pune", "Chennai", "Kolkata", "Jaipur", "Ahmedabad"]
TIERS = ["Bronze", "Silver", "Gold", "Platinum"]
TIER_WEIGHTS = [0.35, 0.30, 0.23, 0.12]
PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery"]
DEVICES = ["Mobile App", "Desktop Web", "Mobile Web"]
ORDER_STATUSES = ["Delivered", "Shipped", "Out for Delivery", "Processing", "Cancelled"]
STATUS_WEIGHTS = [0.56, 0.18, 0.10, 0.11, 0.05]
CARRIERS = ["BlueDart Express", "Delhivery", "DTDC Priority", "Ecom Express"]


def generate_all_datasets(seed: int = 42, export_csv: bool = True) -> dict[str, pd.DataFrame]:
    """Generate deterministic synthetic datasets for products, customers, orders, transactions, interactions, and ML."""
    rng = np.random.default_rng(seed)
    ref_date = datetime(2026, 11, 30)

    # 1. Products
    prod_rows = []
    for pid, name, cat, brand, base_p, cost_p, rating, rev_cnt, stock, essential, tags, desc, comp_p in CATALOG_SEED:
        units_30d = int(rng.integers(18, 160))
        prod_rows.append(
            {
                "product_id": pid,
                "name": name,
                "category": cat,
                "brand": brand,
                "base_price": base_p,
                "current_price": base_p,
                "cost_price": cost_p,
                "rating": rating,
                "reviews_count": rev_cnt,
                "stock": stock,
                "is_essential": essential,
                "tags": tags,
                "description": desc,
                "units_sold_30d": units_30d,
                "competitor_price": comp_p,
            }
        )
    products_df = pd.DataFrame(prod_rows)
    categories = sorted(products_df["category"].unique().tolist())

    # 2. Customers (250)
    cust_rows = []
    for i in range(1, 251):
        cid = f"CUST-{1000 + i}"
        fname = FIRST_NAMES[(i * 7 + int(rng.integers(0, 5))) % len(FIRST_NAMES)]
        lname = LAST_NAMES[(i * 3 + int(rng.integers(0, 4))) % len(LAST_NAMES)]
        full_name = f"{fname} {lname}"
        tier = str(rng.choice(TIERS, p=TIER_WEIGHTS))
        pref_cat = str(rng.choice(categories))
        tier_budget_base = {"Bronze": 3500, "Silver": 6000, "Gold": 10000, "Platinum": 18000}[tier]
        budget = float(round(tier_budget_base * rng.uniform(0.7, 1.35), -2))
        signup_days_ago = int(rng.integers(30, 540))
        cust_rows.append(
            {
                "customer_id": cid,
                "name": full_name,
                "email": f"{fname.lower()}.{lname.lower()}{i}@example.com",
                "loyalty_tier": tier,
                "preferred_category": pref_cat,
                "budget": budget,
                "city": str(rng.choice(CITIES)),
                "signup_date": (ref_date - timedelta(days=signup_days_ago)).strftime("%Y-%m-%d"),
                "total_orders": 0,
                "lifetime_spend": 0.0,
            }
        )
    customers_df = pd.DataFrame(cust_rows)

    # 3. Orders (150) & Transactions (800 across 12 months)
    order_rows = []
    tx_rows = []

    for i in range(1, 151):
        oid = f"ORD-{1000 + i}"
        cust = customers_df.iloc[int(rng.integers(0, len(customers_df)))]
        # Bias toward preferred category 60% of the time
        if rng.random() < 0.60:
            pool = products_df[products_df["category"] == cust["preferred_category"]]
        else:
            pool = products_df
        prod = pool.iloc[int(rng.integers(0, len(pool)))]
        qty = int(rng.integers(1, 4))
        total_amt = round(float(prod["current_price"]) * qty, 2)
        status = str(rng.choice(ORDER_STATUSES, p=STATUS_WEIGHTS))
        days_ago = int(rng.integers(0, 45)) if status != "Delivered" else int(rng.integers(5, 180))
        o_date = ref_date - timedelta(days=days_ago)
        est_deliv = o_date + timedelta(days=int(rng.integers(3, 8)))
        pay = str(rng.choice(PAYMENT_METHODS, p=[0.42, 0.24, 0.16, 0.10, 0.08]))
        order_rows.append(
            {
                "order_id": oid,
                "customer_id": cust["customer_id"],
                "customer_name": cust["name"],
                "product_id": prod["product_id"],
                "product_name": prod["name"],
                "category": prod["category"],
                "quantity": qty,
                "total_amount": total_amt,
                "status": status,
                "tracking_number": f"TRK{900000 + i * 37}",
                "carrier": str(rng.choice(CARRIERS)),
                "order_date": o_date.strftime("%Y-%m-%d"),
                "estimated_delivery": est_deliv.strftime("%Y-%m-%d"),
                "payment_method": pay,
            }
        )
        tx_rows.append(
            {
                "transaction_id": f"TXN-{5000 + i}",
                "order_id": oid,
                "customer_id": cust["customer_id"],
                "product_id": prod["product_id"],
                "category": prod["category"],
                "quantity": qty,
                "unit_price": float(prod["current_price"]),
                "total_amount": total_amt,
                "payment_method": pay,
                "device_type": str(rng.choice(DEVICES, p=[0.52, 0.30, 0.18])),
                "transaction_date": o_date.strftime("%Y-%m-%d"),
            }
        )

    # Additional 650 historical transactions across the last 365 days for rich analytics
    for j in range(151, 801):
        cust = customers_df.iloc[int(rng.integers(0, len(customers_df)))]
        if rng.random() < 0.65:
            pool = products_df[products_df["category"] == cust["preferred_category"]]
        else:
            pool = products_df
        prod = pool.iloc[int(rng.integers(0, len(pool)))]
        qty = int(rng.integers(1, 4))
        unit_p = round(float(prod["base_price"]) * float(rng.uniform(0.90, 1.12)), 2)
        total_amt = round(unit_p * qty, 2)
        days_ago = int(rng.integers(0, 365))
        t_date = ref_date - timedelta(days=days_ago)
        tx_rows.append(
            {
                "transaction_id": f"TXN-{5000 + j}",
                "order_id": f"ORD-HIST-{j:04d}",
                "customer_id": cust["customer_id"],
                "product_id": prod["product_id"],
                "category": prod["category"],
                "quantity": qty,
                "unit_price": unit_p,
                "total_amount": total_amt,
                "payment_method": str(rng.choice(PAYMENT_METHODS, p=[0.42, 0.24, 0.16, 0.10, 0.08])),
                "device_type": str(rng.choice(DEVICES, p=[0.52, 0.30, 0.18])),
                "transaction_date": t_date.strftime("%Y-%m-%d"),
            }
        )

    orders_df = pd.DataFrame(order_rows)
    transactions_df = pd.DataFrame(tx_rows)

    # Aggregate order counts & lifetime spend back onto customers_df
    cust_agg = (
        transactions_df.groupby("customer_id")
        .agg(total_orders=("transaction_id", "count"), lifetime_spend=("total_amount", "sum"))
        .reset_index()
    )
    customers_df = customers_df.drop(columns=["total_orders", "lifetime_spend"]).merge(
        cust_agg, on="customer_id", how="left"
    )
    customers_df["total_orders"] = customers_df["total_orders"].fillna(0).astype(int)
    customers_df["lifetime_spend"] = customers_df["lifetime_spend"].fillna(0.0).round(2)

    # 4. Behavioral Interactions (1500) for Collaborative Filtering
    events = ["view", "click", "cart", "purchase"]
    event_weights = [0.42, 0.28, 0.16, 0.14]
    inter_rows = []
    for k in range(1, 1501):
        cust = customers_df.iloc[int(rng.integers(0, len(customers_df)))]
        if rng.random() < 0.68:
            pool = products_df[products_df["category"] == cust["preferred_category"]]
        else:
            pool = products_df
        prod = pool.iloc[int(rng.integers(0, len(pool)))]
        ev = str(rng.choice(events, p=event_weights))
        rating_given = round(float(np.clip(prod["rating"] + rng.normal(0, 0.35), 2.5, 5.0)), 1) if ev == "purchase" else None
        ts = (ref_date - timedelta(days=int(rng.integers(0, 180)), hours=int(rng.integers(0, 24)))).strftime("%Y-%m-%d %H:%M:%S")
        inter_rows.append(
            {
                "interaction_id": f"INT-{10000 + k}",
                "customer_id": cust["customer_id"],
                "product_id": prod["product_id"],
                "event_type": ev,
                "rating_given": rating_given,
                "timestamp": ts,
            }
        )
    interactions_df = pd.DataFrame(inter_rows)

    # 5. Synthetic ML Dataset (3200 samples) for Customer Purchase Intent Prediction
    n_ml = 3200
    pages_viewed = rng.integers(1, 22, size=n_ml)
    time_on_site_min = np.round(np.clip(pages_viewed * rng.uniform(0.6, 1.8, size=n_ml) + rng.normal(1.5, 2.0, size=n_ml), 0.5, 45.0), 2)
    cart_additions = rng.poisson(lam=np.clip(pages_viewed / 5.5, 0.3, 4.0), size=n_ml)
    previous_purchases = rng.integers(0, 18, size=n_ml)
    avg_order_value = np.round(rng.uniform(600, 12000, size=n_ml), 2)
    discount_offered_pct = rng.choice([0, 5, 10, 15, 20, 25, 30], size=n_ml, p=[0.20, 0.15, 0.25, 0.18, 0.12, 0.06, 0.04])
    loyalty_score = rng.choice([1, 2, 3, 4], size=n_ml, p=[0.35, 0.30, 0.23, 0.12])
    email_click_rate = np.round(np.clip(rng.beta(2.2, 3.5, size=n_ml), 0.0, 1.0), 3)
    chatbot_engaged = rng.binomial(1, p=0.32, size=n_ml)
    price_sensitivity = np.round(rng.uniform(0.1, 1.0, size=n_ml), 3)
    days_since_last_visit = rng.integers(0, 90, size=n_ml)

    # Ground-truth latent purchase propensity combining linear + non-linear + interaction effects
    logit = (
        -4.85
        + 0.14 * pages_viewed
        + 0.05 * time_on_site_min
        + 0.68 * np.minimum(cart_additions, 4)
        + 0.10 * previous_purchases
        + 0.045 * discount_offered_pct * price_sensitivity
        + 0.35 * loyalty_score
        + 1.35 * email_click_rate
        + 0.55 * chatbot_engaged
        - 0.028 * days_since_last_visit
        + 0.85 * ((cart_additions >= 1) & (discount_offered_pct >= 10)).astype(float)
        - 0.65 * ((pages_viewed < 5) & (cart_additions == 0)).astype(float)
        + 0.50 * np.sin(pages_viewed / 3.0)
        + rng.normal(0.0, 0.55, size=n_ml)
    )
    prob = 1.0 / (1.0 + np.exp(-logit))
    purchased = rng.binomial(1, prob).astype(int)

    ml_df = pd.DataFrame(
        {
            "pages_viewed": pages_viewed,
            "time_on_site_min": time_on_site_min,
            "cart_additions": cart_additions,
            "previous_purchases": previous_purchases,
            "avg_order_value": avg_order_value,
            "discount_offered_pct": discount_offered_pct,
            "loyalty_score": loyalty_score,
            "email_click_rate": email_click_rate,
            "chatbot_engaged": chatbot_engaged,
            "price_sensitivity": price_sensitivity,
            "days_since_last_visit": days_since_last_visit,
            "purchased": purchased,
        }
    )

    datasets = {
        "products": products_df,
        "customers": customers_df,
        "orders": orders_df,
        "transactions": transactions_df,
        "interactions": interactions_df,
        "synthetic_model_data": ml_df,
    }

    if export_csv:
        APP_CONFIG.data_dir.mkdir(parents=True, exist_ok=True)
        for name, df in datasets.items():
            df.to_csv(APP_CONFIG.data_dir / f"{name}.csv", index=False)

    return datasets


def seed_database(db_path: Path | str | None = None, seed: int | None = None) -> dict[str, int]:
    """Generate synthetic datasets and populate SQLite tables atomically."""
    used_seed = APP_CONFIG.ml_random_seed if seed is None else seed
    resolved_db = Path(db_path) if db_path is not None else APP_CONFIG.database_path
    init_db(db_path=resolved_db, auto_seed=False)

    datasets = generate_all_datasets(seed=used_seed, export_csv=True)
    with get_connection(resolved_db) as conn:
        for tbl in ("interactions", "transactions", "orders", "customers", "products"):
            conn.execute(f"DELETE FROM {tbl}")

        for tbl in ("products", "customers", "orders", "transactions", "interactions"):
            datasets[tbl].to_sql(tbl, conn, if_exists="append", index=False)

        # Seed two starter support tickets so the ticket queue shows realistic structure
        existing_tickets = conn.execute("SELECT COUNT(*) FROM support_tickets").fetchone()[0]
        if existing_tickets == 0:
            conn.execute(
                """
                INSERT INTO support_tickets (
                    ticket_id, customer_name, customer_email, order_id,
                    issue_category, priority, subject, description, status, created_at
                ) VALUES
                ('TKT-1001', 'Aarav Sharma', 'aarav.sharma1@example.com', 'ORD-1002',
                 'Delivery Delay', 'Medium', 'Courier transit update requested',
                 'Customer requested live carrier scan update for order ORD-1002.', 'In Progress', '2026-11-28 10:15:00'),
                ('TKT-1002', 'Ananya Verma', 'ananya.verma2@example.com', 'ORD-1014',
                 'Return & Refund', 'Low', 'Size exchange inquiry',
                 'Inquired about 30-day exchange window for footwear order.', 'Resolved', '2026-11-25 14:40:00')
                """
            )

    return {name: len(df) for name, df in datasets.items()}


if __name__ == "__main__":
    counts = seed_database()
    print("Synthetic retail database seeded successfully:")
    for key, count in counts.items():
        print(f"  - {key}: {count} rows")
