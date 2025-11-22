# shark_data.py

# Data structure to populate the Shark database table on first run
SHARK_DATA = [
    {
        'name': 'Great White Shark',
        'scientific_name': 'Carcharodon carcharias',
        'family': 'Lamnidae',
        'max_size_meters': 6,
        'max_weight_kg': 2268,
        'diet': 'Fish, seals, dolphins, seabirds',
        'habitat': 'Coastal and offshore waters worldwide',
        'status': 'Vulnerable',
        'fact': 'A Great White Shark can swim at bursts of over 56 kilometers per hour (35 mph).',
        'image_url_path': 'Sharks/GreatWhiteShark.png'
    },
    {
        'name': 'Tiger Shark',
        'scientific_name': 'Galeocerdo cuvier',
        'family': 'Carcharhinidae',
        'max_size_meters': 5.5,
        'max_weight_kg': 1500,
        'diet': 'Fish, seals, birds, squid, turtles, sea snakes',
        'habitat': 'Tropical and temperate oceans',
        'status': 'Near Threatened',
        'fact': 'Tiger sharks are true scavengers and possess a remarkable sense of smell and sight, allowing them to hunt effectively even in murky water.',
        'image_url_path': 'Sharks/Tiger.jpg'
    },
    # ----------------------------------------------------------------
    # **ADD THE REMAINING 9 SHARK DICTIONARIES HERE**
    # ----------------------------------------------------------------
    {
        'name': 'Oceanic Whitetip Shark',
        'scientific_name': 'Carcharhinus longimanus',
        'family': 'Carcharhinidae',
        'max_size_meters': 4,
        'max_weight_kg': 167,
        'diet': 'Bony fish, squid, turtles, carrion',
        'habitat': 'Deep, open ocean, far from coastlines',
        'status': 'Critically Endangered',
        'fact': 'This species is instantly recognizable by the white tips on its dorsal, pectoral, and caudal fins, which contrast sharply with its grayish body.',
        'image_url_path': 'Sharks/Oceanic.jpg'
    }
]