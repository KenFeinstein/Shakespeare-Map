/**
 * Shakespeare's World - Interactive Map
 * Simplified, reliable JavaScript with no flickering
 */

document.addEventListener('DOMContentLoaded', function () {

    // Check data
    if (typeof WORLD_DATA === 'undefined' || typeof LOCATIONS_DATA === 'undefined') {
        document.getElementById('loading').textContent = 'Error: Data files not loaded';
        console.error('Missing WORLD_DATA or LOCATIONS_DATA');
        return;
    }

    // Remove loading
    const loadingEl = document.getElementById('loading');
    if (loadingEl) loadingEl.remove();

    // Get container
    const container = document.getElementById('map-container');
    const rect = container.getBoundingClientRect();
    const width = rect.width;
    const height = rect.height;

    console.log('Map size:', width, 'x', height);
    console.log('Locations:', LOCATIONS_DATA.length);

    // Update count
    document.getElementById('count-number').textContent = LOCATIONS_DATA.length;

    // Create SVG
    const svg = d3.select('#map-container')
        .append('svg')
        .attr('width', '100%')
        .attr('height', '100%')
        .attr('viewBox', '0 0 ' + width + ' ' + height);

    const g = svg.append('g');

    // Zoom
    const zoom = d3.zoom()
        .scaleExtent([0.5, 8])
        .on('zoom', function (event) {
            g.attr('transform', event.transform);
        });

    svg.call(zoom);

    // Projection
    const scale = Math.min(width, height) * 1.6;
    const projection = d3.geoMercator()
        .center([15, 52])  // Moved north to show Denmark/Scandinavia
        .scale(scale)
        .translate([width / 2, height / 2]);


    const path = d3.geoPath().projection(projection);

    // Draw countries
    const countries = topojson.feature(WORLD_DATA, WORLD_DATA.objects.countries);
    g.selectAll('path')
        .data(countries.features)
        .enter()
        .append('path')
        .attr('class', 'land')
        .attr('d', path);

    // Filter valid locations
    const locations = LOCATIONS_DATA.filter(function (d) {
        return d.coordinates && d.coordinates.latitude && d.coordinates.longitude;
    });

    // Draw markers
    const markers = g.selectAll('.marker')
        .data(locations)
        .enter()
        .append('circle')
        .attr('class', 'star')
        .attr('r', 6)
        .attr('cx', function (d) {
            const coords = projection([d.coordinates.longitude, d.coordinates.latitude]);
            return coords ? coords[0] : -9999;
        })
        .attr('cy', function (d) {
            const coords = projection([d.coordinates.longitude, d.coordinates.latitude]);
            return coords ? coords[1] : -9999;
        });

    // Tooltip element
    const tooltip = document.getElementById('tooltip');

    // Simple tooltip - no fancy effects
    markers.on('mouseenter', function (event, d) {
        tooltip.textContent = d.name;
        tooltip.style.opacity = '1';
        tooltip.style.left = (event.clientX + 15) + 'px';
        tooltip.style.top = (event.clientY - 30) + 'px';
    });

    markers.on('mousemove', function (event) {
        tooltip.style.left = (event.clientX + 15) + 'px';
        tooltip.style.top = (event.clientY - 30) + 'px';
    });

    markers.on('mouseleave', function () {
        tooltip.style.opacity = '0';
    });

    // Click to show sidebar
    markers.on('click', function (event, d) {
        event.stopPropagation();
        tooltip.style.opacity = '0';
        showSidebar(d);
    });

    // Touch support
    markers.on('touchend', function (event, d) {
        event.preventDefault();
        showSidebar(d);
    });

    // Sidebar
    const sidebar = document.getElementById('sidebar');
    const closeBtn = document.getElementById('close-sidebar');

    // Use addEventListener for more reliable event handling
    closeBtn.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        sidebar.classList.add('hidden');
        console.log('Close button clicked');
    });

    // Click on empty map area closes sidebar
    svg.on('click', function (event) {
        // Only close if not clicking on a marker
        if (!event.target.classList.contains('star')) {
            sidebar.classList.add('hidden');
        }
    });


    function showSidebar(data) {
        console.log('Show sidebar:', data.name, '- Quotes:', data.quotes ? data.quotes.length : 0);

        document.getElementById('location-title').textContent = data.name;
        document.getElementById('location-meta').textContent = data.notes || '';

        const list = document.getElementById('quotes-list');
        list.innerHTML = '';

        const quotes = data.quotes || [];

        if (quotes.length === 0) {
            list.innerHTML = '<p style="color:#666; font-style:italic;">No quotes found for this location.</p>';
        } else {
            // Show up to 50 quotes
            const max = Math.min(quotes.length, 50);
            for (let i = 0; i < max; i++) {
                const q = quotes[i];

                const card = document.createElement('div');
                card.className = 'quote-card';

                // Format text with highlighted location
                let text = q.text || '';
                text = text.replace(/\n/g, '<br>');
                const regex = new RegExp('\\b(' + data.name + ')\\b', 'gi');
                text = text.replace(regex, '<strong style="color:#722f37;">$1</strong>');

                // Source line
                let source = q.play || 'Unknown';
                if (q.act && q.act !== 'Unknown Act') source += ', ' + q.act;
                if (q.scene && q.scene !== 'Unknown Scene') source += ', ' + q.scene;

                card.innerHTML = '<div class="quote-text">' + text + '</div>' +
                    '<div class="quote-source">' + source + '</div>';

                list.appendChild(card);
            }

            if (quotes.length > 50) {
                const more = document.createElement('p');
                more.style.cssText = 'text-align:center; color:#666; font-style:italic; padding:1rem;';
                more.textContent = '...and ' + (quotes.length - 50) + ' more quotes';
                list.appendChild(more);
            }
        }

        sidebar.classList.remove('hidden');
    }

    // Window resize - only reload on significant width changes (not mobile address bar)
    let lastWidth = window.innerWidth;
    let resizeTimeout;
    window.addEventListener('resize', function () {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(function () {
            // Only reload if width changed significantly (not just height from mobile address bar)
            if (Math.abs(window.innerWidth - lastWidth) > 50) {
                lastWidth = window.innerWidth;
                location.reload();
            }
        }, 250);
    });
});

