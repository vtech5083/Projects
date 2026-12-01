"""SEC industry code (SIC) -> Damodaran industry (January 2026 tables).
Mapped by code; six companies whose SEC code describes a business they no longer
run are named in OVERRIDES."""
SIC_TO_INDUSTRY = {
    1000: "Metals & Mining", 1311: "Oil/Gas (Production and Exploration)", 1389: "Oilfield Svcs/Equip.",
    1520: "Homebuilding", 1531: "Homebuilding", 1600: "Engineering/Construction",
    2000: "Food Processing", 2015: "Food Processing", 2030: "Food Processing", 2040: "Food Processing",
    2070: "Farming/Agriculture", 2080: "Beverage (Soft)", 2111: "Tobacco", 2300: "Apparel",
    2621: "Paper/Forest Products", 2670: "Household Products",
    2810: "Chemical (Basic)", 2821: "Chemical (Basic)", 2860: "Chemical (Basic)",
    2834: "Drugs (Pharmaceutical)", 2836: "Drugs (Biotechnology)", 2840: "Household Products", 2844: "Household Products",
    2911: "Oil/Gas (Integrated)", 3021: "Shoe", 3312: "Steel",
    3510: "Machinery", 3523: "Machinery", 3531: "Machinery", 3533: "Oilfield Svcs/Equip.",
    3570: "Computers/Peripherals", 3571: "Computers/Peripherals", 3572: "Computers/Peripherals",
    3576: "Telecom. Equipment", 3600: "Electrical Equipment", 3630: "Furn/Home Furnishings",
    3663: "Telecom. Equipment", 3672: "Electronics (General)", 3674: "Semiconductor",
    3711: "Auto & Truck", 3714: "Auto Parts",
    3721: "Aerospace/Defense", 3724: "Aerospace/Defense", 3760: "Aerospace/Defense", 3812: "Aerospace/Defense",
    3730: "Shipbuilding & Marine", 3823: "Healthcare Products", 3829: "Healthcare Products", 3841: "Healthcare Products",
    3949: "Recreation", 4011: "Transportation (Railroads)", 4210: "Transportation", 4400: "Recreation",
    4512: "Air Transport", 4513: "Transportation", 4731: "Transportation",
    4610: "Oil/Gas Distribution", 4922: "Oil/Gas Distribution", 4924: "Oil/Gas Distribution",
    4812: "Telecom (Wireless)", 4813: "Telecom. Services", 4833: "Broadcasting", 4841: "Cable TV",
    4911: "Utility (General)", 4931: "Utility (General)", 4932: "Utility (General)", 4939: "Utility (General)",
    4941: "Utility (Water)", 4991: "Power",
    5045: "Retail (Distributors)", 5065: "Retail (Distributors)", 5070: "Retail (Distributors)",
    5122: "Healthcare Support Services", 5140: "Food Wholesalers", 5141: "Food Wholesalers",
    5150: "Farming/Agriculture", 5171: "Oil/Gas Distribution", 5172: "Oil/Gas Distribution",
    5200: "Retail (Building Supply)", 5211: "Retail (Building Supply)",
    5311: "Retail (General)", 5331: "Retail (General)", 5411: "Retail (Grocery and Food)",
    5500: "Retail (Automotive)", 5651: "Retail (Special Lines)", 5731: "Retail (Special Lines)",
    5810: "Restaurant/Dining", 5812: "Restaurant/Dining", 5912: "Retail (Special Lines)", 5961: "Retail (General)",
    7011: "Hotel/Gaming", 7363: "Business & Consumer Services", 7370: "Software (Entertainment)",
    7372: "Software (System & Application)", 7373: "Computer Services", 7374: "Computer Services",
    7389: "Business & Consumer Services", 7841: "Entertainment", 7990: "Entertainment",
    8062: "Hospitals/Healthcare Facilities",
}
OVERRIDES = {   # SEC code describes a business the company no longer mainly runs
    "GE": "Aerospace/Defense",        # 3600 electrical equipment; GE Aerospace since the 2024 spin-offs
    "IBM": "Computer Services",       # 3570 computers; now software and consulting
    "MMM": "Diversified",             # 3841 medical instruments; health care spun off as Solventum (2024)
    "GD": "Aerospace/Defense",        # 3730 shipbuilding; defense systems and Gulfstream jets
    "COP": "Oil/Gas (Production and Exploration)",   # 2911 refining; refining spun off as Phillips 66 (2012)
    "IEP": "Diversified",             # 2911 refining; a holding company
}

# Engine v2.1 (1 Dec 2026): industries whose profits rise and fall with the
# economy or with commodity prices. Set from economic logic, not fitted to data.
CYCLICAL_INDUSTRIES = {
    "Oil/Gas (Integrated)", "Oil/Gas (Production and Exploration)", "Oil/Gas Distribution", "Oilfield Svcs/Equip.",
    "Coal & Related Energy", "Metals & Mining", "Precious Metals", "Steel", "Chemical (Basic)", "Chemical (Diversified)",
    "Paper/Forest Products", "Air Transport", "Auto & Truck", "Auto Parts", "Rubber& Tires", "Homebuilding",
    "Building Materials", "Construction Supplies", "Semiconductor", "Semiconductor Equip", "Computers/Peripherals",
    "Shipbuilding & Marine", "Trucking", "Transportation", "Hotel/Gaming", "Recreation", "Machinery",
    "Engineering/Construction", "Farming/Agriculture",
}
