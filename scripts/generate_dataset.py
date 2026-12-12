"""Generate 110 synthetic Hinglish reviews for ZariBazaar Case Study 63 (Variant C)."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(63)

ARTISAN_PRODUCTS = {
    "Blue Pottery": ["Blue Pottery Vase", "Ceramic Coaster Set", "Painted Serving Bowl", "Jaipur Tea Mug"],
    "Block Print Textiles": ["Sanganeri Bedsheet", "Bagru Cotton Kurta", "Handblock Dupatta", "Printed Table Cover"],
    "Zari Embroidery": ["Zari Bridal Clutch", "Embroidered Cushion Cover", "Gota Patti Stole", "Zardozi Wall Hanging"],
    "Wooden Handicrafts": ["Carved Jewellery Box", "Sheesham Spice Rack", "Wooden Elephant Decor", "Handcarved Tray"],
    "Brass & Metalwork": ["Engraved Brass Diya", "Antique Urli Bowl", "Meenakari Puja Thali", "Brass Lamp"],
}

TEMPLATES = [
    # Blue Pottery -> heavy Product Damage
    ("Blue Pottery", "Product Damage", 1, "Maine {product} order kiya tha, par box kholte hi corner toot kar aaya."),
    ("Blue Pottery", "Product Damage", 2, "{product} bahut sundar tha design mein, lekin side mein crack hai."),
    ("Blue Pottery", "Product Damage", 1, "Received damaged {product}, packing bilkul weak thi."),
    ("Blue Pottery", "Product Damage", 2, "Ek piece chipped nikla {product} set mein, very disappointed."),
    ("Blue Pottery", "Colour Mismatch", 3, "{product} ka blue shade photo se kaafi light aaya hai."),
    ("Blue Pottery", "Delivery Delay", 3, "Delivery 5 din late hui {product} ki, packaging ok thi."),
    ("Blue Pottery", "Positive Feedback", 5, "Bahut hi khoobsurat {product} hai, Jaipur craft ekdum authentic laga!"),

    # Block Print Textiles -> heavy Material Quality & Colour Mismatch
    ("Block Print Textiles", "Material Quality", 2, "{product} ka kapda bahut patla aur low quality hai, price ke hisaab se worth nahi."),
    ("Block Print Textiles", "Material Quality", 1, "Pehli wash mein hi {product} ka rang nikal gaya, fabric quality poor hai."),
    ("Block Print Textiles", "Material Quality", 2, "Cotton stiff aur rough feel ho raha hai {product} mein."),
    ("Block Print Textiles", "Colour Mismatch", 2, "Photo mein bright maroon tha, par {product} dull brown shade mein aaya."),
    ("Block Print Textiles", "Colour Mismatch", 3, "{product} ka print colour website picture se match nahi karta."),
    ("Block Print Textiles", "Wrong Item", 1, "Maine indigo {product} order kiya tha, par floral green bhej diya."),
    ("Block Print Textiles", "Positive Feedback", 5, "{product} ka block print aur kapda dono awesome hain!"),

    # Zari Embroidery -> heavy Stitching & Finishing
    ("Zari Embroidery", "Stitching & Finishing", 2, "{product} par zari ka kaam loose hai, dhage nikal rahe hain."),
    ("Zari Embroidery", "Stitching & Finishing", 2, "Finishing achhi nahi hai {product} ki, side silai khul rahi hai."),
    ("Zari Embroidery", "Stitching & Finishing", 1, "Sequins aur gota work aadha ukhda hua mila {product} par."),
    ("Zari Embroidery", "Material Quality", 2, "Base fabric thoda sasta lag raha hai {product} ka."),
    ("Zari Embroidery", "Delivery Delay", 3, "Festival ke liye {product} mangwaya tha, delivery bahut late aayi."),
    ("Zari Embroidery", "Positive Feedback", 5, "Shaadi gift ke liye {product} liya tha, zari work sabko bahut pasand aaya."),

    # Wooden Handicrafts -> heavy Stitching & Finishing (craft finishing) & Product Damage
    ("Wooden Handicrafts", "Stitching & Finishing", 2, "{product} ki polish rough hai aur corners par splinters feel ho rahe hain."),
    ("Wooden Handicrafts", "Stitching & Finishing", 3, "Carving theek hai par {product} par varnish uneven laga hai."),
    ("Wooden Handicrafts", "Product Damage", 1, "{product} ka lid hinge toota hua aaya hai."),
    ("Wooden Handicrafts", "Product Damage", 2, "Deep scratch hai {product} ke top surface par."),
    ("Wooden Handicrafts", "Wrong Item", 1, "Small size bhej diya jabki maine large {product} select kiya tha."),
    ("Wooden Handicrafts", "Positive Feedback", 5, "Solid sheesham wood {product}, finishing ekdum royal hai."),

    # Brass & Metalwork -> heavy Material Quality & Colour Mismatch
    ("Brass & Metalwork", "Material Quality", 2, "{product} par kaale spots aur tarnish pehle se hain, metal quality average hai."),
    ("Brass & Metalwork", "Material Quality", 2, "{product} bahut halka lag raha hai, pure brass jaisa weight nahi hai."),
    ("Brass & Metalwork", "Colour Mismatch", 3, "Antique gold finish dikhaya tha, par {product} bahut dull brass colour ka hai."),
    ("Brass & Metalwork", "Delivery Delay", 3, "Diwali order {product} 4 din delay se mila."),
    ("Brass & Metalwork", "Positive Feedback", 5, "Bahut heavy aur classy {product} mila, puja room mein shine kar raha hai."),

    # Intentionally ambiguous / unclear reviews -> triggers Human Review (<70% confidence)
    ("Blue Pottery", "Unclear Complaint", 3, "Theek hi tha {product}, par jo expect kiya tha waisa feel nahi aaya."),
    ("Block Print Textiles", "Unclear Complaint", 3, "Samajh nahi aa raha {product} rakhun ya return karun, average experience."),
    ("Zari Embroidery", "Unclear Complaint", 3, "Okayish product hai, thoda better ho sakta tha."),
    ("Wooden Handicrafts", "Unclear Complaint", 3, "It was not what I expected for the price."),
    ("Brass & Metalwork", "Unclear Complaint", 3, "Mixed feelings hain {product} ko lekar, gift ke liye unsure hoon."),
]

SYNTHETIC_NAMES = ["Rahul Sharma", "Priya Verma", "Amitabh Joshi", "Sneha Kulkarni", "Vikram Singh", "Neha Agarwal"]


def maybe_inject_pii(text: str, idx: int) -> str:
    """Inject synthetic PII into ~20% of rows to demonstrate Stage 1 anonymisation."""
    if idx % 5 != 0:
        return text
    name = SYNTHETIC_NAMES[idx % len(SYNTHETIC_NAMES)]
    phone = f"98{76543000 + idx}"
    order_id = f"ZB-{4100 + idx}"
    variant = idx % 3
    if variant == 0:
        return f"My name is {name}, phone {phone}. {text} Order {order_id}."
    if variant == 1:
        return f"Order ID {order_id}: {text} Call me at {phone} ({name.lower().replace(' ', '.')}@example.com)."
    return f"Hi I am {name}, regarding order #{order_id} - {text}"


def main() -> None:
    out_path = Path(__file__).resolve().parent.parent / "data" / "zaribazaar_synthetic_reviews.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    start_date = date(2026, 10, 1)

    # Generate 110 reviews by sampling templates with realistic distribution
    for i in range(1, 111):
        artisan_group, expected_cat, rating, template = TEMPLATES[(i - 1) % len(TEMPLATES)]
        # Add extra damage/quality weight for realistic top-complaint skew
        if i > 75 and i % 2 == 0:
            group_priority = [
                ("Blue Pottery", "Product Damage", 1, "Courier box intact tha par andar {product} cracked nikla."),
                ("Block Print Textiles", "Material Quality", 2, "{product} ka fabric dhone ke baad shrink ho gaya aur colour fade hua."),
                ("Zari Embroidery", "Stitching & Finishing", 2, "{product} ki embroidery border se loose ho rahi hai."),
                ("Wooden Handicrafts", "Stitching & Finishing", 2, "{product} par polish rough hai aur finishing adhuri lagti hai."),
                ("Brass & Metalwork", "Material Quality", 2, "{product} par spots hain aur shine bilkul nahi hai."),
            ]
            artisan_group, expected_cat, rating, template = group_priority[i % len(group_priority)]

        product = random.choice(ARTISAN_PRODUCTS[artisan_group])
        base_text = template.format(product=product)
        raw_text = maybe_inject_pii(base_text, i)
        review_date = (start_date + timedelta(days=i % 45)).isoformat()

        rows.append({
            "review_id": f"REV-{i:03d}",
            "date": review_date,
            "artisan_group": artisan_group,
            "product": product,
            "rating": rating,
            "raw_review": raw_text,
            "expected_category": expected_cat,
        })

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["review_id", "date", "artisan_group", "product", "rating", "raw_review", "expected_category"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} synthetic reviews at {out_path}")


if __name__ == "__main__":
    main()
