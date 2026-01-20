#!/usr/bin/env python3
"""
Shakespeare's World - Comprehensive Location Extractor v2
- Case-sensitive matching (capitalized words only)
- Extensive character name blacklist
- 400+ location candidates
- Improved Act/Scene detection
"""

import json
import os
import re
import glob

# Paths
CORPUS_DIR = "/Users/kenf/Database/Pervez Database/Shakespeare-Corpus/shakespeares-works_TXT_FolgerShakespeare"
OUTPUT_JSON = "/Users/kenf/Database/Shakespeare-Map/locations_final.json"
OUTPUT_JS = "/Users/kenf/Database/Shakespeare-Map/locations_data.js"

# ============================================================
# CHARACTER NAMES TO EXCLUDE (extensive list)
# ============================================================
CHARACTER_NAMES = {
    # Nobles by title (these are character names, not places)
    "Gloucester", "York", "Warwick", "Suffolk", "Norfolk", "Exeter", "Kent",
    "Cornwall", "Northumberland", "Cumberland", "Westmoreland", "Lancaster",
    "Burgundy", "Clarence", "Richmond", "Derby", "Oxford", "Cambridge",
    "Salisbury", "Worcester", "Somerset", "Buckingham", "Bedford", "Pembroke",
    "Hastings", "Stanley", "Berkeley", "Douglas", "Ross", "Lennox", "Angus",
    "Menteith", "Caithness", "Orleans", "Bourbon", "Rivers", "Grey", "Dorset",
    "Surrey", "Hereford", "Mowbray", "Aumerle", "Montague", "Capulet",
    
    # Scottish nobles (Macbeth)
    "Fleance", "Donalbain", "Malcolm", "Duncan", "Siward", "Macduff", "Banquo",
    
    # French characters (Henry plays)
    "Rambures", "Grandpre", "Beaumont", "Chatillon", "Melun",
    
    # Roman/Classical characters
    "Brutus", "Cassius", "Caesar", "Antony", "Lepidus", "Octavius",
    "Coriolanus", "Titus", "Marcus", "Lucius", "Aaron", "Tamora",
    "Timon", "Alcibiades", "Apemantus",
    
    # Greek characters (Troilus)
    "Ajax", "Achilles", "Hector", "Paris", "Priam", "Aeneas", "Ulysses",
    "Nestor", "Agamemnon", "Menelaus", "Patroclus", "Thersites", "Pandarus",
    "Troilus", "Cressida", "Cassandra", "Helen", "Andromache",
    
    # Other character names that might match places
    "Florence", "Marina", "Viola", "Olivia", "Sebastian", "Antonio",
    "Valentine", "Proteus", "Julia", "Silvia", "Rosalind", "Celia",
    "Orlando", "Duke", "Prince", "King", "Queen", "Lord", "Lady",
    "Shepherd", "Clown", "Fool", "Servant", "Messenger", "Captain",
    "Soldier", "Officer", "Gentleman", "Attendant", "Guard",
    
    # More nobles
    "Northumberland", "Westmorland", "Mortimer", "Percy", "Hotspur",
    "Glendower", "Vernon", "Scroop", "Blunt", "Bardolph", "Poins",
    "Falstaff", "Pistol", "Nym", "Quickly", "Shallow", "Silence",
    
    # Various
    "Ariel", "Prospero", "Miranda", "Caliban", "Ferdinand", "Gonzalo",
    "Hamlet", "Horatio", "Laertes", "Ophelia", "Polonius", "Claudius",
    "Gertrude", "Fortinbras", "Osric", "Rosencrantz", "Guildenstern",
    "Othello", "Iago", "Desdemona", "Cassio", "Emilia", "Bianca", "Brabantio",
    "Roderigo", "Montano", "Lodovico", "Gratiano",
    "Lear", "Cordelia", "Goneril", "Regan", "Edgar", "Edmund", "Gloucester",
    "Macbeth", "Banquo", "Macduff", "Lennox", "Ross", "Malcolm", "Donalbain",
    "Shylock", "Portia", "Bassanio", "Nerissa", "Jessica", "Lorenzo",
    "Romeo", "Juliet", "Mercutio", "Benvolio", "Tybalt", "Friar", "Nurse",
    "Oberon", "Titania", "Puck", "Bottom", "Quince", "Flute", "Snout",
    "Hermia", "Helena", "Lysander", "Demetrius",
    "Petruchio", "Katharina", "Bianca", "Baptista", "Lucentio", "Hortensio",
    "Beatrice", "Benedick", "Hero", "Claudio", "Leonato", "Don", "Pedro",
}

# ============================================================
# COMPREHENSIVE LOCATION DATABASE (400+ locations)
# ============================================================
LOCATION_DATABASE = {
    # === ITALY ===
    "Venice": {"lat": 45.4408, "lon": 12.3155, "notes": "Setting of Merchant of Venice and Othello"},
    "Verona": {"lat": 45.4384, "lon": 10.9916, "notes": "Setting of Romeo and Juliet"},
    "Rome": {"lat": 41.9028, "lon": 12.4964, "notes": "Setting of Julius Caesar, Coriolanus, Titus Andronicus"},
    "Milan": {"lat": 45.4642, "lon": 9.1900, "notes": "Duchy in The Tempest"},
    "Naples": {"lat": 40.8518, "lon": 14.2681, "notes": "Kingdom in The Tempest"},
    "Padua": {"lat": 45.4064, "lon": 11.8768, "notes": "Setting of Taming of the Shrew"},
    "Mantua": {"lat": 45.1564, "lon": 10.7914, "notes": "Romeo's exile in Romeo and Juliet"},
    "Messina": {"lat": 38.1938, "lon": 15.5540, "notes": "Setting of Much Ado About Nothing"},
    "Sicily": {"lat": 37.5994, "lon": 14.0154, "notes": "Setting in The Winter's Tale"},
    "Genoa": {"lat": 44.4056, "lon": 8.9463, "notes": "Referenced in Othello"},
    "Florence": {"lat": 43.7696, "lon": 11.2558, "notes": "Florentine city"},
    "Pisa": {"lat": 43.7228, "lon": 10.4017, "notes": "Italian city"},
    "Ravenna": {"lat": 44.4184, "lon": 12.2035, "notes": "City in Romagna"},
    "Bologna": {"lat": 44.4949, "lon": 11.3426, "notes": "University city"},
    "Ferrara": {"lat": 44.8378, "lon": 11.6199, "notes": "Renaissance court"},
    "Modena": {"lat": 44.6471, "lon": 10.9252, "notes": "Emilian city"},
    "Parma": {"lat": 44.8015, "lon": 10.3279, "notes": "Italian city"},
    "Turin": {"lat": 45.0703, "lon": 7.6869, "notes": "Piedmont capital"},
    "Bergamo": {"lat": 45.6983, "lon": 9.6773, "notes": "Lombardy city"},
    "Brescia": {"lat": 45.5416, "lon": 10.2118, "notes": "Lombardy city"},
    "Sardinia": {"lat": 40.1209, "lon": 9.0129, "notes": "Mediterranean island"},
    "Corsica": {"lat": 42.0396, "lon": 9.0129, "notes": "Mediterranean island"},
    "Antium": {"lat": 41.4479, "lon": 12.6290, "notes": "Coriolanus' refuge"},
    "Corioli": {"lat": 41.6500, "lon": 12.7500, "notes": "Volscian city"},
    "Capua": {"lat": 41.1069, "lon": 14.2128, "notes": "Ancient Italian city"},
    "Rimini": {"lat": 44.0678, "lon": 12.5695, "notes": "Adriatic city"},
    "Siena": {"lat": 43.3188, "lon": 11.3308, "notes": "Tuscan city"},
    "Lucca": {"lat": 43.8430, "lon": 10.5050, "notes": "Tuscan city"},
    "Arezzo": {"lat": 43.4633, "lon": 11.8797, "notes": "Tuscan city"},
    "Perugia": {"lat": 43.1107, "lon": 12.3908, "notes": "Umbrian city"},
    "Ancona": {"lat": 43.6158, "lon": 13.5189, "notes": "Adriatic port"},
    "Bari": {"lat": 41.1171, "lon": 16.8719, "notes": "Apulian port"},
    "Brindisi": {"lat": 40.6327, "lon": 17.9419, "notes": "Adriatic port"},
    "Taranto": {"lat": 40.4644, "lon": 17.2470, "notes": "Southern Italian city"},
    "Palermo": {"lat": 38.1157, "lon": 13.3615, "notes": "Sicilian capital"},
    "Catania": {"lat": 37.5079, "lon": 15.0830, "notes": "Sicilian city"},
    "Urbino": {"lat": 43.7262, "lon": 12.6366, "notes": "Renaissance court"},
    "Treviso": {"lat": 45.6669, "lon": 12.2430, "notes": "Venetian city"},
    "Vicenza": {"lat": 45.5455, "lon": 11.5354, "notes": "Venetian city"},
    "Spoleto": {"lat": 42.7306, "lon": 12.7378, "notes": "Umbrian city"},
    "Assisi": {"lat": 43.0707, "lon": 12.6196, "notes": "Umbrian town"},
    "Orvieto": {"lat": 42.7186, "lon": 12.1108, "notes": "Umbrian city"},
    "Amalfi": {"lat": 40.6340, "lon": 14.6027, "notes": "Coastal town"},
    "Sorrento": {"lat": 40.6263, "lon": 14.3758, "notes": "Bay of Naples"},
    "Pompeii": {"lat": 40.7462, "lon": 14.4989, "notes": "Ancient Roman city"},
    "Herculaneum": {"lat": 40.8059, "lon": 14.3478, "notes": "Ancient city"},
    "Reggio": {"lat": 38.1147, "lon": 15.6496, "notes": "Calabrian city"},
    "Syracuse": {"lat": 37.0755, "lon": 15.2866, "notes": "Comedy of Errors"},
    "Agrigento": {"lat": 37.3111, "lon": 13.5765, "notes": "Sicilian city"},
    

    # === FRANCE ===
    "France": {"lat": 46.2276, "lon": 2.2137, "notes": "Kingdom, major in history plays"},
    "Paris": {"lat": 48.8566, "lon": 2.3522, "notes": "French capital"},
    "Calais": {"lat": 50.9513, "lon": 1.8587, "notes": "English-held port, Henry V"},
    "Agincourt": {"lat": 50.4630, "lon": 2.1384, "notes": "Site of Henry V's victory"},
    "Harfleur": {"lat": 49.5100, "lon": 0.2000, "notes": "'Once more unto the breach' - Henry V"},
    "Rouen": {"lat": 49.4432, "lon": 1.0993, "notes": "Norman capital"},
    "Bordeaux": {"lat": 44.8378, "lon": -0.5792, "notes": "Major port city"},
    "Marseilles": {"lat": 43.2965, "lon": 5.3698, "notes": "Mediterranean port"},
    "Lyon": {"lat": 45.7640, "lon": 4.8357, "notes": "Major French city"},
    "Tours": {"lat": 47.3941, "lon": 0.6848, "notes": "Loire Valley city"},
    "Angiers": {"lat": 47.4784, "lon": -0.5632, "notes": "Anjou capital, King John"},
    "Poitiers": {"lat": 46.5802, "lon": 0.3404, "notes": "Site of English victory"},
    "Normandy": {"lat": 49.1829, "lon": -0.3707, "notes": "French region"},
    "Brittany": {"lat": 48.2020, "lon": -2.9326, "notes": "French duchy"},
    "Picardy": {"lat": 49.8941, "lon": 2.2958, "notes": "Northern region"},
    "Champagne": {"lat": 48.9575, "lon": 4.3638, "notes": "French region"},
    "Aquitaine": {"lat": 44.8378, "lon": -0.5792, "notes": "Southwestern France"},
    "Provence": {"lat": 43.9352, "lon": 6.0679, "notes": "Southern region"},
    "Roussillon": {"lat": 43.9031, "lon": 5.2936, "notes": "Setting of All's Well"},
    "Gascony": {"lat": 43.7000, "lon": 0.0000, "notes": "Southwestern region"},
    "Anjou": {"lat": 47.4784, "lon": -0.5632, "notes": "French duchy"},
    "Touraine": {"lat": 47.3941, "lon": 0.6848, "notes": "Loire region"},
    "Maine": {"lat": 48.0000, "lon": -0.2000, "notes": "French province"},
    "Rheims": {"lat": 49.2583, "lon": 4.0317, "notes": "Coronation city"},
    "Amiens": {"lat": 49.8941, "lon": 2.2958, "notes": "Picardy city"},
    "Dijon": {"lat": 47.3220, "lon": 5.0415, "notes": "Burgundy capital"},
    "Avignon": {"lat": 43.9493, "lon": 4.8055, "notes": "Papal city"},
    "Nantes": {"lat": 47.2184, "lon": -1.5536, "notes": "Brittany city"},
    "Toulouse": {"lat": 43.6047, "lon": 1.4442, "notes": "Occitan city"},
    "Montpellier": {"lat": 43.6108, "lon": 3.8767, "notes": "Southern city"},
    "Nice": {"lat": 43.7102, "lon": 7.2620, "notes": "Mediterranean city"},
    "Grenoble": {"lat": 45.1885, "lon": 5.7245, "notes": "Alpine city"},
    "Strasbourg": {"lat": 48.5734, "lon": 7.7521, "notes": "Alsatian city"},
    
    # === ENGLAND ===
    "England": {"lat": 52.3555, "lon": -1.1743, "notes": "Kingdom, central to histories"},
    "London": {"lat": 51.5074, "lon": -0.1278, "notes": "Capital city"},
    "Westminster": {"lat": 51.4975, "lon": -0.1357, "notes": "Royal palace and abbey"},
    "Windsor": {"lat": 51.4816, "lon": -0.6044, "notes": "Setting of Merry Wives"},
    "Tower": {"lat": 51.5081, "lon": -0.0759, "notes": "Tower of London, prison"},
    "Eastcheap": {"lat": 51.5100, "lon": -0.0833, "notes": "Falstaff's haunts"},
    "Southampton": {"lat": 50.9097, "lon": -1.4044, "notes": "Port city, Henry V"},
    "Dover": {"lat": 51.1279, "lon": 1.3134, "notes": "White cliffs, King Lear"},
    "Canterbury": {"lat": 51.2802, "lon": 1.0789, "notes": "Cathedral city"},
    "Coventry": {"lat": 52.4068, "lon": -1.5197, "notes": "Midlands city"},
    "Bristol": {"lat": 51.4545, "lon": -2.5879, "notes": "Western port city"},
    "Shrewsbury": {"lat": 52.7077, "lon": -2.7540, "notes": "Battle site, Henry IV"},
    "Plymouth": {"lat": 50.3755, "lon": -4.1427, "notes": "Naval port"},
    "Rochester": {"lat": 51.3884, "lon": 0.5045, "notes": "Kentish city"},
    "Lincoln": {"lat": 53.2307, "lon": -0.5406, "notes": "Cathedral city"},
    "Gadshill": {"lat": 51.3667, "lon": 0.3833, "notes": "Robbery site in Henry IV"},
    "Warkworth": {"lat": 55.3456, "lon": -1.6108, "notes": "Percy castle"},
    "Stratford": {"lat": 52.1917, "lon": -1.7083, "notes": "Shakespeare's birthplace"},
    "Leicester": {"lat": 52.6369, "lon": -1.1398, "notes": "Midlands city"},
    "Nottingham": {"lat": 52.9548, "lon": -1.1581, "notes": "Robin Hood's city"},
    "Ludlow": {"lat": 52.3676, "lon": -2.7178, "notes": "Welsh Marches castle"},
    "Tewkesbury": {"lat": 51.9927, "lon": -2.1588, "notes": "Battle site, Henry VI"},
    "Barnet": {"lat": 51.6517, "lon": -0.2021, "notes": "Battle site, Henry VI"},
    "Bosworth": {"lat": 52.6086, "lon": -1.4125, "notes": "Richard III's final battle"},
    "Towton": {"lat": 53.8333, "lon": -1.2667, "notes": "Bloodiest battle"},
    "St Albans": {"lat": 51.7520, "lon": -0.3360, "notes": "Two battles site"},
    "Pomfret": {"lat": 53.6910, "lon": -1.3095, "notes": "Richard II dies here"},
    "Flint": {"lat": 53.2478, "lon": -3.1348, "notes": "Richard II captured"},
    "Kenilworth": {"lat": 52.3444, "lon": -1.5838, "notes": "Famous castle"},
    "Ely": {"lat": 52.3994, "lon": 0.2622, "notes": "Cathedral city"},
    "Durham": {"lat": 54.7761, "lon": -1.5733, "notes": "Cathedral city"},
    "Newcastle": {"lat": 54.9783, "lon": -1.6178, "notes": "Northern city"},
    "Hull": {"lat": 53.7457, "lon": -0.3367, "notes": "Port city"},
    "Chester": {"lat": 53.1930, "lon": -2.8931, "notes": "Roman city"},
    "Bath": {"lat": 51.3811, "lon": -2.3590, "notes": "Roman spa city"},
    "Gloucester": {"lat": 51.8642, "lon": -2.2382, "notes": "Western city"},
    "Worcester": {"lat": 52.1920, "lon": -2.2216, "notes": "Cathedral city"},
    "Hereford": {"lat": 52.0565, "lon": -2.7160, "notes": "Welsh border city"},
    "Norwich": {"lat": 52.6309, "lon": 1.2974, "notes": "East Anglian city"},
    "York": {"lat": 53.9600, "lon": -1.0873, "notes": "Northern capital, Wars of the Roses"},
    "Lancaster": {"lat": 54.0466, "lon": -2.8007, "notes": "Royal House seat"},
    "Manchester": {"lat": 53.4808, "lon": -2.2426, "notes": "Northern city"},
    "Leeds": {"lat": 53.8008, "lon": -1.5491, "notes": "Yorkshire city"},
    "Sheffield": {"lat": 53.3811, "lon": -1.4701, "notes": "Yorkshire city"},
    "Brighton": {"lat": 50.8225, "lon": -0.1372, "notes": "Coastal city"},
    "Reading": {"lat": 51.4543, "lon": -0.9781, "notes": "Berkshire town"},
    "Northampton": {"lat": 52.2405, "lon": -0.9027, "notes": "Midlands town"},
    "Bedford": {"lat": 52.1356, "lon": -0.4685, "notes": "Duke of Bedford"},
    "Peterborough": {"lat": 52.5695, "lon": -0.2405, "notes": "Cathedral city"},
    # More English places found in corpus
    "Oxford": {"lat": 51.7520, "lon": -1.2577, "notes": "University city"},
    "Cambridge": {"lat": 52.2053, "lon": 0.1218, "notes": "University city"},
    "Salisbury": {"lat": 51.0688, "lon": -1.7948, "notes": "Cathedral city"},
    "Stafford": {"lat": 52.8065, "lon": -2.1170, "notes": "Staffordshire"},
    "Rutland": {"lat": 52.6583, "lon": -0.6396, "notes": "Smallest county"},
    "Berkeley": {"lat": 51.6893, "lon": -2.4586, "notes": "Castle"},
    "Berwick": {"lat": 55.7700, "lon": -2.0014, "notes": "Border town"},
    "Cobham": {"lat": 51.3280, "lon": -0.4090, "notes": "Surrey village"},
    "Eltham": {"lat": 51.4503, "lon": 0.0537, "notes": "Royal palace"},
    "Eton": {"lat": 51.4891, "lon": -0.6093, "notes": "College town"},
    "Guilford": {"lat": 51.2362, "lon": -0.5704, "notes": "Surrey town"},
    "Langley": {"lat": 51.5076, "lon": -0.5413, "notes": "Royal palace"},
    "Masham": {"lat": 54.2219, "lon": -1.6555, "notes": "Yorkshire town"},
    "Wiltshire": {"lat": 51.3492, "lon": -1.9927, "notes": "County"},
    "Gloucestershire": {"lat": 51.8642, "lon": -2.2382, "notes": "County"},
    "Warwickshire": {"lat": 52.2814, "lon": -1.5849, "notes": "County"},
    "Eringham": {"lat": 52.9548, "lon": 1.2974, "notes": "Norfolk area"},
    "Exton": {"lat": 52.6947, "lon": -0.6417, "notes": "Rutland village"},
    "Briton": {"lat": 52.3555, "lon": -1.1743, "notes": "British person/place"},
    "Chartham": {"lat": 51.2500, "lon": 1.0167, "notes": "Kent village"},
    "Clifton": {"lat": 51.4545, "lon": -2.6214, "notes": "Bristol area"},
    

    # === SCOTLAND ===
    "Scotland": {"lat": 56.4907, "lon": -4.2026, "notes": "Setting of Macbeth"},
    "Inverness": {"lat": 57.4791, "lon": -4.2240, "notes": "Macbeth's castle"},
    "Fife": {"lat": 56.2082, "lon": -3.1495, "notes": "Macduff's region"},
    "Dunsinane": {"lat": 56.5200, "lon": -3.3100, "notes": "Macbeth's stronghold"},
    "Birnam": {"lat": 56.5561, "lon": -3.5672, "notes": "Birnam Wood prophecy"},
    "Cawdor": {"lat": 57.5167, "lon": -3.9333, "notes": "Thane of Cawdor"},
    "Glamis": {"lat": 56.6167, "lon": -3.0167, "notes": "Macbeth's title"},
    "Forres": {"lat": 57.6094, "lon": -3.6204, "notes": "Witch meeting"},
    "Scone": {"lat": 56.4194, "lon": -3.4306, "notes": "Coronation site"},
    "Edinburgh": {"lat": 55.9533, "lon": -3.1883, "notes": "Scottish capital"},
    "Perth": {"lat": 56.3950, "lon": -3.4308, "notes": "Scottish city"},
    "Stirling": {"lat": 56.1165, "lon": -3.9369, "notes": "Strategic fortress"},
    "Aberdeen": {"lat": 57.1497, "lon": -2.0943, "notes": "Northeastern city"},
    "Glasgow": {"lat": 55.8642, "lon": -4.2518, "notes": "Western city"},
    "Dundee": {"lat": 56.4620, "lon": -2.9707, "notes": "Eastern city"},
    
    # === WALES ===
    "Wales": {"lat": 52.1307, "lon": -3.7837, "notes": "Principality"},
    "Milford": {"lat": 51.7128, "lon": -5.0416, "notes": "Milford Haven, Cymbeline"},
    "Cardigan": {"lat": 52.0838, "lon": -4.6596, "notes": "Welsh town"},
    "Pembroke": {"lat": 51.6753, "lon": -4.9158, "notes": "Welsh castle"},
    "Harlech": {"lat": 52.8600, "lon": -4.1094, "notes": "Famous castle"},
    "Caernarfon": {"lat": 53.1394, "lon": -4.2755, "notes": "Royal castle"},
    "Swansea": {"lat": 51.6214, "lon": -3.9436, "notes": "Welsh city"},
    "Cardiff": {"lat": 51.4816, "lon": -3.1791, "notes": "Welsh capital"},
    
    # === IRELAND ===
    "Ireland": {"lat": 53.1424, "lon": -7.6921, "notes": "Island kingdom"},
    "Dublin": {"lat": 53.3498, "lon": -6.2603, "notes": "Irish capital"},
    "Cork": {"lat": 51.8985, "lon": -8.4756, "notes": "Southern city"},
    "Galway": {"lat": 53.2707, "lon": -9.0568, "notes": "Western city"},
    "Limerick": {"lat": 52.6638, "lon": -8.6267, "notes": "Shannon city"},
    "Waterford": {"lat": 52.2593, "lon": -7.1101, "notes": "Viking city"},
    
    # === DENMARK AND SCANDINAVIA ===
    "Denmark": {"lat": 56.2639, "lon": 9.5018, "notes": "Setting of Hamlet"},
    "Elsinore": {"lat": 56.0361, "lon": 12.6136, "notes": "Kronborg Castle, Hamlet"},
    "Norway": {"lat": 60.4720, "lon": 8.4689, "notes": "Fortinbras' land"},
    "Sweden": {"lat": 60.1282, "lon": 18.6435, "notes": "Scandinavian kingdom"},
    "Copenhagen": {"lat": 55.6761, "lon": 12.5683, "notes": "Danish capital"},
    "Oslo": {"lat": 59.9139, "lon": 10.7522, "notes": "Norwegian capital"},
    "Stockholm": {"lat": 59.3293, "lon": 18.0686, "notes": "Swedish capital"},
    

    # === GERMANY AND CENTRAL EUROPE ===
    "Germany": {"lat": 51.1657, "lon": 10.4515, "notes": "Holy Roman Empire"},
    "Wittenberg": {"lat": 51.8663, "lon": 12.6486, "notes": "Hamlet's university"},
    "Vienna": {"lat": 48.2082, "lon": 16.3738, "notes": "Setting of Measure for Measure"},
    "Bohemia": {"lat": 50.0755, "lon": 14.4378, "notes": "Winter's Tale (with seacoast)"},
    "Prague": {"lat": 50.0755, "lon": 14.4378, "notes": "Bohemian capital"},
    "Austria": {"lat": 47.5162, "lon": 14.5501, "notes": "Habsburg territory"},
    "Hungary": {"lat": 47.1625, "lon": 19.5033, "notes": "Kingdom"},
    "Poland": {"lat": 51.9194, "lon": 19.1451, "notes": "Kingdom"},
    "Saxony": {"lat": 51.1045, "lon": 13.2017, "notes": "German region"},
    "Bavaria": {"lat": 48.7904, "lon": 11.4979, "notes": "German region"},
    "Prussia": {"lat": 52.5200, "lon": 13.4050, "notes": "German state"},
    "Berlin": {"lat": 52.5200, "lon": 13.4050, "notes": "Prussian capital"},
    "Munich": {"lat": 48.1351, "lon": 11.5820, "notes": "Bavarian capital"},
    "Frankfurt": {"lat": 50.1109, "lon": 8.6821, "notes": "Imperial city"},
    "Hamburg": {"lat": 53.5511, "lon": 9.9937, "notes": "Hanseatic city"},
    "Cologne": {"lat": 50.9375, "lon": 6.9603, "notes": "Rhineland city"},
    "Nuremberg": {"lat": 49.4521, "lon": 11.0767, "notes": "Imperial city"},
    "Augsburg": {"lat": 48.3705, "lon": 10.8978, "notes": "Banking city"},
    "Leipzig": {"lat": 51.3397, "lon": 12.3731, "notes": "Saxon city"},
    "Dresden": {"lat": 51.0504, "lon": 13.7373, "notes": "Saxon capital"},
    "Heidelberg": {"lat": 49.3988, "lon": 8.6724, "notes": "University city"},
    "Salzburg": {"lat": 47.8095, "lon": 13.0550, "notes": "Austrian city"},
    "Innsbruck": {"lat": 47.2692, "lon": 11.4041, "notes": "Tyrolean capital"},
    "Budapest": {"lat": 47.4979, "lon": 19.0402, "notes": "Hungarian capital"},
    "Krakow": {"lat": 50.0647, "lon": 19.9450, "notes": "Polish city"},
    "Warsaw": {"lat": 52.2297, "lon": 21.0122, "notes": "Polish capital"},
    
    # === LOW COUNTRIES ===
    "Flanders": {"lat": 51.0543, "lon": 3.7174, "notes": "Flemish region"},
    "Brabant": {"lat": 51.4167, "lon": 4.4500, "notes": "Duchy"},
    "Holland": {"lat": 52.1326, "lon": 5.2913, "notes": "Dutch province"},
    "Antwerp": {"lat": 51.2194, "lon": 4.4025, "notes": "Flemish port"},
    "Brussels": {"lat": 50.8503, "lon": 4.3517, "notes": "Brabant capital"},
    "Amsterdam": {"lat": 52.3676, "lon": 4.9041, "notes": "Dutch capital"},
    "Rotterdam": {"lat": 51.9244, "lon": 4.4777, "notes": "Dutch port"},
    "Ghent": {"lat": 51.0543, "lon": 3.7174, "notes": "Flemish city"},
    "Bruges": {"lat": 51.2093, "lon": 3.2247, "notes": "Flemish city"},
    "Liege": {"lat": 50.6292, "lon": 5.5797, "notes": "Walloon city"},
    "Luxembourg": {"lat": 49.6116, "lon": 6.1319, "notes": "Duchy"},
    
    # === SPAIN AND PORTUGAL ===
    "Spain": {"lat": 40.4637, "lon": -3.7492, "notes": "Kingdom"},
    "Navarre": {"lat": 42.8169, "lon": -1.6432, "notes": "Setting of Love's Labour's Lost"},
    "Aragon": {"lat": 41.5976, "lon": -0.9057, "notes": "Spanish kingdom"},
    "Castile": {"lat": 41.3830, "lon": -3.3680, "notes": "Spanish kingdom"},
    "Portugal": {"lat": 39.3999, "lon": -8.2245, "notes": "Kingdom"},
    "Seville": {"lat": 37.3891, "lon": -5.9845, "notes": "Andalusian city"},
    "Barcelona": {"lat": 41.3851, "lon": 2.1734, "notes": "Catalan city"},
    "Toledo": {"lat": 39.8628, "lon": -4.0273, "notes": "Historic city"},
    "Granada": {"lat": 37.1773, "lon": -3.5986, "notes": "Moorish city"},
    "Lisbon": {"lat": 38.7223, "lon": -9.1393, "notes": "Portuguese capital"},
    "Madrid": {"lat": 40.4168, "lon": -3.7038, "notes": "Spanish capital"},
    "Valencia": {"lat": 39.4699, "lon": -0.3763, "notes": "Eastern city"},
    "Cordoba": {"lat": 37.8882, "lon": -4.7794, "notes": "Moorish city"},
    "Malaga": {"lat": 36.7213, "lon": -4.4214, "notes": "Coastal city"},
    "Cadiz": {"lat": 36.5271, "lon": -6.2886, "notes": "Atlantic port"},
    "Porto": {"lat": 41.1579, "lon": -8.6291, "notes": "Portuguese city"},
    "Coimbra": {"lat": 40.2033, "lon": -8.4103, "notes": "University city"},
    
    # === GREECE AND MEDITERRANEAN ===
    "Greece": {"lat": 39.0742, "lon": 21.8243, "notes": "Ancient land"},
    "Athens": {"lat": 37.9838, "lon": 23.7275, "notes": "Midsummer Night's Dream, Timon"},
    "Sparta": {"lat": 37.0755, "lon": 22.4303, "notes": "Ancient city-state"},
    "Thebes": {"lat": 38.3200, "lon": 23.3175, "notes": "Seven-gated city"},
    "Corinth": {"lat": 37.9386, "lon": 22.9322, "notes": "Ancient city"},
    "Delphi": {"lat": 38.4824, "lon": 22.5010, "notes": "Oracle site"},
    "Olympus": {"lat": 40.0859, "lon": 22.3583, "notes": "Mountain of gods"},
    "Cyprus": {"lat": 35.1264, "lon": 33.4299, "notes": "Setting of Othello Acts 2-5"},
    "Rhodes": {"lat": 36.4349, "lon": 28.2176, "notes": "Greek island"},
    "Crete": {"lat": 35.2401, "lon": 24.8093, "notes": "Greek island"},
    "Malta": {"lat": 35.9375, "lon": 14.3754, "notes": "Mediterranean island"},
    "Illyria": {"lat": 41.3245, "lon": 19.4565, "notes": "Setting of Twelfth Night"},
    "Epidamnum": {"lat": 41.3246, "lon": 19.4565, "notes": "Comedy of Errors"},
    "Syracuse": {"lat": 37.0755, "lon": 15.2866, "notes": "Comedy of Errors"},
    "Arcadia": {"lat": 37.5000, "lon": 22.2500, "notes": "Pastoral paradise"},
    "Lesbos": {"lat": 39.2000, "lon": 26.3000, "notes": "Greek island"},
    "Samos": {"lat": 37.7500, "lon": 26.9750, "notes": "Greek island"},
    "Delos": {"lat": 37.3900, "lon": 25.2700, "notes": "Sacred island"},
    "Argos": {"lat": 37.6333, "lon": 22.7333, "notes": "Ancient Greek city"},
    "Mycenae": {"lat": 37.7306, "lon": 22.7567, "notes": "Agamemnon's city"},
    "Epidaurus": {"lat": 37.6356, "lon": 23.0761, "notes": "Theatre site"},
    "Olympia": {"lat": 37.6386, "lon": 21.6300, "notes": "Olympic games"},
    "Delphi": {"lat": 38.4824, "lon": 22.5010, "notes": "Oracle of Apollo"},
    "Thermopylae": {"lat": 38.7963, "lon": 22.5358, "notes": "Pass of 300"},
    "Thessaloniki": {"lat": 40.6401, "lon": 22.9444, "notes": "Macedonian city"},
    "Chios": {"lat": 38.3680, "lon": 26.1370, "notes": "Greek island"},
    
    # === TURKEY AND ASIA MINOR ===
    "Troy": {"lat": 39.9575, "lon": 26.2389, "notes": "Troilus and Cressida"},
    "Ephesus": {"lat": 37.9497, "lon": 27.3621, "notes": "Comedy of Errors"},
    "Sardis": {"lat": 38.4863, "lon": 28.0375, "notes": "Camp in Julius Caesar"},
    "Philippi": {"lat": 41.0131, "lon": 24.2864, "notes": "Battle in Julius Caesar"},
    "Tarsus": {"lat": 36.9168, "lon": 34.8904, "notes": "City in Pericles"},
    "Antioch": {"lat": 36.2000, "lon": 36.1500, "notes": "City in Pericles"},
    "Pentapolis": {"lat": 32.8232, "lon": 21.8632, "notes": "City in Pericles"},
    "Mytilene": {"lat": 39.1111, "lon": 26.5514, "notes": "Island city in Pericles"},
    "Colchis": {"lat": 42.2000, "lon": 42.7000, "notes": "Land of Golden Fleece"},
    "Pontus": {"lat": 40.8000, "lon": 37.0000, "notes": "Black Sea region"},
    "Cappadocia": {"lat": 38.6431, "lon": 34.8307, "notes": "Anatolian region"},
    "Phrygia": {"lat": 38.7312, "lon": 30.6589, "notes": "Anatolian region"},
    "Thrace": {"lat": 41.7873, "lon": 25.5699, "notes": "Balkan region"},
    "Hellespont": {"lat": 40.2000, "lon": 26.4000, "notes": "Dardanelles"},
    "Constantinople": {"lat": 41.0082, "lon": 28.9784, "notes": "Byzantine capital"},
    "Smyrna": {"lat": 38.4192, "lon": 27.1287, "notes": "Ionian city"},
    "Pergamon": {"lat": 39.1217, "lon": 27.1836, "notes": "Greek city"},
    "Miletus": {"lat": 37.5306, "lon": 27.2778, "notes": "Ionian city"},
    "Halicarnassus": {"lat": 37.0378, "lon": 27.4242, "notes": "Mausoleum city"},
    "Byzantium": {"lat": 41.0082, "lon": 28.9784, "notes": "Ancient name"},
    "Nicaea": {"lat": 40.4289, "lon": 29.7214, "notes": "Council city"},
    "Trabzon": {"lat": 41.0027, "lon": 39.7168, "notes": "Black Sea city"},
    "Ankara": {"lat": 39.9334, "lon": 32.8597, "notes": "Ancient Ancyra"},
    
    # === MIDDLE EAST ===
    "Egypt": {"lat": 26.8206, "lon": 30.8025, "notes": "Land of Cleopatra"},
    "Alexandria": {"lat": 31.2001, "lon": 29.9187, "notes": "Cleopatra's capital"},
    "Palestine": {"lat": 31.9522, "lon": 35.2332, "notes": "Holy Land"},
    "Jerusalem": {"lat": 31.7683, "lon": 35.2137, "notes": "Holy city"},
    "Syria": {"lat": 34.8021, "lon": 38.9968, "notes": "Ancient region"},
    "Tyre": {"lat": 33.2705, "lon": 35.1963, "notes": "Phoenician port, Pericles"},
    "Babylon": {"lat": 32.5421, "lon": 44.4210, "notes": "Ancient city"},
    "Persia": {"lat": 32.4279, "lon": 53.6880, "notes": "Persian Empire"},
    "Arabia": {"lat": 23.8859, "lon": 45.0792, "notes": "Arabian Peninsula"},
    "Parthia": {"lat": 36.5167, "lon": 54.0167, "notes": "Eastern empire"},
    "Media": {"lat": 35.0000, "lon": 47.0000, "notes": "Iranian region"},
    "Judea": {"lat": 31.5000, "lon": 35.0000, "notes": "Biblical region"},
    "Samaria": {"lat": 32.2667, "lon": 35.2000, "notes": "Biblical region"},
    "Galilee": {"lat": 32.7500, "lon": 35.5000, "notes": "Biblical region"},
    "Bethlehem": {"lat": 31.7054, "lon": 35.2024, "notes": "Biblical city"},
    "Nazareth": {"lat": 32.6996, "lon": 35.3035, "notes": "Biblical city"},
    "Damascus": {"lat": 33.5138, "lon": 36.2765, "notes": "Ancient city"},
    "Beirut": {"lat": 33.8938, "lon": 35.5018, "notes": "Phoenician city"},
    "Sidon": {"lat": 33.5564, "lon": 35.3758, "notes": "Phoenician city"},
    "Aleppo": {"lat": 36.2021, "lon": 37.1343, "notes": "Syrian city"},
    "Nineveh": {"lat": 36.3600, "lon": 43.1500, "notes": "Assyrian capital"},
    "Ur": {"lat": 30.9617, "lon": 46.1011, "notes": "Sumerian city"},
    "Thebes": {"lat": 25.7000, "lon": 32.6500, "notes": "Egyptian city"},
    "Memphis": {"lat": 29.8500, "lon": 31.2500, "notes": "Egyptian capital"},
    "Luxor": {"lat": 25.6872, "lon": 32.6396, "notes": "Ancient Thebes"},
    "Gaza": {"lat": 31.5000, "lon": 34.4667, "notes": "Ancient port"},
    "Jaffa": {"lat": 32.0500, "lon": 34.7500, "notes": "Ancient port"},
    "Acre": {"lat": 32.9333, "lon": 35.0833, "notes": "Crusader city"},
    
    # === AFRICA ===
    "Africa": {"lat": 8.7832, "lon": 34.5085, "notes": "Continent"},
    "African": {"lat": 8.7832, "lon": 34.5085, "notes": "Of Africa"},
    "Carthage": {"lat": 36.8565, "lon": 10.3375, "notes": "Dido's realm"},
    "Morocco": {"lat": 31.7917, "lon": -7.0926, "notes": "Prince of Morocco, Merchant"},
    "Libya": {"lat": 26.3351, "lon": 17.2283, "notes": "North African region"},
    "Ethiopia": {"lat": 9.1450, "lon": 40.4897, "notes": "Ancient kingdom"},
    "Mauritania": {"lat": 21.0079, "lon": -10.9408, "notes": "Othello's origin"},
    "Numidia": {"lat": 36.0000, "lon": 7.0000, "notes": "North African kingdom"},
    "Tunis": {"lat": 36.8065, "lon": 10.1815, "notes": "City in The Tempest"},
    "Algiers": {"lat": 36.7538, "lon": 3.0588, "notes": "North African port"},
    "Tripoli": {"lat": 32.8872, "lon": 13.1913, "notes": "Libyan city"},
    "Cyrene": {"lat": 32.8232, "lon": 21.8632, "notes": "Greek colony"},
    
    # === EXOTIC/DISTANT LANDS ===
    "India": {"lat": 20.5937, "lon": 78.9629, "notes": "Midsummer Night's Dream, Merchant"},
    "Indian": {"lat": 20.5937, "lon": 78.9629, "notes": "Of India"},
    "China": {"lat": 35.8617, "lon": 104.1954, "notes": "Cathay, distant land"},
    "Cathay": {"lat": 35.8617, "lon": 104.1954, "notes": "China"},
    "Asia": {"lat": 34.0479, "lon": 100.6197, "notes": "Continent"},
    "Bermoothes": {"lat": 32.3078, "lon": -64.7505, "notes": "Bermuda in The Tempest"},
    "Bermuda": {"lat": 32.3078, "lon": -64.7505, "notes": "Bermuda"},
    "America": {"lat": 37.0902, "lon": -95.7129, "notes": "Comedy of Errors"},
    "Mexico": {"lat": 23.6345, "lon": -102.5528, "notes": "Merchant of Venice"},
    "Indies": {"lat": 18.7357, "lon": -70.1627, "notes": "West or East Indies"},
    "Persian": {"lat": 32.4279, "lon": 53.6880, "notes": "Of Persia"},
    "Japan": {"lat": 36.2048, "lon": 138.2529, "notes": "Distant land"},
    "Cathayan": {"lat": 35.8617, "lon": 104.1954, "notes": "Chinese"},
    "Prester": {"lat": 9.1450, "lon": 40.4897, "notes": "Prester John's Ethiopia"},
    "Muscovy": {"lat": 55.7512, "lon": 37.6184, "notes": "Russia"},
    "Tartary": {"lat": 48.0, "lon": 68.0, "notes": "Central Asian steppes"},
    "Scythia": {"lat": 48.0, "lon": 35.0, "notes": "Steppes of Ukraine"},
    

    # === MYTHOLOGICAL PLACES ===
    "Hades": {"lat": 37.5, "lon": 22.5, "notes": "Underworld"},
    "Elysium": {"lat": 37.5, "lon": 22.5, "notes": "Blessed afterlife"},
    "Lethe": {"lat": 37.5, "lon": 22.5, "notes": "River of forgetfulness"},
    "Styx": {"lat": 37.5, "lon": 22.5, "notes": "River to underworld"},
    "Acheron": {"lat": 39.4833, "lon": 20.4833, "notes": "River of pain"},
    "Tartarus": {"lat": 37.5, "lon": 22.5, "notes": "Deep abyss"},
    "Cocytus": {"lat": 37.5, "lon": 22.5, "notes": "River of lamentation"},
    "Phlegethon": {"lat": 37.5, "lon": 22.5, "notes": "River of fire"},
    "Avernus": {"lat": 40.8466, "lon": 14.0728, "notes": "Entrance to underworld"},
    
    # === RIVERS ===
    "Thames": {"lat": 51.5074, "lon": -0.1278, "notes": "London's river"},
    "Tiber": {"lat": 41.9028, "lon": 12.4964, "notes": "Rome's river"},
    "Nile": {"lat": 30.0444, "lon": 31.2357, "notes": "Egyptian river"},
    "Danube": {"lat": 48.2082, "lon": 16.3738, "notes": "Central European river"},
    "Rhine": {"lat": 50.9375, "lon": 6.9603, "notes": "German river"},
    "Seine": {"lat": 48.8566, "lon": 2.3522, "notes": "Paris river"},
    "Avon": {"lat": 52.1917, "lon": -1.7083, "notes": "Shakespeare's river"},
    "Po": {"lat": 44.8015, "lon": 11.6199, "notes": "Italian river"},
    "Arno": {"lat": 43.7696, "lon": 11.2558, "notes": "Florence's river"},
    "Rubicon": {"lat": 44.1333, "lon": 12.4000, "notes": "Caesar's crossing"},
    "Euphrates": {"lat": 31.0000, "lon": 47.0000, "notes": "Mesopotamian river"},
    "Tigris": {"lat": 31.0000, "lon": 47.5000, "notes": "Mesopotamian river"},
    "Jordan": {"lat": 31.9522, "lon": 35.5000, "notes": "Biblical river"},
    
    # === THEATRICAL SETTINGS ===
    "Arden": {"lat": 52.3555, "lon": -1.7000, "notes": "Forest of Arden, As You Like It"},
    "Belmont": {"lat": 45.4408, "lon": 12.3155, "notes": "Portia's estate"},
    
    # === BATTLEFIELDS ===
    "Actium": {"lat": 38.9333, "lon": 20.7667, "notes": "Antony and Cleopatra naval battle"},
    "Marathon": {"lat": 38.1539, "lon": 23.9583, "notes": "Greek battle"},
    "Salamis": {"lat": 37.9333, "lon": 23.5000, "notes": "Naval battle"},
    "Plataea": {"lat": 38.2167, "lon": 23.2667, "notes": "Greek battle"},
    
    # === POETIC/CLASSICAL NAMES ===
    "Gaul": {"lat": 46.2276, "lon": 2.2137, "notes": "Ancient France"},
    "Iberia": {"lat": 40.4637, "lon": -3.7492, "notes": "Spain and Portugal"},
    "Albion": {"lat": 52.3555, "lon": -1.1743, "notes": "Poetic Britain"},
    "Hibernia": {"lat": 53.1424, "lon": -7.6921, "notes": "Latin Ireland"},
    "Caledonia": {"lat": 56.4907, "lon": -4.2026, "notes": "Latin Scotland"},
    "Britannia": {"lat": 52.3555, "lon": -1.1743, "notes": "Roman Britain"},
    "Helvetia": {"lat": 46.8182, "lon": 8.2275, "notes": "Switzerland"},
    "Scythia": {"lat": 48.0000, "lon": 35.0000, "notes": "Eurasian steppes"},
    "Sarmatia": {"lat": 50.0000, "lon": 30.0000, "notes": "Eastern Europe"},
    "Ilium": {"lat": 39.9575, "lon": 26.2389, "notes": "Another name for Troy"},
    "Sion": {"lat": 31.7683, "lon": 35.2137, "notes": "Zion, Jerusalem"},
    "Ind": {"lat": 20.5937, "lon": 78.9629, "notes": "India"},
    "Cathay": {"lat": 35.8617, "lon": 104.1954, "notes": "China"},
    "Muscovy": {"lat": 55.7558, "lon": 37.6173, "notes": "Russia"},
}


def main():
    # Build location list (excluding character names)
    locations = []
    for name, data in LOCATION_DATABASE.items():
        if name not in CHARACTER_NAMES:
            locations.append({
                "name": name,
                "coordinates": {
                    "latitude": data["lat"],
                    "longitude": data["lon"]
                },
                "notes": data["notes"],
                "play_references": [],
                "quotes": []
            })
    
    print(f"Initialized {len(locations)} locations")
    
    # Pre-compile CASE-SENSITIVE regexes
    location_regexes = {}
    for loc in locations:
        name = loc["name"]
        # CASE-SENSITIVE: only match capitalized words
        pattern = re.compile(r'\b' + re.escape(name) + r'\b')
        location_regexes[name] = pattern
    
    # Process corpus
    files = glob.glob(os.path.join(CORPUS_DIR, "*.txt"))
    print(f"Found {len(files)} plays in corpus")
    
    for filepath in files:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if not lines:
            continue
        
        # Get play name
        play_name = lines[0].strip()
        if len(play_name) > 80:
            play_name = os.path.basename(filepath).replace('_TXT_FolgerShakespeare.txt', '').replace('-', ' ').title()
        
        print(f"Scanning: {play_name}")
        
        current_act = ""
        current_scene = ""
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            # Skip first 60 lines (metadata/character lists)
            if i < 60:
                continue
            
            # Detect ACT headers
            if stripped.startswith("ACT ") or stripped == "ACT":
                # Match "ACT 1", "ACT 2", etc
                match = re.match(r'ACT\s+(\d+|[IVX]+)', stripped)
                if match:
                    current_act = f"Act {match.group(1)}"
                elif stripped == "ACT":
                    # Look at next line for number
                    pass
                continue
            
            # Detect SCENE headers
            if stripped.startswith("Scene ") or stripped.startswith("SCENE "):
                match = re.match(r'[Ss]cene\s+(\d+|[IVX]+)', stripped)
                if match:
                    current_scene = f"Scene {match.group(1)}"
                continue
            
            # Also detect "======" section separators with Act/Scene info
            if "====" in stripped:
                continue
            
            # Check for location matches (CASE-SENSITIVE)
            for loc in locations:
                name = loc["name"]
                if location_regexes[name].search(line):
                    # Get context: 2 lines before, current, 2 after
                    start = max(0, i - 2)
                    end = min(len(lines), i + 3)
                    context = "".join(lines[start:end]).strip()
                    
                    # Skip if context looks like metadata
                    if "Folger" in context or "shakespeare.folger.edu" in context:
                        continue
                    if "TXT_" in context or "Created on" in context:
                        continue
                    
                    # Avoid near-duplicates
                    if loc["quotes"]:
                        last = loc["quotes"][-1]
                        if last["play"] == play_name and abs(last["line_number"] - (i + 1)) < 5:
                            continue
                    
                    quote_data = {
                        "play": play_name,
                        "act": current_act if current_act else "Unknown",
                        "scene": current_scene if current_scene else "Unknown",
                        "line_number": i + 1,
                        "text": context
                    }
                    
                    loc["quotes"].append(quote_data)
                    
                    if play_name not in loc["play_references"]:
                        loc["play_references"].append(play_name)
    
    # Filter to locations with quotes
    locations_with_quotes = [loc for loc in locations if loc["quotes"]]
    
    # Summary
    total_quotes = sum(len(loc["quotes"]) for loc in locations_with_quotes)
    print(f"\n=== SUMMARY ===")
    print(f"Locations with quotes: {len(locations_with_quotes)}")
    print(f"Total quotes extracted: {total_quotes}")
    print(f"\nTop 25 locations:")
    
    sorted_locs = sorted(locations_with_quotes, key=lambda x: len(x["quotes"]), reverse=True)
    for loc in sorted_locs[:25]:
        print(f"  {loc['name']}: {len(loc['quotes'])} quotes")
    
    # Save JSON
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(locations_with_quotes, f, indent=2, ensure_ascii=False)
    print(f"\nSaved JSON: {OUTPUT_JSON}")
    
    # Generate embedded JS
    js_content = f"""// Shakespeare's World - Location Data
// {len(locations_with_quotes)} locations, {total_quotes} quotes
// Auto-generated

const LOCATIONS_DATA = {json.dumps(locations_with_quotes, ensure_ascii=False)};
"""
    
    with open(OUTPUT_JS, 'w', encoding='utf-8') as f:
        f.write(js_content)
    print(f"Saved JS: {OUTPUT_JS}")


if __name__ == "__main__":
    # Merge additional locations before running
    ADDITIONAL_LOCATIONS = {
        # === ENGLISH PLACES ===
        "Albans": {"lat": 51.7520, "lon": -0.3360, "notes": "St Albans, battle site"},
        "Bankside": {"lat": 51.5066, "lon": -0.0950, "notes": "Globe Theatre area"},
        "Blackfriars": {"lat": 51.5123, "lon": -0.1037, "notes": "Theatre district"},
        "Blackheath": {"lat": 51.4659, "lon": 0.0087, "notes": "SE London"},
        "Brentford": {"lat": 51.4871, "lon": -0.3099, "notes": "London suburb"},
        "Bucklersbury": {"lat": 51.5123, "lon": -0.0920, "notes": "London street"},
        "Cheapside": {"lat": 51.5136, "lon": -0.0932, "notes": "London shopping street"},
        "Colchester": {"lat": 51.8891, "lon": 0.9036, "notes": "Essex town"},
        "Cotswold": {"lat": 51.8330, "lon": -1.8433, "notes": "Hills region"},
        "Deptford": {"lat": 51.4778, "lon": -0.0275, "notes": "London dockyard"},
        "Dunmore": {"lat": 55.0, "lon": -3.5, "notes": "Scottish location"},
        "Eltham": {"lat": 51.4503, "lon": 0.0537, "notes": "Palace location"},
        "Finsbury": {"lat": 51.5275, "lon": -0.0953, "notes": "London area"},
        "Fleet": {"lat": 51.5138, "lon": -0.1056, "notes": "Fleet Street/prison"},
        "Goodwin": {"lat": 51.2667, "lon": 1.4500, "notes": "Goodwin Sands"},
        "Greenwich": {"lat": 51.4826, "lon": -0.0077, "notes": "Royal palace"},
        "Hampstead": {"lat": 51.5564, "lon": -0.1769, "notes": "London village"},
        "Harrow": {"lat": 51.5836, "lon": -0.3343, "notes": "Middlesex town"},
        "Henley": {"lat": 51.5355, "lon": -0.9020, "notes": "Thames town"},
        "Herne": {"lat": 51.4610, "lon": -0.6100, "notes": "Windsor forest"},
        "Highgate": {"lat": 51.5694, "lon": -0.1456, "notes": "North London"},
        "Holborn": {"lat": 51.5212, "lon": -0.1164, "notes": "London district"},
        "Islington": {"lat": 51.5362, "lon": -0.1033, "notes": "London area"},
        "Kentish": {"lat": 51.2787, "lon": 0.5217, "notes": "Of Kent"},
        "Lambeth": {"lat": 51.4876, "lon": -0.1163, "notes": "Archbishop's palace"},
        "Lichfield": {"lat": 52.6819, "lon": -1.8271, "notes": "Cathedral city"},
        "Limehouse": {"lat": 51.5109, "lon": -0.0390, "notes": "London docks"},
        "Margate": {"lat": 51.3859, "lon": 1.3874, "notes": "Coastal town"},
        "Marshalsea": {"lat": 51.5010, "lon": -0.0910, "notes": "Debtors prison"},
        "Middlesex": {"lat": 51.5500, "lon": -0.3500, "notes": "County"},
        "Mile-End": {"lat": 51.5250, "lon": -0.0333, "notes": "East London"},
        "Newgate": {"lat": 51.5155, "lon": -0.1021, "notes": "London prison"},
        "Paddington": {"lat": 51.5172, "lon": -0.1782, "notes": "London area"},
        "Peckham": {"lat": 51.4741, "lon": -0.0685, "notes": "South London"},
        "Pontefract": {"lat": 53.6910, "lon": -1.3095, "notes": "Yorkshire castle"},
        "Ravenspur": {"lat": 53.6500, "lon": -0.1167, "notes": "Yorkshire landing"},
        "Richmond": {"lat": 51.4613, "lon": -0.3037, "notes": "Royal palace"},
        "Runnymeade": {"lat": 51.4417, "lon": -0.5486, "notes": "Magna Carta site"},
        "Sandal": {"lat": 53.6650, "lon": -1.4917, "notes": "Yorkshire castle"},
        "Sarum": {"lat": 51.0674, "lon": -1.7886, "notes": "Old Salisbury"},
        "Severn": {"lat": 51.6, "lon": -2.6, "notes": "River"},
        "Sherwood": {"lat": 53.2, "lon": -1.1, "notes": "Forest"},
        "Shoreditch": {"lat": 51.5283, "lon": -0.0783, "notes": "Theatre area"},
        "Smithfield": {"lat": 51.5189, "lon": -0.1012, "notes": "Market/execution"},
        "Southwark": {"lat": 51.5036, "lon": -0.0873, "notes": "Theatre district"},
        "Stepney": {"lat": 51.5167, "lon": -0.0417, "notes": "East London"},
        "Stoke": {"lat": 53.0027, "lon": -2.1794, "notes": "Staffordshire"},
        "Strand": {"lat": 51.5116, "lon": -0.1167, "notes": "London street"},
        "Sutton": {"lat": 51.3618, "lon": -0.1945, "notes": "Surrey town"},
        "Templar": {"lat": 51.5131, "lon": -0.1114, "notes": "Temple, London"},
        "Thames": {"lat": 51.5074, "lon": -0.1278, "notes": "River"},
        "Trent": {"lat": 52.9, "lon": -1.1, "notes": "River"},
        "Turnbull": {"lat": 51.5228, "lon": -0.1056, "notes": "Clerkenwell street"},
        "Wakefield": {"lat": 53.6830, "lon": -1.4977, "notes": "Yorkshire, battle"},
        "Waltham": {"lat": 51.6873, "lon": -0.0035, "notes": "Abbey town"},
        "Wapping": {"lat": 51.5043, "lon": -0.0556, "notes": "London docks"},
        "Warwick": {"lat": 52.2814, "lon": -1.5849, "notes": "Castle town"},
        "Whitechapel": {"lat": 51.5179, "lon": -0.0587, "notes": "East London"},
        "Whitehall": {"lat": 51.5045, "lon": -0.1267, "notes": "Palace"},
        "Woolwich": {"lat": 51.4885, "lon": 0.0633, "notes": "Arsenal"},
        
        # === FRENCH PLACES ===
        "Alencon": {"lat": 48.4319, "lon": 0.0918, "notes": "Norman duchy"},
        "Armagnac": {"lat": 43.7000, "lon": 0.0000, "notes": "French region"},
        "Artois": {"lat": 50.2917, "lon": 2.7833, "notes": "French county"},
        "Auxerre": {"lat": 47.7986, "lon": 3.5672, "notes": "Burgundy city"},
        "Bayeux": {"lat": 49.2744, "lon": -0.7056, "notes": "Norman city"},
        "Beaufort": {"lat": 47.2578, "lon": -0.2150, "notes": "French duchy"},
        "Beauvais": {"lat": 49.4294, "lon": 2.0833, "notes": "Picardy city"},
        "Berry": {"lat": 47.0833, "lon": 2.4000, "notes": "French duchy"},
        "Blois": {"lat": 47.5861, "lon": 1.3359, "notes": "Loire city"},
        "Boulogne": {"lat": 50.7256, "lon": 1.6136, "notes": "Channel port"},
        "Cambrai": {"lat": 50.1728, "lon": 3.2347, "notes": "Northern city"},
        "Caen": {"lat": 49.1829, "lon": -0.3707, "notes": "Norman city"},
        "Chartres": {"lat": 48.4594, "lon": 1.4903, "notes": "Cathedral city"},
        "Chinon": {"lat": 47.1678, "lon": 0.2375, "notes": "Loire castle"},
        "Compiegne": {"lat": 49.4176, "lon": 2.8261, "notes": "Picardy city"},
        "Crecy": {"lat": 50.2533, "lon": 1.8933, "notes": "Battle site"},
        "Dauphine": {"lat": 45.0500, "lon": 5.7833, "notes": "Alpine region"},
        "Dunkirk": {"lat": 51.0343, "lon": 2.3768, "notes": "Channel port"},
        "Fontainebleau": {"lat": 48.4042, "lon": 2.7019, "notes": "Royal palace"},
        "Gallia": {"lat": 46.2276, "lon": 2.2137, "notes": "Gaul"},
        "Guienne": {"lat": 44.5, "lon": -0.5, "notes": "SW France"},
        "Guise": {"lat": 49.9000, "lon": 3.6333, "notes": "Northern duchy"},
        "Le Mans": {"lat": 48.0061, "lon": 0.1996, "notes": "Maine capital"},
        "Lille": {"lat": 50.6292, "lon": 3.0573, "notes": "Flemish city"},
        "Limoges": {"lat": 45.8336, "lon": 1.2611, "notes": "Central city"},
        "Lorraine": {"lat": 48.7833, "lon": 6.1833, "notes": "Eastern duchy"},
        "Lyons": {"lat": 45.7640, "lon": 4.8357, "notes": "Major city"},
        "Meaux": {"lat": 48.9600, "lon": 2.8789, "notes": "Brie city"},
        "Metz": {"lat": 49.1193, "lon": 6.1757, "notes": "Lorraine city"},
        "Montauban": {"lat": 44.0167, "lon": 1.3500, "notes": "Southern city"},
        "Navarre": {"lat": 42.8169, "lon": -1.6432, "notes": "Kingdom"},
        "Orleans": {"lat": 47.9029, "lon": 1.9039, "notes": "Loire city"},
        "Picardy": {"lat": 49.8941, "lon": 2.2958, "notes": "Northern region"},
        "Plantagenet": {"lat": 47.4784, "lon": -0.5632, "notes": "Anjou"},
        "Ponthieu": {"lat": 50.1000, "lon": 1.8333, "notes": "Picardy county"},
        "Reims": {"lat": 49.2583, "lon": 4.0317, "notes": "Coronation city"},
        "Rennes": {"lat": 48.1173, "lon": -1.6778, "notes": "Brittany capital"},
        "Rouen": {"lat": 49.4432, "lon": 1.0993, "notes": "Norman capital"},
        "Roussillon": {"lat": 43.9031, "lon": 5.2936, "notes": "Southern region"},
        "Saintonge": {"lat": 45.75, "lon": -0.5, "notes": "Western region"},
        "Saumur": {"lat": 47.2603, "lon": -0.0786, "notes": "Loire town"},
        "Touraine": {"lat": 47.3941, "lon": 0.6848, "notes": "Loire region"},
        "Troyes": {"lat": 48.2972, "lon": 4.0744, "notes": "Champagne city"},
        "Valois": {"lat": 49.2167, "lon": 3.0333, "notes": "Royal house"},
        "Verdun": {"lat": 49.1597, "lon": 5.3833, "notes": "Lorraine city"},
        "Versailles": {"lat": 48.8049, "lon": 2.1204, "notes": "Palace"},
        "Vienne": {"lat": 45.5247, "lon": 4.8756, "notes": "Rhone city"},
        
        # === ITALIAN PLACES ===
        "Adriatic": {"lat": 43.0, "lon": 15.0, "notes": "Sea"},
        "Apennines": {"lat": 43.0, "lon": 12.0, "notes": "Mountain range"},
        "Apulia": {"lat": 41.0, "lon": 16.5, "notes": "Southern region"},
        "Arno": {"lat": 43.7696, "lon": 11.2558, "notes": "Florence river"},
        "Bergamo": {"lat": 45.6983, "lon": 9.6773, "notes": "Lombardy city"},
        "Calabria": {"lat": 39.0, "lon": 16.5, "notes": "Southern region"},
        "Campania": {"lat": 40.8333, "lon": 14.25, "notes": "Naples region"},
        "Capitol": {"lat": 41.8925, "lon": 12.4853, "notes": "Roman hill"},
        "Cremona": {"lat": 45.1333, "lon": 10.0167, "notes": "Lombardy city"},
        "Emilia": {"lat": 44.5, "lon": 11.0, "notes": "Northern region"},
        "Etna": {"lat": 37.7510, "lon": 14.9934, "notes": "Volcano"},
        "Florentine": {"lat": 43.7696, "lon": 11.2558, "notes": "Of Florence"},
        "Forum": {"lat": 41.8925, "lon": 12.4853, "notes": "Roman Forum"},
        "Friuli": {"lat": 46.0, "lon": 13.0, "notes": "NE region"},
        "Latium": {"lat": 41.9, "lon": 12.5, "notes": "Rome region"},
        "Lombardy": {"lat": 45.4642, "lon": 9.1900, "notes": "Northern region"},
        "Lucca": {"lat": 43.8430, "lon": 10.5050, "notes": "Tuscan city"},
        "Milanese": {"lat": 45.4642, "lon": 9.1900, "notes": "Of Milan"},
        "Misenum": {"lat": 40.7833, "lon": 14.0833, "notes": "Cape"},
        "Neapolitan": {"lat": 40.8518, "lon": 14.2681, "notes": "Of Naples"},
        "Ostia": {"lat": 41.7553, "lon": 12.2906, "notes": "Roman port"},
        "Paduan": {"lat": 45.4064, "lon": 11.8768, "notes": "Of Padua"},
        "Piedmont": {"lat": 45.0703, "lon": 7.6869, "notes": "NW region"},
        "Pisano": {"lat": 43.7228, "lon": 10.4017, "notes": "Of Pisa"},
        "Po": {"lat": 45.0, "lon": 11.0, "notes": "River"},
        "Ravenna": {"lat": 44.4184, "lon": 12.2035, "notes": "Byzantine capital"},
        "Rialto": {"lat": 45.4408, "lon": 12.3356, "notes": "Venice bridge"},
        "Romagna": {"lat": 44.2, "lon": 12.0, "notes": "Papal region"},
        "Roman": {"lat": 41.9028, "lon": 12.4964, "notes": "Of Rome"},
        "Rubicon": {"lat": 44.1333, "lon": 12.4000, "notes": "River crossing"},
        "Sardinian": {"lat": 40.1209, "lon": 9.0129, "notes": "Of Sardinia"},
        "Savoy": {"lat": 45.4, "lon": 6.6, "notes": "Alpine duchy"},
        "Sicilian": {"lat": 37.5994, "lon": 14.0154, "notes": "Of Sicily"},
        "Sienna": {"lat": 43.3188, "lon": 11.3308, "notes": "Tuscan city"},
        "Taranto": {"lat": 40.4644, "lon": 17.2470, "notes": "Southern port"},
        "Tiber": {"lat": 41.9028, "lon": 12.4964, "notes": "Rome river"},
        "Tivoli": {"lat": 41.9633, "lon": 12.7981, "notes": "Hill town"},
        "Trentino": {"lat": 46.0667, "lon": 11.1167, "notes": "Alpine region"},
        "Trieste": {"lat": 45.6495, "lon": 13.7768, "notes": "Adriatic port"},
        "Tuscan": {"lat": 43.7696, "lon": 11.2558, "notes": "Of Tuscany"},
        "Tuscany": {"lat": 43.4, "lon": 11.0, "notes": "Central region"},
        "Umbria": {"lat": 43.0, "lon": 12.5, "notes": "Central region"},
        "Venetian": {"lat": 45.4408, "lon": 12.3155, "notes": "Of Venice"},
        "Veronese": {"lat": 45.4384, "lon": 10.9916, "notes": "Of Verona"},
        "Vesuvius": {"lat": 40.8219, "lon": 14.4261, "notes": "Volcano"},
        
        # === MYTHOLOGICAL/CLASSICAL ===
        "Acheron": {"lat": 39.4833, "lon": 20.4833, "notes": "River of pain"},
        "Afric": {"lat": 8.7832, "lon": 34.5085, "notes": "Africa"},
        "Argos": {"lat": 37.6333, "lon": 22.7333, "notes": "Greek city"},
        "Athenian": {"lat": 37.9838, "lon": 23.7275, "notes": "Of Athens"},
        "Babylon": {"lat": 32.5421, "lon": 44.4210, "notes": "Ancient city"},
        "Carthage": {"lat": 36.8565, "lon": 10.3375, "notes": "Dido's city"},
        "Charybdis": {"lat": 38.2, "lon": 15.6, "notes": "Whirlpool"},
        "Colchis": {"lat": 42.2, "lon": 42.7, "notes": "Golden Fleece"},
        "Crete": {"lat": 35.2401, "lon": 24.8093, "notes": "Greek island"},
        "Delos": {"lat": 37.3900, "lon": 25.2700, "notes": "Sacred island"},
        "Elysium": {"lat": 37.5, "lon": 22.5, "notes": "Paradise"},
        "Helicon": {"lat": 38.3167, "lon": 22.9500, "notes": "Muses mountain"},
        "Hybla": {"lat": 37.2, "lon": 14.9, "notes": "Sicilian honey"},
        "Hyrcania": {"lat": 37.0, "lon": 54.0, "notes": "Caspian"},
        "Ida": {"lat": 35.2, "lon": 24.8, "notes": "Mount Ida"},
        "Ilion": {"lat": 39.9575, "lon": 26.2389, "notes": "Troy"},
        "Indies": {"lat": 20.5937, "lon": 78.9629, "notes": "India"},
        "Ithaca": {"lat": 38.4333, "lon": 20.5000, "notes": "Odysseus isle"},
        "Lapland": {"lat": 68.0, "lon": 25.0, "notes": "Arctic"},
        "Lemnos": {"lat": 39.9, "lon": 25.0, "notes": "Greek island"},
        "Lethe": {"lat": 37.5, "lon": 22.5, "notes": "River of forgetfulness"},
        "Limbo": {"lat": 37.5, "lon": 22.5, "notes": "Afterlife edge"},
        "Macedon": {"lat": 41.5, "lon": 21.7, "notes": "Macedonia"},
        "Mitylene": {"lat": 39.1111, "lon": 26.5514, "notes": "Lesbos city"},
        "Morocco": {"lat": 31.7917, "lon": -7.0926, "notes": "North Africa"},
        "Nilus": {"lat": 30.0444, "lon": 31.2357, "notes": "Nile"},
        "Olympian": {"lat": 40.0859, "lon": 22.3583, "notes": "Of Olympus"},
        "Paphos": {"lat": 34.7667, "lon": 32.4167, "notes": "Venus shrine"},
        "Parnassus": {"lat": 38.5333, "lon": 22.6167, "notes": "Muses mount"},
        "Phoebus": {"lat": 38.4824, "lon": 22.5010, "notes": "Apollo"},
        "Phrygian": {"lat": 38.7312, "lon": 30.6589, "notes": "Of Phrygia"},
        "Pluto": {"lat": 37.5, "lon": 22.5, "notes": "Underworld"},
        "Pontic": {"lat": 42.0, "lon": 35.0, "notes": "Black Sea"},
        "Propontic": {"lat": 40.7, "lon": 28.9, "notes": "Marmara"},
        "Scylla": {"lat": 38.2, "lon": 15.6, "notes": "Monster strait"},
        "Sicyon": {"lat": 37.9833, "lon": 22.7167, "notes": "Greek city"},
        "Stygian": {"lat": 37.5, "lon": 22.5, "notes": "Of Styx"},
        "Tenedos": {"lat": 39.8333, "lon": 26.0500, "notes": "Aegean isle"},
        "Theban": {"lat": 38.3200, "lon": 23.3175, "notes": "Of Thebes"},
        "Thessaly": {"lat": 39.5, "lon": 22.0, "notes": "Greek region"},
        "Thracian": {"lat": 41.7873, "lon": 25.5699, "notes": "Of Thrace"},
        "Titan": {"lat": 40.0, "lon": 22.5, "notes": "Greek giant"},
        "Troyan": {"lat": 39.9575, "lon": 26.2389, "notes": "Of Troy"},
        "Vulcan": {"lat": 38.4, "lon": 14.95, "notes": "Fire god"},
        "Xanthus": {"lat": 36.35, "lon": 29.32, "notes": "Lycian city"},
        
        # === MISCELLANEOUS ===
        "Barbary": {"lat": 33.0000, "lon": 5.0000, "notes": "North Africa"},
        "Caucasus": {"lat": 42.5, "lon": 44.5, "notes": "Mountains"},
        "Neptune": {"lat": 41.9028, "lon": 12.4964, "notes": "Sea god"},
        "Tarquin": {"lat": 41.9028, "lon": 12.4964, "notes": "Roman king"},
        "Tartar": {"lat": 48.0, "lon": 68.0, "notes": "Central Asia"},
        "Transylvania": {"lat": 46.7712, "lon": 23.6236, "notes": "Romania"},
        "Turk": {"lat": 39.9334, "lon": 32.8597, "notes": "Ottoman"},
        "Turkish": {"lat": 39.9334, "lon": 32.8597, "notes": "Of Turkey"},
        "Volsces": {"lat": 41.5, "lon": 12.8, "notes": "Volscian land"},
    }
    LOCATION_DATABASE.update(ADDITIONAL_LOCATIONS)
    main()


