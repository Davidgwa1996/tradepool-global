"""Illustrative nested trade catalogue; compliance classifications are not verified."""
import re

def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# (Category, Lucide icon, regulated?, unit, representative selectable products)
CATEGORIES = [
    ("Electronics & ICT", "smartphone", False, "pieces", ["Smartphones", "Tablets", "Laptops", "Desktop computers", "Phone accessories", "USB-C chargers", "Network routers", "CCTV cameras", "POS terminals", "Storage devices"]),
    ("Electrical & Solar", "zap", False, "pieces", ["Solar panels", "Inverters", "Batteries", "Lighting", "Electrical cables", "Switches and sockets", "Distribution boards", "Transformers"]),
    ("Motor Vehicle Spares", "wrench", False, "pieces", ["Engine parts", "Brake pads", "Filters", "Suspension parts", "Body panels", "Motorcycle spares", "Gaskets", "Bearings"]),
    ("Tyres & Automotive", "car", False, "pieces", ["Passenger tyres", "Truck tyres", "Vehicle batteries", "Lubricants", "Garage tools", "Motorcycle tyres"]),
    ("Hardware & Construction", "hammer", False, "tonnes", ["Cement", "Steel reinforcement", "Roofing sheets", "Timber", "Ceramic tiles", "Paint", "Plumbing supplies", "Doors and windows", "Fasteners", "Sanitaryware"]),
    ("Machinery & Industrial", "factory", False, "pieces", ["Factory machines", "Industrial pumps", "Compressors", "Generators", "Welding machines", "Spare components", "Hand tools", "Power tools"]),
    ("Food & FMCG", "shopping-basket", False, "cartons", ["Cooking oil", "Rice", "Wheat flour", "Sugar", "Beverages", "Cleaning detergents", "Household paper", "Packaged foods"]),
    ("Agricultural Inputs", "sprout", True, "kg", ["Seeds", "Fertilisers", "Animal feed", "Irrigation kits", "Farm tools", "Crop protection products", "Farm equipment"]),
    ("Agricultural Produce", "wheat", True, "kg", ["Tea", "Coffee", "Fresh vegetables", "Fruits", "Grains", "Spices", "Cut flowers", "Oilseeds"]),
    ("Fashion & Textiles", "shirt", False, "pieces", ["Garments", "School uniforms", "Fabrics", "Footwear", "Bags", "Bed linen", "Towels", "Workwear"]),
    ("Furniture & Interiors", "armchair", False, "pieces", ["Office desks", "Chairs", "School furniture", "Shelving", "Home furniture", "Mattresses", "Interior fittings"]),
    ("Packaging & Printing", "package", False, "kg", ["Cartons", "Product labels", "Plastic packaging", "Glass bottles", "Containers", "Printing supplies", "Packaging machinery"]),
    ("Beauty & Personal Care", "sparkles", True, "pieces", ["Hair care", "Salon equipment", "Skincare", "Cosmetics", "Toiletries", "Hygiene products"]),
    ("Healthcare & Medical", "heart-pulse", True, "pieces", ["Medical equipment", "Hospital consumables", "Diagnostic devices", "PPE", "Pharmaceuticals", "Laboratory supplies"]),
    ("Hospitality & Catering", "utensils", False, "pieces", ["Commercial kitchen equipment", "Tableware", "Hotel linen", "Cleaning supplies", "Food service packaging"]),
    ("School & Office", "graduation-cap", False, "pieces", ["Stationery", "Educational books", "Laboratory equipment", "Office printers", "Classroom furniture", "Computers"]),
    ("Water & Sanitation", "droplets", False, "pieces", ["Water tanks", "Pipes", "Water pumps", "Filters", "Water treatment equipment", "Sanitation fittings"]),
    ("Security & Safety", "shield-check", False, "pieces", ["Protective gear", "CCTV equipment", "Alarms", "Access control", "Fire safety equipment"]),
    ("Logistics & Storage", "warehouse", False, "pieces", ["Pallets", "Warehouse shelving", "Forklifts", "Packaging tools", "Cold chain equipment"]),
    ("Chemicals & Manufacturing Inputs", "flask-conical", True, "kg", ["Industrial chemicals", "Plastics", "Metal stock", "Textile raw materials", "Production components"]),
    ("Energy & Fuel", "fuel", True, "litres", ["Energy equipment", "Fuel storage equipment", "Petroleum products", "Industrial fuels"]),
    ("Services & Contract Inputs", "clipboard-list", False, "contracts", ["Transport service", "Commercial cleaning", "Installation", "Maintenance", "Civil works", "Professional services"]),
    ("Other / Not Listed", "circle-help", True, "varies", ["Other — requires review"]),
]

DEFAULT_SPECS = ["Quality/grade", "Size/model", "Brand preference", "Packaging", "Lead time", "Certification requirements"]
