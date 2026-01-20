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

Visit: [your-github-username.github.io/shakespeare-map](https://your-github-username.github.io/shakespeare-map)

## How It Works

The `extract_quotes.py` script scans the Folger Shakespeare Library texts and:
1. Identifies capitalized place names
2. Matches them against a database of 400+ pre-geocoded locations
3. Extracts surrounding context as quotes
4. Outputs `locations_data.js` for the web app

## Quick Start

1. Clone this repo
2. Open `index.html` in a browser (or use a local server)
3. Click on map markers to explore quotes!

## Regenerating Data

To add new locations or update the corpus:

```bash
# Edit LOCATION_DATABASE in extract_quotes.py to add locations
# Then run:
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
