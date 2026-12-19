"""Phase 1 offline catalogue: categories and fictional reference brands.

Phase 2 replaces the competitor list with live sources (licensed SERP, marketplace APIs) through
the same `Source` interface; categories stay as the taxonomy.
"""

CATEGORIES: dict[str, dict] = {
    "skincare": {
        "label": "D2C skincare",
        "keywords": ["serum", "face", "skin", "cream", "sunscreen", "moisturiser", "moisturizer", "lotion",
                     "facewash", "cleanser", "toner", "kumkumadi", "ubtan", "gel", "spf", "glow"],
        "price": (299, 999),
        "channels": ["Google search", "Amazon.in", "Flipkart", "Nykaa", "Meesho", "Blinkit"],
        "aov": 780,
    },
    "haircare": {
        "label": "Haircare",
        "keywords": ["hair", "shampoo", "conditioner", "oil", "bhringraj", "onion", "scalp", "keratin"],
        "price": (199, 799),
        "channels": ["Google search", "Amazon.in", "Flipkart", "Nykaa", "Meesho", "Zepto"],
        "aov": 640,
    },
    "snacks": {
        "label": "Packaged snacks",
        "keywords": ["makhana", "chips", "namkeen", "snack", "bhujia", "biscuit", "cookie", "nuts",
                     "chakli", "khakhra", "millet", "trail", "bar", "crunch", "puffs"],
        "price": (49, 299),
        "channels": ["Google search", "Amazon.in", "BigBasket", "Blinkit", "Zepto", "Swiggy Instamart"],
        "aov": 420,
    },
    "beverages": {
        "label": "Beverages",
        "keywords": ["tea", "chai", "coffee", "juice", "drink", "kombucha", "lassi", "water", "soda", "energy"],
        "price": (99, 699),
        "channels": ["Google search", "Amazon.in", "BigBasket", "Blinkit", "Zepto", "Flipkart"],
        "aov": 520,
    },
    "ev_two_wheeler": {
        "label": "Electric two-wheelers",
        "keywords": ["scooter", "electric", "ev", "bike", "motorcycle", "e-bike", "ebike", "moped", "battery"],
        "price": (69999, 179999),
        "channels": ["Google search", "YouTube", "Flipkart", "Two-wheeler portals", "Dealer enquiries", "Instagram"],
        "aov": 109999,
    },
    "fashion": {
        "label": "Fashion and ethnic wear",
        "keywords": ["kurta", "saree", "sari", "lehenga", "dress", "tshirt", "t-shirt", "shirt", "jeans",
                     "sneakers", "shoes", "kurti", "ethnic", "dupatta", "footwear"],
        "price": (499, 3999),
        "channels": ["Google search", "Myntra", "Amazon.in", "Flipkart", "Ajio", "Meesho"],
        "aov": 1450,
    },
    "b2b_saas": {
        "label": "B2B SaaS",
        "keywords": ["software", "billing", "gst", "crm", "erp", "saas", "invoice", "invoicing", "accounting",
                     "payroll", "hrms", "platform", "cloud", "inventory", "pos", "app", "analytics"],
        "price": (499, 4999),
        "channels": ["Google search", "G2", "Capterra", "LinkedIn", "IndiaMART", "Play Store"],
        "aov": 17988,
    },
}

# Fictional reference brands per category: (name, typical price, descriptive tags)
REFERENCE_BRANDS: dict[str, list[tuple[str, float, list[str]]]] = {
    "skincare": [
        ("Glowveda", 649, ["serum", "ayurvedic", "glow", "saffron"]),
        ("DermaRoot", 899, ["serum", "niacinamide", "clinical", "acne"]),
        ("Nimbu Labs", 449, ["vitamin c", "serum", "facewash", "glow"]),
        ("SkinSutra", 399, ["ubtan", "cream", "natural", "face"]),
        ("Pure Haldi", 349, ["turmeric", "facewash", "cream", "ayurvedic"]),
        ("Kumkum Kraft", 1199, ["kumkumadi", "oil", "saffron", "premium"]),
        ("Sunsafe India", 499, ["sunscreen", "spf", "gel"]),
    ],
    "haircare": [
        ("Bhringa Botanics", 449, ["oil", "bhringraj", "ayurvedic"]),
        ("ScalpScience", 699, ["shampoo", "scalp", "clinical"]),
        ("Pyaaz Hair Co", 349, ["onion", "oil", "shampoo"]),
        ("Keshwa", 299, ["oil", "herbal", "hair"]),
        ("CurlKaar", 599, ["conditioner", "curly", "keratin"]),
    ],
    "snacks": [
        ("Crunchwala", 99, ["chips", "crunch", "masala"]),
        ("Masala Mile", 129, ["makhana", "roasted", "masala"]),
        ("Chakna Co", 79, ["namkeen", "bhujia", "chakna"]),
        ("Tiffin Box", 149, ["millet", "cookie", "healthy"]),
        ("Namkeen Nation", 59, ["namkeen", "bhujia", "value"]),
        ("Lotus Pop", 179, ["makhana", "premium", "flavoured"]),
    ],
    "beverages": [
        ("Chai Chakra", 299, ["tea", "chai", "masala"]),
        ("Brewbay", 549, ["coffee", "filter", "cold brew"]),
        ("Nariyal Fresh", 99, ["coconut", "water", "drink"]),
        ("Kombuchwala", 199, ["kombucha", "probiotic", "drink"]),
        ("Lassi Lab", 79, ["lassi", "dairy", "drink"]),
    ],
    "ev_two_wheeler": [
        ("VoltRide", 119999, ["scooter", "electric", "range"]),
        ("Gati Motors", 139999, ["motorcycle", "electric", "performance"]),
        ("Chalo EV", 84999, ["scooter", "electric", "budget"]),
        ("Raftaar", 154999, ["bike", "electric", "sport"]),
        ("Urja Wheels", 99999, ["scooter", "battery", "swap"]),
    ],
    "fashion": [
        ("Rangrez", 1499, ["kurta", "ethnic", "block print"]),
        ("Saree Sutra", 2499, ["saree", "handloom", "silk"]),
        ("Desi Denim", 1299, ["jeans", "denim", "casual"]),
        ("Juttiwala", 999, ["footwear", "jutti", "ethnic"]),
        ("Kurti Kraft", 799, ["kurti", "ethnic", "daily"]),
    ],
    "b2b_saas": [
        ("LedgerLeaf", 1299, ["accounting", "gst", "billing"]),
        ("KhataCloud", 999, ["billing", "invoice", "gst", "sme"]),
        ("BillBharo", 799, ["billing", "pos", "retail"]),
        ("Ganit HQ", 2499, ["accounting", "payroll", "erp"]),
        ("SetuBooks", 1499, ["accounting", "invoice", "cloud"]),
        ("VyaparFlow", 3999, ["erp", "inventory", "manufacturing"]),
    ],
}
