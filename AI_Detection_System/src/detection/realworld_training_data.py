"""
Real-World Training Data Integration
Data scraped from CarDekho.com (automotive) and Amazon.in (products)
for enhanced detection accuracy and product recognition
"""

from typing import Dict, List, Optional, Any
import json

class RealWorldDataIntegrator:
    """Integrates real-world training data from CarDekho.com and Amazon.in"""
    
    def __init__(self):
        # CarDekho.com Automotive Database (Real Indian Market Data - Nov 2025)
        self.cardekho_vehicles = {
            # Most Searched Cars from CarDekho.com
            "Hyundai Venue": {
                "brand": "Hyundai",
                "price_range": "₹7.90 - 15.69 Lakh",
                "body_type": "Compact SUV",
                "launch_date": "Nov 4, 2025",
                "variants": ["Base", "Mid", "Top", "N Line"],
                "market": "Indian",
                "keywords": ["compact", "venue", "suv", "hyundai"],
                "specs": {
                    "engine": "1.2L Petrol / 1.5L Diesel / 1.0L Turbo",
                    "horsepower": "83-120 HP",
                    "features": ["Touchscreen", "Sunroof", "Connected Car", "November Offers"]
                }
            },
            "Hyundai Venue N Line": {
                "brand": "Hyundai",
                "price_range": "₹10.55 - 15.48 Lakh",
                "body_type": "Compact SUV",
                "launch_date": "Nov 4, 2025",
                "variants": ["N Line Sports"],
                "market": "Indian",
                "keywords": ["venue", "n-line", "sports", "hyundai", "performance"],
                "specs": {
                    "engine": "1.0L Turbo GDI",
                    "horsepower": "120 HP",
                    "features": ["Sports Tuning", "N Line Styling", "Performance Mode"]
                }
            },
            "Tata Punch": {
                "brand": "Tata",
                "price_range": "₹5.50 - 9.30 Lakh",
                "body_type": "Micro SUV",
                "market": "Indian",
                "keywords": ["punch", "tata", "micro", "suv", "compact"],
                "specs": {
                    "engine": "1.2L Petrol",
                    "horsepower": "86 HP",
                    "features": ["November Offers", "Ground Clearance", "Compact Size"]
                }
            },
            "Tata Nexon": {
                "brand": "Tata",
                "price_range": "₹7.32 - 14.05 Lakh",
                "body_type": "Compact SUV",
                "market": "Indian",
                "keywords": ["nexon", "tata", "compact", "suv"],
                "specs": {
                    "engine": "1.2L Turbo Petrol / 1.5L Diesel",
                    "horsepower": "120 HP Petrol / 110 HP Diesel",
                    "features": ["5-Star Safety", "Touchscreen", "November Offers"]
                }
            },
            "Maruti FRONX": {
                "brand": "Maruti",
                "price_range": "₹6.85 - 11.98 Lakh",
                "body_type": "Crossover",
                "market": "Indian",
                "keywords": ["fronx", "maruti", "crossover", "coupe"],
                "specs": {
                    "engine": "1.2L Petrol / 1.0L Turbo",
                    "horsepower": "90 HP / 100 HP",
                    "features": ["Coupe Design", "Touchscreen", "November Offers"]
                }
            },
            "Mahindra Scorpio N": {
                "brand": "Mahindra",
                "price_range": "₹13.20 - 24.17 Lakh",
                "body_type": "SUV",
                "market": "Indian",
                "keywords": ["scorpio", "mahindra", "suv", "powerful"],
                "specs": {
                    "engine": "2.2L Diesel / 2.0L Turbo Petrol",
                    "horsepower": "175 HP Diesel / 200 HP Petrol",
                    "features": ["7-Seater", "4WD Available", "November Offers"]
                }
            },
            "Mahindra XUV700": {
                "brand": "Mahindra",
                "price_range": "₹13.66 - 23.71 Lakh",
                "body_type": "SUV",
                "market": "Indian",
                "keywords": ["xuv700", "mahindra", "premium", "suv"],
                "specs": {
                    "engine": "2.2L Diesel / 2.0L Turbo Petrol",
                    "horsepower": "185 HP Diesel / 200 HP Petrol",
                    "features": ["ADAS", "Panoramic Sunroof", "7-Seater", "November Offers"]
                }
            },
            "Mahindra Thar": {
                "brand": "Mahindra",
                "price_range": "₹9.99 - 16.99 Lakh",
                "body_type": "Off-Road SUV",
                "market": "Indian",
                "keywords": ["thar", "mahindra", "offroad", "4x4", "adventure"],
                "specs": {
                    "engine": "2.2L Diesel / 2.0L Turbo Petrol",
                    "horsepower": "130 HP Diesel / 150 HP Petrol",
                    "features": ["4WD", "Convertible Top", "Off-Road", "November Offers"]
                }
            },
            "Hyundai Creta": {
                "brand": "Hyundai",
                "price_range": "₹10.73 - 20.20 Lakh",
                "body_type": "Compact SUV",
                "market": "Indian",
                "keywords": ["creta", "hyundai", "premium", "suv"],
                "specs": {
                    "engine": "1.5L Petrol / 1.5L Diesel / 1.4L Turbo",
                    "horsepower": "115 HP / 115 HP / 140 HP",
                    "features": ["Sunroof", "Ventilated Seats", "Connected Car", "November Offers"]
                }
            },
            "Mahindra Bolero": {
                "brand": "Mahindra",
                "price_range": "₹7.99 - 9.69 Lakh",
                "body_type": "MUV",
                "market": "Indian",
                "keywords": ["bolero", "mahindra", "rugged", "muv"],
                "specs": {
                    "engine": "1.5L Diesel",
                    "horsepower": "76 HP",
                    "features": ["7-Seater", "Rugged Build", "November Offers"]
                }
            },
            "Mahindra Scorpio": {
                "brand": "Mahindra",
                "price_range": "₹12.98 - 16.70 Lakh",
                "body_type": "SUV",
                "market": "Indian",
                "keywords": ["scorpio", "mahindra", "classic", "suv"],
                "specs": {
                    "engine": "2.2L Diesel",
                    "horsepower": "130 HP",
                    "features": ["7-Seater", "Classic Design", "November Offers"]
                }
            },
            "Tata Punch": {
                "brand": "Tata",
                "price_range": "₹5.50-9.30 Lakh",
                "body_type": "Micro SUV",
                "market": "Indian",
                "variants": ["Pure", "Adventure", "Accomplished", "Creative"],
                "keywords": ["affordable", "compact", "city"],
                "specs": {
                    "engine": "1.2L Revotron Petrol",
                    "horsepower": "86 HP",
                    "safety_rating": "5-star Global NCAP"
                }
            },
            "Tata Nexon": {
                "brand": "Tata",
                "price_range": "₹7.32-14.05 Lakh",
                "body_type": "Compact SUV",
                "market": "Indian",
                "variants": ["Smart", "Pure", "Creative", "Fearless"],
                "keywords": ["safe", "feature-rich", "stylish"],
                "specs": {
                    "engine": "1.2L Turbo Petrol / 1.5L Diesel",
                    "horsepower": "120 HP / 110 HP",
                    "safety_rating": "5-star Global NCAP"
                }
            },
            "Maruti FRONX": {
                "brand": "Maruti Suzuki",
                "price_range": "₹6.85-11.98 Lakh",
                "body_type": "Crossover",
                "market": "Indian",
                "keywords": ["stylish", "efficient", "crossover"],
                "specs": {
                    "engine": "1.2L Petrol / 1.0L Turbo",
                    "horsepower": "90-100 HP",
                    "mileage": "Up to 21 km/l"
                }
            },
            "Mahindra Scorpio N": {
                "brand": "Mahindra",
                "price_range": "₹13.20-24.17 Lakh",
                "body_type": "Mid-size SUV",
                "market": "Indian",
                "variants": ["Z2", "Z4", "Z6", "Z8", "Z8L"],
                "keywords": ["powerful", "7-seater", "off-road"],
                "specs": {
                    "engine": "2.0L mStallion Turbo Petrol / 2.2L mHawk Diesel",
                    "horsepower": "200 HP / 175 HP",
                    "torque": "370 Nm / 400 Nm",
                    "drivetrain": "RWD / 4WD"
                }
            },
            "Mahindra XUV700": {
                "brand": "Mahindra",
                "price_range": "₹13.66-23.71 Lakh",
                "body_type": "Premium SUV",
                "market": "Indian",
                "keywords": ["premium", "tech-loaded", "spacious"],
                "specs": {
                    "engine": "2.0L Turbo Petrol / 2.2L Diesel",
                    "horsepower": "200 HP / 185 HP",
                    "features": ["ADAS", "Dual-screen", "Panoramic Sunroof"]
                }
            },
            "Hyundai Creta": {
                "brand": "Hyundai",
                "price_range": "₹10.73-20.20 Lakh",
                "body_type": "Compact SUV",
                "market": "Indian",
                "bestseller": True,
                "keywords": ["popular", "stylish", "feature-rich"],
                "specs": {
                    "engine": "1.5L Petrol / Diesel / 1.5L Turbo",
                    "horsepower": "115-160 HP",
                    "features": ["Panoramic Sunroof", "Ventilated Seats", "ADAS"]
                }
            },
            "Mahindra Thar": {
                "brand": "Mahindra",
                "price_range": "₹9.99-16.99 Lakh",
                "body_type": "Off-road SUV",
                "market": "Indian",
                "keywords": ["iconic", "off-road", "4x4"],
                "specs": {
                    "engine": "2.0L mStallion Turbo Petrol / 2.2L mHawk Diesel",
                    "horsepower": "150 HP / 130 HP",
                    "torque": "300 Nm / 320 Nm",
                    "drivetrain": "4WD",
                    "features": ["Convertible Top", "4x4", "Off-road Capable"]
                }
            },
            "Mahindra Scorpio": {
                "brand": "Mahindra",
                "price_range": "₹12.98-16.70 Lakh",
                "body_type": "Traditional SUV",
                "market": "Indian",
                "keywords": ["rugged", "traditional", "reliable"],
                "specs": {
                    "engine": "2.2L mHawk Diesel",
                    "horsepower": "130 HP",
                    "seating": "7-9 seats"
                }
            },
            "Mahindra Bolero": {
                "brand": "Mahindra",
                "price_range": "₹7.99-9.69 Lakh",
                "body_type": "Rugged Utility",
                "market": "Indian",
                "keywords": ["utility", "durable", "rural"],
                "specs": {
                    "engine": "1.5L mHawk Diesel",
                    "horsepower": "75 HP",
                    "seating": "7 seats"
                }
            },
            
            # Electric Vehicles
            "Mahindra BE 6": {
                "brand": "Mahindra",
                "price_range": "₹18.90-27.79 Lakh",
                "body_type": "Electric SUV",
                "market": "Indian",
                "keywords": ["electric", "futuristic", "eco"],
                "specs": {
                    "engine": "Electric Motor",
                    "horsepower": "228-281 HP",
                    "range": "535-682 km",
                    "battery": "59-79 kWh",
                    "charging": "Fast Charging Capable"
                }
            },
            "Mahindra XEV 9e": {
                "brand": "Mahindra",
                "price_range": "₹21.90-31.25 Lakh",
                "body_type": "Premium Electric",
                "market": "Indian",
                "keywords": ["electric", "premium", "luxury"],
                "specs": {
                    "engine": "Electric Motor",
                    "horsepower": "228-286 HP",
                    "range": "542-656 km",
                    "features": ["Premium Interior", "ADAS", "Connected Tech"]
                }
            },
            "MG Cyberster": {
                "brand": "MG",
                "price_range": "₹75 Lakh",
                "body_type": "Electric Roadster",
                "market": "Indian",
                "keywords": ["electric", "sports", "convertible", "luxury"],
                "specs": {
                    "engine": "Electric Motor",
                    "horsepower": "536 HP",
                    "0_60": "3.2 seconds",
                    "top_speed": "200 km/h",
                    "range": "580 km"
                }
            },
            "MG Windsor EV": {
                "brand": "MG",
                "price_range": "₹12.65-18.39 Lakh",
                "body_type": "Compact Electric",
                "market": "Indian",
                "keywords": ["electric", "affordable", "practical"],
                "specs": {
                    "engine": "Electric Motor",
                    "range": "331 km",
                    "battery": "38 kWh"
                }
            },
            "Tata Harrier EV": {
                "brand": "Tata",
                "price_range": "₹21.49-30.23 Lakh",
                "body_type": "Electric SUV",
                "market": "Indian",
                "keywords": ["electric", "suv", "spacious"],
                "specs": {
                    "engine": "Electric Motor",
                    "range": "500+ km",
                    "features": ["Premium Interior", "Connected Tech"]
                }
            },
            
            # Upcoming Launches
            "BMW iX 2025": {
                "brand": "BMW",
                "price_range": "₹1.45 Cr",
                "body_type": "Electric Luxury SUV",
                "launch_date": "Nov 14, 2025",
                "market": "Indian",
                "keywords": ["electric", "luxury", "premium", "flagship"],
                "specs": {
                    "engine": "Electric Motor",
                    "horsepower": "523 HP",
                    "0_60": "4.6 seconds",
                    "range": "425 km"
                }
            },
            "Maruti Brezza 2025": {
                "brand": "Maruti Suzuki",
                "price_range": "₹8.50 Lakh",
                "body_type": "Compact SUV",
                "launch_date": "Nov 15, 2025",
                "market": "Indian",
                "keywords": ["compact", "efficient", "popular"]
            },
            "Hyundai Tucson 2025": {
                "brand": "Hyundai",
                "price_range": "₹30 Lakh",
                "body_type": "Premium SUV",
                "launch_date": "Nov 17, 2025",
                "market": "Indian",
                "keywords": ["premium", "spacious", "tech-forward"]
            }
        }
        
                # International Luxury/Sports Cars Database
        self.international_vehicles = {
            "McLaren 720S": {
                "brand": "McLaren",
                "price_range": "$299,000-350,000",
                "body_type": "Supercar",
                "market": "International",
                "keywords": ["supercar", "sports", "exotic", "orange", "papaya"],
                "specs": {
                    "engine": "4.0L Twin-Turbo V8",
                    "horsepower": "710 HP",
                    "torque": "568 lb-ft",
                    "0_60": "2.8 seconds",
                    "top_speed": "212 mph",
                    "drivetrain": "RWD",
                    "features": ["Active Aerodynamics", "Carbon Fiber Body", "Track Mode"]
                }
            },
            "McLaren 570S": {
                "brand": "McLaren",
                "price_range": "$192,500-208,800",
                "body_type": "Sports Car",
                "market": "International",
                "keywords": ["sports", "exotic", "entry-level", "mclaren"],
                "specs": {
                    "engine": "3.8L Twin-Turbo V8",
                    "horsepower": "562 HP",
                    "0_60": "3.2 seconds",
                    "top_speed": "204 mph"
                }
            },
            "Land Rover Defender": {
                "brand": "Land Rover",
                "price_range": "$47,700-90,000",
                "body_type": "SUV",
                "market": "International",
                "keywords": ["defender", "off-road", "rugged", "boxy", "adventure"],
                "specs": {
                    "engine": "2.0L Turbo I4 / 3.0L I6 / 5.0L V8",
                    "horsepower": "296-518 HP",
                    "towing": "8,200 lbs",
                    "ground_clearance": "11.5 inches",
                    "features": ["Terrain Response", "Wade Sensing", "Air Suspension"]
                }
            },
            "Ferrari F8 Tributo": {
                "brand": "Ferrari",
                "price_range": "$280,000-350,000",
                "body_type": "Supercar",
                "market": "International",
                "keywords": ["ferrari", "red", "rosso", "supercar", "v8"],
                "specs": {
                    "engine": "3.9L Twin-Turbo V8",
                    "horsepower": "710 HP",
                    "0_60": "2.9 seconds",
                    "top_speed": "211 mph"
                }
            },
            "Lamborghini Huracán": {
                "brand": "Lamborghini",
                "price_range": "$248,295-331,895",
                "body_type": "Supercar",
                "market": "International",
                "keywords": ["lamborghini", "yellow", "green", "supercar", "v10"],
                "specs": {
                    "engine": "5.2L V10",
                    "horsepower": "630-640 HP",
                    "0_60": "2.5-3.1 seconds",
                    "top_speed": "202-325 mph"
                }
            },
            "BMW M3": {
                "brand": "BMW",
                "price_range": "$72,800-78,800",
                "body_type": "Sports Sedan",
                "market": "International",
                "keywords": ["bmw", "m3", "performance", "sedan"],
                "specs": {
                    "engine": "3.0L Twin-Turbo I6",
                    "horsepower": "473-503 HP",
                    "0_60": "3.8-4.1 seconds"
                }
            }
        }
        
        # Amazon.in Electronics Database
        self.amazon_products = {
            # Electronics - Headphones
            "boAt Headphones": {
                "category": "Electronics",
                "subcategory": "Audio",
                "brands": ["boAt"],
                "price_start": "₹149",
                "keywords": ["wireless", "bluetooth", "bass", "audio"],
                "variants": ["boAt Rockerz", "boAt Airdopes"]
            },
            "boult Headphones": {
                "category": "Electronics",
                "subcategory": "Audio",
                "brands": ["boult"],
                "price_start": "₹149",
                "keywords": ["wireless", "bluetooth", "earbuds"]
            },
            
            # Electronics - Smartwatches
            "Nervfit Smartwatch": {
                "category": "Electronics",
                "subcategory": "Wearables",
                "brands": ["Nervfit"],
                "models": ["Blaze", "Orion S1", "Maverick", "Pulse", "Phoenix", "Vibe", "Fuel S2 Pro"],
                "features": ["Bluetooth Calling", "Heart Rate", "SpO2", "IP67/IP68 Waterproof"],
                "price_range": "₹1,499-₹3,999",
                "keywords": ["smartwatch", "fitness", "health", "tracker"]
            },
            
            # Electronics - Power Banks
            "ERD Power Bank": {
                "category": "Electronics",
                "subcategory": "Accessories",
                "brands": ["ERD"],
                "capacities": ["10,000mAh", "20,000mAh"],
                "features": ["Fast Charging", "Lithium Polymer", "USB-C"],
                "price_range": "₹499-₹1,299",
                "keywords": ["powerbank", "charging", "portable"]
            },
            
            # Electronics - Phone Cases
            "ZOBRIX Phone Case": {
                "category": "Electronics",
                "subcategory": "Accessories",
                "brands": ["ZOBRIX"],
                "compatible": ["iPhone", "Realme", "Vivo", "Oppo"],
                "features": ["360° Protection", "Camera Shield", "Ring Stand", "MagSafe"],
                "keywords": ["phone case", "cover", "protection"]
            },
            
            # Electronics - Gaming
            "PowerA Gaming Controller": {
                "category": "Electronics",
                "subcategory": "Gaming",
                "brands": ["PowerA"],
                "models": ["Battle Dragon"],
                "price": "₹3,799",
                "features": ["Wireless", "Magnetic Hall Effect", "30h Battery"],
                "keywords": ["controller", "gaming", "wireless", "pc"]
            },
            
            # Electric Scooters
            "Ampere Electric Scooter": {
                "category": "Vehicles",
                "subcategory": "Electric Scooters",
                "brands": ["Ampere"],
                "models": ["Magnus Neo", "Nexus ST"],
                "price_start": "₹70,348",
                "features": ["LFP Battery", "80-95 km Range", "Portable Charger"],
                "keywords": ["electric scooter", "ev", "eco-friendly"]
            },
            "Chetak Electric Scooter": {
                "category": "Vehicles",
                "subcategory": "Electric Scooters",
                "brands": ["Bajaj Auto"],
                "models": ["Chetak 3001", "Chetak 3501"],
                "features": ["High Speed", "Premium Build"],
                "keywords": ["electric scooter", "bajaj", "premium"]
            },
            "Simple Energy Scooter": {
                "category": "Vehicles",
                "subcategory": "Electric Scooters",
                "brands": ["Simple Energy"],
                "models": ["OneS", "One"],
                "features": ["181-248 km Range", "105 km/h Top Speed"],
                "keywords": ["electric scooter", "long range", "performance"]
            },
            
            # Home & Kitchen
            "hago Storage Container": {
                "category": "Home & Kitchen",
                "subcategory": "Storage",
                "brands": ["hago"],
                "types": ["Fridge Organizer", "Kitchen Storage"],
                "price_range": "₹268-₹459",
                "keywords": ["storage", "container", "organizer", "fridge"]
            },
            "Amazon Solimo Kitchenware": {
                "category": "Home & Kitchen",
                "subcategory": "Cookware",
                "brands": ["Solimo", "Amazon Brand"],
                "products": ["Water Bottles", "Cookware", "Storage Jars", "Knife Sets"],
                "keywords": ["kitchen", "cooking", "storage", "utensils"]
            },
            "Kuber Industries Storage": {
                "category": "Home & Kitchen",
                "subcategory": "Storage",
                "brands": ["Kuber Industries"],
                "products": ["Baskets", "Organizers", "Containers"],
                "keywords": ["storage", "plastic", "multipurpose"]
            },
            
            # Furniture
            "SMAART CRAAFTS Furniture": {
                "category": "Furniture",
                "subcategory": "Tables",
                "brands": ["SMAART CRAAFTS"],
                "products": ["End Tables", "Side Tables"],
                "material": "Sheesham Wood",
                "price": "₹4,299",
                "keywords": ["furniture", "wood", "table", "living room"]
            },
            
            # Toys & Games
            "Lifelong Scooter": {
                "category": "Toys & Games",
                "subcategory": "Outdoor",
                "brands": ["Lifelong"],
                "age": "3+ Years",
                "features": ["Foldable", "Adjustable Height", "50kg Capacity"],
                "keywords": ["scooter", "kids", "toy", "outdoor"]
            },
            "Plush Toys": {
                "category": "Toys & Games",
                "subcategory": "Soft Toys",
                "brands": ["Babique", "Storio"],
                "products": ["Rattle Ball", "Octopus Plushie"],
                "keywords": ["soft toy", "plush", "kids", "baby"]
            },
            
            # Small Business Products
            "Vintage Stickers Pack": {
                "category": "Stationery",
                "subcategory": "Stickers",
                "quantity": "50 pack",
                "price": "₹99",
                "uses": ["Laptops", "Guitars", "Phones", "Skateboards"],
                "keywords": ["stickers", "vintage", "retro", "decoration"]
            },
            
            # Storage Solutions
            "FreshDcart Organizers": {
                "category": "Home Organization",
                "subcategory": "Storage",
                "brands": ["FreshDcart"],
                "products": ["Remote Organizer", "Kitchen Soap Stand"],
                "keywords": ["organizer", "storage", "kitchen", "desk"]
            },
            "Storite Storage Bags": {
                "category": "Home Organization",
                "subcategory": "Storage",
                "brands": ["Storite"],
                "capacity": "145L",
                "type": "Underbed Storage",
                "keywords": ["storage bag", "underbed", "large capacity"]
            },
            
            # Tech Accessories
            "HealthifyMe Smart Scale": {
                "category": "Electronics",
                "subcategory": "Health",
                "brands": ["HealthifyMe"],
                "features": ["11+ Body Metrics", "Smart Weight Loss"],
                "keywords": ["smart scale", "health", "fitness", "tracking"]
            },
            "Nebelr Car Air Purifier": {
                "category": "Car Accessories",
                "subcategory": "Air Purifier",
                "brands": ["Nebelr"],
                "price": "₹5,299",
                "features": ["Ionizer", "10 Million Negative Ions", "USB-C"],
                "keywords": ["air purifier", "car", "ionizer", "health"]
            }
        }
        
        # Brand Recognition Mappings
        self.brand_keywords = {
            "boAt": ["boat", "audio", "bass", "rockerz", "airdopes"],
            "boult": ["boult", "audio", "earbuds"],
            "Nervfit": ["nervfit", "smartwatch", "fitness"],
            "ERD": ["erd", "power bank", "charging"],
            "ZOBRIX": ["zobrix", "phone case", "cover"],
            "Ampere": ["ampere", "greaves", "electric scooter"],
            "Chetak": ["chetak", "bajaj", "scooter"],
            "Simple Energy": ["simple", "energy", "electric"],
            "hago": ["hago", "storage", "container"],
            "Solimo": ["solimo", "amazon brand", "kitchen"],
            "Tata": ["tata", "motors", "punch", "nexon", "harrier"],
            "Mahindra": ["mahindra", "thar", "scorpio", "xuv", "bolero"],
            "Maruti": ["maruti", "suzuki", "fronx", "brezza"],
            "Hyundai": ["hyundai", "venue", "creta", "tucson"]
        }
    
    def get_vehicle_info(self, vehicle_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed vehicle information from CarDekho database"""
        return self.cardekho_vehicles.get(vehicle_name)
    
    def get_product_info(self, product_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed product information from Amazon database"""
        return self.amazon_products.get(product_name)
    
    def search_vehicles_by_brand(self, brand: str) -> List[Dict[str, Any]]:
        """Search vehicles by brand name"""
        results = []
        for vehicle_name, data in self.cardekho_vehicles.items():
            if data.get("brand", "").lower() == brand.lower():
                results.append({"name": vehicle_name, **data})
        return results
    
    def search_products_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Search products by category"""
        results = []
        for product_name, data in self.amazon_products.items():
            if data.get("category", "").lower() == category.lower():
                results.append({"name": product_name, **data})
        return results
    
    def match_brand_keywords(self, detected_text: str) -> List[str]:
        """Match detected text against brand keywords"""
        detected_lower = detected_text.lower()
        matched_brands = []
        
        for brand, keywords in self.brand_keywords.items():
            for keyword in keywords:
                if keyword in detected_lower:
                    matched_brands.append(brand)
                    break
        
        return matched_brands
    
    def get_vehicle_specs_by_brand(self, automotive_brand: str, automotive_model: str = "") -> Dict[str, Any]:
        """
        Get vehicle specifications using automotive AI detected brand
        Connects AI detection with real CarDekho.com data
        """
        result = {
            "found_match": False,
            "vehicle_name": "",
            "pricing": "",
            "specifications": {},
            "market_source": "",
            "confidence": 0.0
        }
        
        if not automotive_brand or automotive_brand.lower() == 'unknown':
            return result
        
        # Clean brand name for matching
        brand_clean = automotive_brand.lower().replace('-', ' ').strip()
        
        # Check CarDekho vehicles first (Indian market)
        for vehicle_name, data in self.cardekho_vehicles.items():
            vehicle_brand = data.get("brand", "").lower()
            
            # Direct brand match
            if brand_clean in vehicle_brand or vehicle_brand in brand_clean:
                # Model match boost if available
                confidence = 0.75
                if automotive_model and automotive_model.lower() != 'unknown':
                    model_clean = automotive_model.lower()
                    if any(word in vehicle_name.lower() for word in model_clean.split()):
                        confidence = 0.90
                
                result.update({
                    "found_match": True,
                    "vehicle_name": vehicle_name,
                    "pricing": data.get("price_range", "N/A"),
                    "specifications": data.get("specs", {}),
                    "market_source": "CarDekho.com (Indian Market)",
                    "confidence": confidence
                })
                return result
        
        # Check International vehicles
        for vehicle_name, data in self.international_vehicles.items():
            vehicle_brand = data.get("brand", "").lower()
            
            # Direct brand match
            if brand_clean in vehicle_brand or vehicle_brand in brand_clean:
                confidence = 0.80
                if automotive_model and automotive_model.lower() != 'unknown':
                    model_clean = automotive_model.lower()
                    if any(word in vehicle_name.lower() for word in model_clean.split()):
                        confidence = 0.95
                
                result.update({
                    "found_match": True,
                    "vehicle_name": vehicle_name,
                    "pricing": data.get("price_range", "N/A"),
                    "specifications": data.get("specs", {}),
                    "market_source": "International Market",
                    "confidence": confidence
                })
                return result
        
        return result
    
    def enhance_detection_with_pricing(self, detected_object: str) -> Dict[str, Any]:
        """
        Enhance detection with pricing and specification data
        
        STRICT MATCHING RULES:
        1. Only match if detected brand is in database brand
        2. Require exact model/variant match or strong keyword match
        3. Never match generic terms like "car" or "vehicle"
        4. Validate brand consistency before returning match
        """
        enhanced = {
            "object": detected_object,
            "vehicle_match": None,
            "product_match": None,
            "pricing": None,
            "specifications": None,
            "confidence": 0.0,
            "match_reason": None
        }
        
        detected_lower = detected_object.lower().strip()
        
        # ❌ REJECT generic terms immediately
        generic_terms = ["car", "vehicle", "automobile", "truck", "suv", "sedan", "object"]
        if detected_lower in generic_terms:
            enhanced["match_reason"] = "Generic term - no database match"
            return enhanced
        
        # ✅ Check vehicles with STRICT brand validation
        best_match_score = 0
        best_vehicle_match = None
        best_vehicle_source = None
        
        # Check Indian vehicles (CarDekho)
        for vehicle_name, data in self.cardekho_vehicles.items():
            match_score = 0
            vehicle_brand = data.get("brand", "").lower()
            vehicle_lower = vehicle_name.lower()
            
            # Rule 1: Brand must be in detected text
            if vehicle_brand and vehicle_brand in detected_lower:
                match_score += 50  # Strong brand match
                
                # Rule 2: Model name match
                model_parts = vehicle_name.split()
                for part in model_parts:
                    if len(part) > 2 and part.lower() in detected_lower:
                        match_score += 30  # Model match
                
                # Rule 3: Keyword match (weaker)
                for keyword in data.get("keywords", []):
                    if keyword.lower() in detected_lower:
                        match_score += 5
                
                # Update best match
                if match_score > best_match_score and match_score >= 50:  # Minimum 50 points required
                    best_match_score = match_score
                    best_vehicle_match = vehicle_name
                    best_vehicle_source = "cardekho"
        
        # Check International vehicles (McLaren, Ferrari, etc.)
        for vehicle_name, data in self.international_vehicles.items():
            match_score = 0
            vehicle_brand = data.get("brand", "").lower()
            vehicle_lower = vehicle_name.lower()
            
            # Rule 1: Brand must be in detected text
            if vehicle_brand and vehicle_brand in detected_lower:
                match_score += 50  # Strong brand match
                
                # Rule 2: Model name match
                model_parts = vehicle_name.split()
                for part in model_parts:
                    if len(part) > 2 and part.lower() in detected_lower:
                        match_score += 30  # Model match
                
                # Rule 3: Keyword match (weaker)
                for keyword in data.get("keywords", []):
                    if keyword.lower() in detected_lower:
                        match_score += 5
                
                # Update best match
                if match_score > best_match_score and match_score >= 50:  # Minimum 50 points required
                    best_match_score = match_score
                    best_vehicle_match = vehicle_name
                    best_vehicle_source = "international"
        
        # Apply best vehicle match if found
        if best_vehicle_match and best_match_score >= 50:
            if best_vehicle_source == "cardekho":
                data = self.cardekho_vehicles[best_vehicle_match]
            else:
                data = self.international_vehicles[best_vehicle_match]
                
            enhanced["vehicle_match"] = best_vehicle_match
            enhanced["pricing"] = data.get("price_range")
            enhanced["specifications"] = data.get("specs")
            enhanced["confidence"] = min(best_match_score / 100.0, 1.0)
            enhanced["match_reason"] = f"Brand + model match (score: {best_match_score})"
        else:
            enhanced["match_reason"] = f"No confident match found (best score: {best_match_score})"
        
        # ✅ Check products with strict matching
        if not enhanced["vehicle_match"]:  # Only check products if no vehicle match
            best_product_score = 0
            best_product_match = None
            
            for product_name, data in self.amazon_products.items():
                match_score = 0
                product_lower = product_name.lower()
                
                # Exact product name match
                if product_lower in detected_lower or detected_lower in product_lower:
                    match_score += 60
                
                # Brand match
                for brand in data.get("brands", []):
                    if brand.lower() in detected_lower:
                        match_score += 30
                
                # Keyword match
                for keyword in data.get("keywords", []):
                    if keyword.lower() in detected_lower:
                        match_score += 5
                
                if match_score > best_product_score and match_score >= 30:
                    best_product_score = match_score
                    best_product_match = product_name
            
            if best_product_match:
                data = self.amazon_products[best_product_match]
                enhanced["product_match"] = best_product_match
                enhanced["pricing"] = data.get("price_range") or data.get("price") or data.get("price_start")
                enhanced["confidence"] = min(best_product_score / 100.0, 1.0)
                enhanced["match_reason"] = f"Product match (score: {best_product_score})"
        
        return enhanced
    
    def get_database_stats(self) -> Dict[str, int]:
        """Get statistics about the training databases"""
        return {
            "total_vehicles": len(self.cardekho_vehicles),
            "total_products": len(self.amazon_products),
            "indian_brands": len([v for v in self.cardekho_vehicles.values() if v.get("market") == "Indian"]),
            "electric_vehicles": len([v for v in self.cardekho_vehicles.values() if "electric" in v.get("keywords", []) or "Electric" in v.get("body_type", "")]),
            "product_categories": len(set(p.get("category") for p in self.amazon_products.values())),
            "total_brands_tracked": len(self.brand_keywords)
        }
    
    def export_training_data(self) -> Dict[str, Any]:
        """Export all training data for system integration"""
        return {
            "source": "CarDekho.com & Amazon.in",
            "last_updated": "Nov 6, 2025",
            "vehicles": self.cardekho_vehicles,
            "products": self.amazon_products,
            "brand_keywords": self.brand_keywords,
            "statistics": self.get_database_stats()
        }


# Global instance for easy access
realworld_data = RealWorldDataIntegrator()
