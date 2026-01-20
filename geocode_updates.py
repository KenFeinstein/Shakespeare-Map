
# Lookup coords for our new list
import json

with open("locations_final.json", 'r') as f:
    data = json.load(f)

# Basic dictionary of European/Classical coords (approximate)
coords_db = {
    "France": [46.2, 2.2], "England": [52.3, -1.5], "Spain": [40.4, -3.7], "Italy": [41.8, 12.5], "Germany": [51.1, 10.4], 
    "Greece": [39.0, 22.0], "Turkey": [38.9, 35.2], "Egypt": [26.8, 30.8], "Syria": [34.8, 38.9], "Wales": [52.1, -3.7], 
    "Scotland": [56.4, -4.2], "Ireland": [53.1, -7.6], "Portugal": [39.3, -8.2], 
    "Denmark": [56.2, 9.5], "Norway": [60.4, 8.4], "Sweden": [60.1, 18.6], "Poland": [51.9, 19.1], "Austria": [47.5, 14.5], 
    "Hungary": [47.1, 19.5], "Bohemia": [49.8, 15.0], "Sicily": [37.5, 14.0], "Crete": [35.2, 24.9], "Cyprus": [35.1, 33.4], 
    "Rhodes": [36.4, 28.2], "Malta": [35.9, 14.3], "Sardinia": [40.1, 9.0], "Corsica": [42.0, 9.0],
    "Brittany": [48.2, -2.9], "Normandy": [49.0, 0.0], "Picardy": [49.5, 2.5], "Burgundy": [47.0, 4.5], "Aquitaine": [44.5, -0.5], 
    "Champagne": [49.0, 4.0], "Flanders": [51.0, 3.5], "Brabant": [50.8, 4.5], "Holland": [52.0, 5.0], 
    "Tuscany": [43.5, 11.0], "Lombardy": [45.5, 10.0], "Naples": [40.8, 14.2], "Milan": [45.4, 9.1], "Venice": [45.4, 12.3], 
    "Genoa": [44.4, 8.9], "Mantua": [45.1, 10.7], "Padua": [45.4, 11.8], "Verona": [45.4, 10.9], "Florence": [43.7, 11.2], 
    "Rome": [41.9, 12.4], "Parma": [44.8, 10.3], "Modena": [44.6, 10.9], "Ferrara": [44.8, 11.6],
    "Calais": [50.9, 1.8], "Agincourt": [50.4, 2.1], "Harfleur": [49.5, 0.2], "Rouen": [49.4, 1.0], "Orleans": [47.9, 1.9], 
    "Bordeaux": [44.8, -0.5], "Poitiers": [46.5, 0.3], "Tours": [47.3, 0.6], "Angiers": [47.4, -0.5], "Paris": [48.8, 2.3], 
    "Marseilles": [43.2, 5.3], "Lyon": [45.7, 4.8],
    "London": [51.5, -0.1], "Westminster": [51.4, -0.1], "Windsor": [51.4, -0.6], "Tower": [51.5, -0.07], 
    "Eastcheap": [51.5, -0.08], "Gadshill": [51.4, 0.4], "Warkworth": [55.3, -1.6], "Shrewsbury": [52.7, -2.7], 
    "Coventry": [52.4, -1.5], "Oxford": [51.7, -1.2], "Cambridge": [52.2, 0.1], "York": [53.9, -1.0],
    "Gloucester": [51.8, -2.2], "Hereford": [52.0, -2.7], "Bristol": [51.4, -2.5], "Dover": [51.1, 1.3], 
    "Canterbury": [51.2, 1.0], "Rochester": [51.3, 0.5], "Southampton": [50.9, -1.4], "Exeter": [50.7, -3.5], 
    "Plymouth": [50.3, -4.1], "Cornwall": [50.4, -4.8], "Kent": [51.2, 0.7],
    "Northumberland": [55.3, -1.9], "Cumberland": [54.5, -3.0], "Westmoreland": [54.5, -2.5], 
    "Lancashire": [53.8, -2.6], "Yorkshire": [54.0, -1.0], "Lincoln": [53.2, -0.5], "Norfolk": [52.6, 1.0], 
    "Suffolk": [52.2, 1.0], "Essex": [51.8, 0.5], "Sussex": [50.9, 0.0],
    "Inverness": [57.4, -4.2], "Fife": [56.2, -3.1], "Dunsinane": [56.4, -3.2], "Birnam": [56.5, -3.5], 
    "Cawdor": [57.5, -3.9], "Glamis": [56.6, -3.0], "Forres": [57.6, -3.6],
    "Elsinore": [56.0, 12.6], "Wittenberg": [51.8, 12.6],
    "Vienna": [48.2, 16.3], "Prague": [50.0, 14.4],
    "Troy": [39.9, 26.2], "Carthage": [36.8, 10.3], "Tyre": [33.2, 35.2], "Antioch": [36.2, 36.1], 
    "Tarsus": [36.9, 34.8], "Pentapolis": [32.0, 20.0], "Mytilene": [39.1, 26.5], "Ephesus": [37.9, 27.3], 
    "Sardis": [38.4, 28.0], "Philippi": [41.0, 24.3], "Alexandria": [31.2, 29.9],
    "Jerusalem": [31.7, 35.2], "Antium": [41.4, 12.6], "Corioli": [41.6, 12.7], "Actium": [38.9, 20.7],
    "Navarre": [42.8, -1.6], "Aragon": [41.5, -0.6], "Castile": [42.0, -4.0], 
    "Illyria": [41.3, 19.4], "Messina": [38.1, 15.5], "Syracuse": [37.0, 15.2], "Epidamnum": [41.3, 19.4]
}

for loc in data:
    if 'coordinates' not in loc or not loc['coordinates']:
        name = loc['name'].strip()
        # Try exact match
        if name in coords_db:
            loc['coordinates'] = {"latitude": coords_db[name][0], "longitude": coords_db[name][1]}
        else:
            # Fallback for some aliases
            pass

# Filter out locations without coordinates or quotes? 
# Maybe allow locations with quotes but no coords to just list? No, map needs coords.
# Filter valid only
final_data = [d for d in data if 'coordinates' in d and d['coordinates'] and len(d.get('quotes', [])) > 0]

print(f"Total locations with quotes and coords: {len(final_data)}")

with open("locations_final.json", 'w') as f:
    json.dump(final_data, f, indent=2)
