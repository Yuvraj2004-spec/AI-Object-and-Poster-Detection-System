"""
🔧 Automotive Technical Specifications Database
Detailed engine specs, horsepower, performance data for vehicle identification
"""

from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class AutomotiveSpecsDatabase:
    """Comprehensive technical specifications for popular vehicle models"""
    
    # Performance tier classifications
    PERFORMANCE_TIERS = {
        'economy': {'hp_range': (0, 150), 'displacement': (0, 2.0)},
        'mainstream': {'hp_range': (150, 250), 'displacement': (2.0, 3.0)},
        'performance': {'hp_range': (250, 400), 'displacement': (3.0, 4.5)},
        'high_performance': {'hp_range': (400, 600), 'displacement': (4.5, 6.0)},
        'supercar': {'hp_range': (600, 1000), 'displacement': (5.0, 8.0)},
        'hypercar': {'hp_range': (1000, 2000), 'displacement': (6.0, 8.0)}
    }
    
    # Detailed model specifications
    MODEL_SPECS = {
        # BMW Models
        'bmw_m3': {
            'full_name': 'BMW M3',
            'generation': 'G80 (2021+)',
            'engine': {
                'type': 'Inline-6 Twin-Turbo',
                'displacement': '3.0L (2,993 cc)',
                'configuration': 'S58 engine',
                'aspiration': 'Twin-turbocharged',
                'valvetrain': 'DOHC, 24 valves'
            },
            'power': {
                'horsepower': '503 HP @ 6,250 RPM',
                'torque': '479 lb-ft @ 2,650-6,130 RPM',
                'redline': '7,200 RPM'
            },
            'performance': {
                '0_60_mph': '3.8 seconds',
                'quarter_mile': '12.0 seconds @ 119 mph',
                'top_speed': '180 mph (limited)',
                'top_speed_unlim': '155 mph (limited), 180 mph (Competition)'
            },
            'drivetrain': {
                'layout': 'Front-engine, RWD',
                'transmission': '6-speed manual / 8-speed automatic',
                'differential': 'Active M Differential'
            },
            'visual_cues': [
                'Large kidney grilles',
                'Quad exhaust tips',
                'M badge on fenders',
                'Carbon fiber roof',
                'Wider fenders',
                'M-specific wheels (19" front, 20" rear)'
            ]
        },
        
        'bmw_m5': {
            'full_name': 'BMW M5 Competition',
            'generation': 'F90 (2018-2023)',
            'engine': {
                'type': 'V8 Twin-Turbo',
                'displacement': '4.4L (4,395 cc)',
                'configuration': 'S63 engine',
                'aspiration': 'Twin-turbocharged',
                'valvetrain': 'DOHC, 32 valves'
            },
            'power': {
                'horsepower': '617 HP @ 6,000 RPM',
                'torque': '553 lb-ft @ 1,800-5,860 RPM',
                'redline': '7,200 RPM'
            },
            'performance': {
                '0_60_mph': '2.8 seconds',
                'quarter_mile': '10.8 seconds @ 129 mph',
                'top_speed': '190 mph'
            },
            'drivetrain': {
                'layout': 'Front-engine, AWD (M xDrive)',
                'transmission': '8-speed automatic (M Steptronic)',
                'differential': 'Active M Differential, 2WD mode available'
            },
            'visual_cues': [
                'Aggressive front bumper',
                'Quad exhaust (Competition: Black)',
                'M5 badge on trunk',
                'Black chrome trim',
                '20" forged wheels'
            ]
        },
        
        # Mercedes-AMG Models
        'mercedes_c63_amg': {
            'full_name': 'Mercedes-AMG C63 S',
            'generation': 'W205 (2015-2021)',
            'engine': {
                'type': 'V8 Biturbo',
                'displacement': '4.0L (3,982 cc)',
                'configuration': 'M177 engine',
                'aspiration': 'Twin-turbocharged',
                'valvetrain': 'DOHC, 32 valves'
            },
            'power': {
                'horsepower': '503 HP @ 5,500-6,250 RPM',
                'torque': '516 lb-ft @ 1,750-4,500 RPM',
                'redline': '7,000 RPM'
            },
            'performance': {
                '0_60_mph': '3.8 seconds',
                'quarter_mile': '11.9 seconds',
                'top_speed': '180 mph'
            },
            'drivetrain': {
                'layout': 'Front-engine, RWD',
                'transmission': '9-speed automatic (MCT)',
                'differential': 'Electronic limited-slip'
            },
            'visual_cues': [
                'Panamericana grille',
                'AMG badges',
                'Quad exhaust tips',
                'Wider fenders',
                'AMG-specific wheels'
            ]
        },
        
        'mercedes_e63_amg': {
            'full_name': 'Mercedes-AMG E63 S',
            'generation': 'W213 (2017+)',
            'engine': {
                'type': 'V8 Biturbo',
                'displacement': '4.0L (3,982 cc)',
                'configuration': 'M177 engine',
                'aspiration': 'Twin-turbocharged',
                'valvetrain': 'DOHC, 32 valves'
            },
            'power': {
                'horsepower': '603 HP @ 5,750-6,500 RPM',
                'torque': '627 lb-ft @ 2,500-4,500 RPM',
                'redline': '7,000 RPM'
            },
            'performance': {
                '0_60_mph': '3.3 seconds',
                'quarter_mile': '11.2 seconds',
                'top_speed': '186 mph'
            },
            'drivetrain': {
                'layout': 'Front-engine, AWD (4MATIC+)',
                'transmission': '9-speed automatic (MCT)',
                'differential': 'Drift mode with RWD'
            },
            'visual_cues': [
                'Panamericana grille',
                'AMG badges on fenders',
                'Quad exhaust tips',
                'Lower, wider stance',
                '20" AMG wheels'
            ]
        },
        
        # Audi Performance Models
        'audi_rs5': {
            'full_name': 'Audi RS5',
            'generation': 'B9 (2018+)',
            'engine': {
                'type': 'V6 Biturbo',
                'displacement': '2.9L (2,894 cc)',
                'configuration': 'EA855 engine',
                'aspiration': 'Twin-turbocharged',
                'valvetrain': 'DOHC, 24 valves'
            },
            'power': {
                'horsepower': '444 HP @ 5,700-6,700 RPM',
                'torque': '443 lb-ft @ 1,900-5,000 RPM',
                'redline': '7,000 RPM'
            },
            'performance': {
                '0_60_mph': '3.7 seconds',
                'quarter_mile': '11.9 seconds',
                'top_speed': '174 mph'
            },
            'drivetrain': {
                'layout': 'Front-engine, AWD (quattro)',
                'transmission': '8-speed automatic (tiptronic)',
                'differential': 'Sport differential'
            },
            'visual_cues': [
                'Large honeycomb grille',
                'RS badges',
                'Oval exhaust tips',
                'Wider front bumper',
                'Aggressive side skirts'
            ]
        },
        
        # Porsche Models
        'porsche_911_turbo_s': {
            'full_name': 'Porsche 911 Turbo S',
            'generation': '992 (2020+)',
            'engine': {
                'type': 'Flat-6 Twin-Turbo',
                'displacement': '3.8L (3,745 cc)',
                'configuration': 'Boxer engine',
                'aspiration': 'Twin-turbocharged with VTG',
                'valvetrain': 'DOHC, 24 valves'
            },
            'power': {
                'horsepower': '640 HP @ 6,750 RPM',
                'torque': '590 lb-ft @ 2,500-4,000 RPM',
                'redline': '7,200 RPM'
            },
            'performance': {
                '0_60_mph': '2.6 seconds',
                'quarter_mile': '10.5 seconds',
                'top_speed': '205 mph'
            },
            'drivetrain': {
                'layout': 'Rear-engine, AWD',
                'transmission': '8-speed PDK (dual-clutch)',
                'differential': 'Porsche Torque Vectoring Plus'
            },
            'visual_cues': [
                'Wide body (wider rear fenders)',
                'Active rear spoiler',
                'Center-lock wheels',
                'Turbo S badges',
                'Large air intakes'
            ]
        },
        
        # Ferrari Models
        'ferrari_f8_tributo': {
            'full_name': 'Ferrari F8 Tributo',
            'generation': '2019+',
            'engine': {
                'type': 'V8 Twin-Turbo',
                'displacement': '3.9L (3,902 cc)',
                'configuration': 'F154 engine',
                'aspiration': 'Twin-turbocharged',
                'valvetrain': 'DOHC, 32 valves'
            },
            'power': {
                'horsepower': '710 HP @ 7,000 RPM',
                'torque': '568 lb-ft @ 3,250 RPM',
                'redline': '8,000 RPM'
            },
            'performance': {
                '0_60_mph': '2.9 seconds',
                'quarter_mile': '10.4 seconds',
                'top_speed': '211 mph'
            },
            'drivetrain': {
                'layout': 'Mid-engine, RWD',
                'transmission': '7-speed dual-clutch',
                'differential': 'E-Diff3, F1-Trac'
            },
            'visual_cues': [
                'Prancing horse badge',
                'Aggressive aero design',
                'Lexan engine cover',
                'Quad taillights',
                'Large side air intakes'
            ]
        },
        
        # Tesla Models
        'tesla_model_s_plaid': {
            'full_name': 'Tesla Model S Plaid',
            'generation': '2021+',
            'engine': {
                'type': 'Electric (3 motors)',
                'displacement': 'N/A (Electric)',
                'configuration': 'Tri-motor all-wheel drive',
                'aspiration': 'N/A (Electric)',
                'valvetrain': 'N/A (Electric)'
            },
            'power': {
                'horsepower': '1,020 HP (estimated)',
                'torque': '1,050 lb-ft (estimated)',
                'redline': 'N/A (Electric)'
            },
            'performance': {
                '0_60_mph': '1.99 seconds',
                'quarter_mile': '9.23 seconds @ 155 mph',
                'top_speed': '200 mph'
            },
            'drivetrain': {
                'layout': 'Dual-motor front, single rear',
                'transmission': 'Single-speed automatic',
                'differential': 'Electronic torque vectoring'
            },
            'battery': {
                'capacity': '100 kWh',
                'range': '396 miles (EPA)',
                'charging': '250 kW Supercharging'
            },
            'visual_cues': [
                'Smooth, minimalist front (no grille)',
                'Plaid badge on trunk',
                'Carbon fiber spoiler',
                '21" Arachnid wheels',
                'Flush door handles'
            ]
        },
        
        # Dodge Performance
        'dodge_challenger_hellcat': {
            'full_name': 'Dodge Challenger SRT Hellcat',
            'generation': '2015+',
            'engine': {
                'type': 'V8 Supercharged',
                'displacement': '6.2L (6,166 cc)',
                'configuration': 'HEMI engine',
                'aspiration': 'Supercharged (IHI)',
                'valvetrain': 'OHV, 16 valves'
            },
            'power': {
                'horsepower': '717 HP @ 6,000 RPM',
                'torque': '656 lb-ft @ 4,800 RPM',
                'redline': '6,200 RPM'
            },
            'performance': {
                '0_60_mph': '3.6 seconds',
                'quarter_mile': '11.2 seconds @ 125 mph',
                'top_speed': '199 mph'
            },
            'drivetrain': {
                'layout': 'Front-engine, RWD',
                'transmission': '6-speed manual / 8-speed automatic',
                'differential': 'Limited-slip'
            },
            'visual_cues': [
                'Supercharger hood scoop',
                'Hellcat badges',
                'Wide body kit',
                'Aggressive front splitter',
                'Dual exhaust'
            ]
        },
        
        # Toyota Performance
        'toyota_supra': {
            'full_name': 'Toyota GR Supra',
            'generation': 'A90 (2020+)',
            'engine': {
                'type': 'Inline-6 Turbo (BMW B58)',
                'displacement': '3.0L (2,998 cc)',
                'configuration': 'B58 engine',
                'aspiration': 'Turbocharged',
                'valvetrain': 'DOHC, 24 valves'
            },
            'power': {
                'horsepower': '382 HP @ 5,800-6,500 RPM',
                'torque': '368 lb-ft @ 1,800-5,000 RPM',
                'redline': '7,000 RPM'
            },
            'performance': {
                '0_60_mph': '3.9 seconds',
                'quarter_mile': '12.3 seconds',
                'top_speed': '155 mph (limited)'
            },
            'drivetrain': {
                'layout': 'Front-engine, RWD',
                'transmission': '8-speed automatic',
                'differential': 'Active differential'
            },
            'visual_cues': [
                'Long hood, short deck',
                'GR badge',
                'Double-bubble roof',
                'Ducktail spoiler',
                'Large side vents'
            ]
        }
    }
    
    # Engine type identifiers from visual cues
    ENGINE_INDICATORS = {
        'hood_scoop': ['supercharged', 'turbocharged', 'performance'],
        'quad_exhaust': ['V8', 'high_performance', 'sports'],
        'dual_exhaust': ['V6', 'inline-6', 'performance'],
        'single_exhaust': ['inline-4', 'economy', 'mainstream'],
        'no_exhaust_visible': ['electric', 'hybrid'],
        'large_air_intakes': ['turbocharged', 'high_performance'],
        'rear_diffuser': ['performance', 'sports', 'supercar'],
        'side_vents': ['mid-engine', 'turbocharged', 'cooling'],
        'wide_stance': ['performance', 'sports', 'high_horsepower']
    }
    
    @classmethod
    def get_model_specs(cls, model_key: str) -> Optional[Dict]:
        """Get detailed specifications for a specific model"""
        return cls.MODEL_SPECS.get(model_key.lower().replace(' ', '_'))
    
    @classmethod
    def estimate_specs_from_brand(cls, brand: str, body_type: str, visual_cues: List[str]) -> Dict:
        """Estimate technical specifications from brand and visual cues"""
        
        specs = {
            'estimated_engine': 'Unknown',
            'estimated_horsepower': 'Unknown',
            'estimated_displacement': 'Unknown',
            'estimated_performance_tier': 'Unknown',
            'drivetrain': 'Unknown',
            'visual_performance_indicators': []
        }
        
        try:
            # Analyze visual cues for performance indicators
            performance_indicators = []
            for cue in visual_cues:
                for indicator, tags in cls.ENGINE_INDICATORS.items():
                    if any(tag in cue.lower() for tag in ['exhaust', 'scoop', 'intake', 'vent', 'diffuser', 'wide', 'stance']):
                        performance_indicators.extend(tags)
            
            specs['visual_performance_indicators'] = list(set(performance_indicators))
            
            # Brand-specific estimates
            if brand.lower() == 'bmw':
                if 'm' in str(visual_cues).lower() or 'quad' in str(visual_cues).lower():
                    specs['estimated_engine'] = 'Inline-6 Twin-Turbo or V8 Twin-Turbo'
                    specs['estimated_horsepower'] = '400-600+ HP'
                    specs['estimated_displacement'] = '3.0L - 4.4L'
                    specs['estimated_performance_tier'] = 'High Performance (M Series)'
                    specs['drivetrain'] = 'RWD or AWD (xDrive)'
                else:
                    specs['estimated_engine'] = 'Inline-4 Turbo or Inline-6'
                    specs['estimated_horsepower'] = '250-350 HP'
                    specs['estimated_displacement'] = '2.0L - 3.0L'
                    specs['estimated_performance_tier'] = 'Performance / Luxury'
                    specs['drivetrain'] = 'RWD or AWD'
            
            elif brand.lower() in ['mercedes', 'mercedes-benz']:
                if 'amg' in str(visual_cues).lower() or 'panamericana' in str(visual_cues).lower():
                    specs['estimated_engine'] = 'V6 Biturbo or V8 Biturbo'
                    specs['estimated_horsepower'] = '400-700+ HP'
                    specs['estimated_displacement'] = '3.0L - 6.0L'
                    specs['estimated_performance_tier'] = 'High Performance (AMG)'
                    specs['drivetrain'] = 'RWD or AWD (4MATIC)'
                else:
                    specs['estimated_engine'] = 'Inline-4 Turbo or V6'
                    specs['estimated_horsepower'] = '200-350 HP'
                    specs['estimated_displacement'] = '2.0L - 3.5L'
                    specs['estimated_performance_tier'] = 'Luxury / Performance'
                    specs['drivetrain'] = 'RWD or AWD'
            
            elif brand.lower() == 'audi':
                if 'rs' in str(visual_cues).lower():
                    specs['estimated_engine'] = 'V6 Biturbo or V8 TFSI'
                    specs['estimated_horsepower'] = '400-600 HP'
                    specs['estimated_displacement'] = '2.9L - 4.0L'
                    specs['estimated_performance_tier'] = 'High Performance (RS)'
                    specs['drivetrain'] = 'AWD (quattro)'
                elif 's line' in str(visual_cues).lower() or 's-line' in str(visual_cues).lower():
                    specs['estimated_engine'] = 'Inline-4 TFSI or V6 TFSI'
                    specs['estimated_horsepower'] = '300-400 HP'
                    specs['estimated_displacement'] = '2.0L - 3.0L'
                    specs['estimated_performance_tier'] = 'Performance (S Line)'
                    specs['drivetrain'] = 'AWD (quattro)'
                else:
                    specs['estimated_engine'] = 'Inline-4 TFSI'
                    specs['estimated_horsepower'] = '200-300 HP'
                    specs['estimated_displacement'] = '2.0L'
                    specs['estimated_performance_tier'] = 'Mainstream / Luxury'
                    specs['drivetrain'] = 'AWD or FWD'
            
            elif brand.lower() == 'porsche':
                if body_type == 'sports_car':
                    specs['estimated_engine'] = 'Flat-6 or Flat-6 Turbo'
                    specs['estimated_horsepower'] = '300-640 HP'
                    specs['estimated_displacement'] = '3.0L - 3.8L'
                    specs['estimated_performance_tier'] = 'Sports / Supercar'
                    specs['drivetrain'] = 'RWD or AWD'
                else:
                    specs['estimated_engine'] = 'V6 Turbo or V8 Turbo'
                    specs['estimated_horsepower'] = '300-550 HP'
                    specs['estimated_displacement'] = '2.9L - 4.0L'
                    specs['estimated_performance_tier'] = 'Performance SUV'
                    specs['drivetrain'] = 'AWD'
            
            elif brand.lower() == 'ferrari':
                specs['estimated_engine'] = 'V8 Twin-Turbo or V12'
                specs['estimated_horsepower'] = '600-800+ HP'
                specs['estimated_displacement'] = '3.9L - 6.5L'
                specs['estimated_performance_tier'] = 'Supercar'
                specs['drivetrain'] = 'RWD or AWD'
            
            elif brand.lower() == 'lamborghini':
                specs['estimated_engine'] = 'V10 or V12'
                specs['estimated_horsepower'] = '600-800+ HP'
                specs['estimated_displacement'] = '5.2L - 6.5L'
                specs['estimated_performance_tier'] = 'Supercar'
                specs['drivetrain'] = 'AWD'
            
            elif brand.lower() == 'tesla':
                specs['estimated_engine'] = 'Electric Motor (Dual or Tri-Motor)'
                specs['estimated_horsepower'] = '300-1,000+ HP'
                specs['estimated_displacement'] = 'N/A (Electric)'
                specs['estimated_performance_tier'] = 'Electric Performance'
                specs['drivetrain'] = 'AWD (Dual/Tri-Motor)'
            
            elif brand.lower() == 'dodge':
                if 'hellcat' in str(visual_cues).lower() or 'scoop' in str(visual_cues).lower():
                    specs['estimated_engine'] = 'V8 Supercharged HEMI'
                    specs['estimated_horsepower'] = '700+ HP'
                    specs['estimated_displacement'] = '6.2L - 6.4L'
                    specs['estimated_performance_tier'] = 'American Muscle / Supercar'
                    specs['drivetrain'] = 'RWD'
                else:
                    specs['estimated_engine'] = 'V6 or V8'
                    specs['estimated_horsepower'] = '300-500 HP'
                    specs['estimated_displacement'] = '3.6L - 5.7L'
                    specs['estimated_performance_tier'] = 'Performance / Muscle'
                    specs['drivetrain'] = 'RWD or AWD'
            
            elif brand.lower() in ['toyota', 'lexus']:
                if 'supra' in str(visual_cues).lower() or 'gr' in str(visual_cues).lower():
                    specs['estimated_engine'] = 'Inline-6 Turbo'
                    specs['estimated_horsepower'] = '380-400 HP'
                    specs['estimated_displacement'] = '3.0L'
                    specs['estimated_performance_tier'] = 'Sports Car'
                    specs['drivetrain'] = 'RWD'
                else:
                    specs['estimated_engine'] = 'Inline-4 or V6'
                    specs['estimated_horsepower'] = '150-300 HP'
                    specs['estimated_displacement'] = '2.0L - 3.5L'
                    specs['estimated_performance_tier'] = 'Mainstream / Reliable'
                    specs['drivetrain'] = 'FWD, RWD, or AWD'
            
            # Default estimates for other brands
            else:
                if 'performance' in str(performance_indicators):
                    specs['estimated_horsepower'] = '300-500 HP'
                    specs['estimated_performance_tier'] = 'Performance'
                elif 'sports' in str(performance_indicators):
                    specs['estimated_horsepower'] = '200-400 HP'
                    specs['estimated_performance_tier'] = 'Sport'
                else:
                    specs['estimated_horsepower'] = '150-250 HP'
                    specs['estimated_performance_tier'] = 'Mainstream'
        
        except Exception as e:
            logger.warning(f"Spec estimation failed: {e}")
        
        return specs


# Example usage
if __name__ == "__main__":
    specs_db = AutomotiveSpecsDatabase()
    
    # Get specific model specs
    m5_specs = specs_db.get_model_specs('bmw_m5')
    if m5_specs:
        print(f"\n{m5_specs['full_name']}")
        print(f"Engine: {m5_specs['engine']['type']}")
        print(f"Power: {m5_specs['power']['horsepower']}")
        print(f"0-60: {m5_specs['performance']['0_60_mph']}")
    
    # Estimate from brand and cues
    est_specs = specs_db.estimate_specs_from_brand(
        'BMW', 
        'sedan',
        ['quad exhaust', 'M badge', 'wide stance']
    )
    print(f"\nEstimated: {est_specs['estimated_horsepower']}")
