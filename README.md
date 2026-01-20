# Shakespeare's World 🗺️

An interactive map visualizing every place mentioned in Shakespeare's plays. Click on any location to see the actual quotes where it appears.

![Shakespeare's World Map](screenshot.png)

## Features

- **280+ locations** extracted from Shakespeare's complete works
- **3,100+ quotes** with Act/Scene references
- Interactive map with zoom and pan
- Elegant manuscript-style design
- Mobile-friendly

## Live Demo

Visit: [kenfeinstein.github.io/Shakespeare-Map](https://kenfeinstein.github.io/Shakespeare-Map/)


## How It Works

The `extract_quotes.py` script scans the Folger Shakespeare Library texts and:
1. Identifies capitalized place names
2. Matches them against a database of 400+ pre-geocoded locations
3. Extracts surrounding context as quotes
4. Outputs `locations_data.js` for the web app

## Quick Start

**To view the map** (no setup required):
1. Clone this repo
2. Open `index.html` in a browser
3. Click on map markers to explore quotes!

The quote data is pre-extracted and included in `locations_data.js`, so it works immediately.

## Regenerating Data

If you want to **add new locations** or **update with different texts**, you'll need the Folger Shakespeare texts:

1. **Download the texts** from [Folger Shakespeare Library](https://shakespeare.folger.edu/download-the-folger-shakespeare-complete-set/)
2. **Update the path** in `extract_quotes.py`:
   ```python
   CORPUS_DIR = "/path/to/your/shakespeare-texts"
   ```
3. **Add locations** to `LOCATION_DATABASE` in `extract_quotes.py`
4. **Run the script**:
   ```bash
   python3 extract_quotes.py
   ```


## File Structure

```
shakespeare-map/
├── index.html          # Main page
├── style.css           # Manuscript-style CSS
├── script.js           # D3.js map and interaction
├── extract_quotes.py   # Quote extraction script
├── locations_data.js   # Generated location/quote data
├── world_data.js       # TopoJSON world map
└── README.md
```

## Data Sources

- **Texts**: [Folger Shakespeare Library](https://shakespeare.folger.edu/) (CC BY-NC 3.0)
- **Map**: [Natural Earth](https://www.naturalearthdata.com/) via TopoJSON
- **Visualization**: [D3.js](https://d3js.org/)

## License

MIT License - feel free to remix and remake!

## Contributing

Pull requests welcome! Ideas for improvement:
- Add more locations (rivers, battlefields, historical regions)
- Improve Act/Scene detection
- Add search functionality
- Add filters by play or location type
