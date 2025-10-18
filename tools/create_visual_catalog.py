#!/usr/bin/env python3
"""
Visual Catalog Generator
Creates an interactive HTML catalog of all UI elements for easy reference and mockup design
"""

import os
import json
from pathlib import Path
from datetime import datetime

class VisualCatalogGenerator:
    """Generate visual HTML catalog of UI elements"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.art_dir = self.project_root / "art"
        self.ui_ready_dir = self.art_dir / "ui-elements"
        self.catalog_dir = self.art_dir / "catalog"
        self.catalog_file = self.catalog_dir / "ui_elements.json"

    def scan_elements(self):
        """Scan all UI-ready elements"""
        elements = {}

        for category_dir in self.ui_ready_dir.iterdir():
            if not category_dir.is_dir():
                continue

            category = category_dir.name
            elements[category] = []

            # Group by base name
            files_by_base = {}
            for img_file in category_dir.glob("*.png"):
                # Extract base name (without size suffix)
                parts = img_file.stem.split('_')
                if parts[-1].isdigit():
                    base_name = '_'.join(parts[:-1])
                    size = int(parts[-1])
                else:
                    base_name = img_file.stem
                    size = 0

                if base_name not in files_by_base:
                    files_by_base[base_name] = {}
                files_by_base[base_name][size] = img_file

            # Create element entries
            for base_name, sizes in files_by_base.items():
                element = {
                    'name': base_name,
                    'sizes': sorted(sizes.keys()),
                    'files': {str(size): str(path.absolute())
                             for size, path in sizes.items()},
                    'preview': str(sizes[max(sizes.keys())].absolute())
                }
                elements[category].append(element)

        return elements

    def generate_html_catalog(self):
        """Generate interactive HTML catalog"""
        elements = self.scan_elements()

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SYNAPTIK UI Element Catalog</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Courier New', monospace;
            background: linear-gradient(135deg, #0A1628 0%, #1A2F3A 100%);
            color: #B8860B;
            padding: 20px;
        }}

        .header {{
            text-align: center;
            padding: 40px 20px;
            background: rgba(184, 134, 11, 0.1);
            border: 2px solid #B8860B;
            border-radius: 10px;
            margin-bottom: 40px;
        }}

        h1 {{
            color: #FFD700;
            font-size: 3em;
            letter-spacing: 0.3em;
            text-shadow: 0 0 20px rgba(255, 215, 0, 0.5);
            margin-bottom: 10px;
        }}

        .subtitle {{
            color: #B87333;
            font-size: 1.2em;
            letter-spacing: 0.2em;
        }}

        .stats {{
            display: flex;
            justify-content: center;
            gap: 40px;
            margin-top: 20px;
            padding: 20px;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 5px;
        }}

        .stat {{
            text-align: center;
        }}

        .stat-value {{
            font-size: 2em;
            color: #00CED1;
            font-weight: bold;
        }}

        .stat-label {{
            font-size: 0.9em;
            color: #B8860B;
            margin-top: 5px;
        }}

        .category {{
            margin-bottom: 60px;
        }}

        .category-header {{
            background: linear-gradient(90deg, #B8860B 0%, #665D1E 100%);
            padding: 15px 25px;
            border-radius: 8px;
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .category-title {{
            font-size: 2em;
            color: #0A1628;
            text-transform: uppercase;
            letter-spacing: 0.2em;
        }}

        .category-count {{
            font-size: 1.2em;
            color: #0A1628;
            background: rgba(255, 255, 255, 0.2);
            padding: 5px 15px;
            border-radius: 20px;
        }}

        .elements-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 30px;
        }}

        .element-card {{
            background: rgba(26, 47, 58, 0.8);
            border: 2px solid #665D1E;
            border-radius: 10px;
            padding: 20px;
            transition: all 0.3s ease;
            cursor: pointer;
        }}

        .element-card:hover {{
            transform: translateY(-5px);
            border-color: #FFD700;
            box-shadow: 0 10px 30px rgba(255, 215, 0, 0.3);
        }}

        .element-preview {{
            width: 100%;
            height: 200px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 5px;
            margin-bottom: 15px;
            position: relative;
            overflow: hidden;
        }}

        .element-preview img {{
            max-width: 90%;
            max-height: 90%;
            filter: drop-shadow(0 0 10px rgba(184, 134, 11, 0.5));
        }}

        .element-name {{
            font-size: 1.1em;
            color: #B87333;
            margin-bottom: 10px;
            text-align: center;
            word-break: break-word;
        }}

        .element-sizes {{
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
            justify-content: center;
        }}

        .size-badge {{
            background: rgba(0, 206, 209, 0.2);
            color: #00CED1;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.8em;
            border: 1px solid #00CED1;
        }}

        .modal {{
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.9);
            z-index: 1000;
            align-items: center;
            justify-content: center;
        }}

        .modal.active {{
            display: flex;
        }}

        .modal-content {{
            background: #1A2F3A;
            padding: 30px;
            border-radius: 10px;
            border: 2px solid #FFD700;
            max-width: 90%;
            max-height: 90%;
            overflow: auto;
        }}

        .modal-image {{
            max-width: 100%;
            margin-bottom: 20px;
        }}

        .modal-info {{
            color: #B8860B;
        }}

        .close-modal {{
            background: #B8860B;
            color: #0A1628;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1em;
            font-family: 'Courier New', monospace;
            margin-top: 20px;
        }}

        .close-modal:hover {{
            background: #FFD700;
        }}

        .search-container {{
            margin-bottom: 30px;
            text-align: center;
        }}

        .search-input {{
            background: rgba(26, 47, 58, 0.8);
            border: 2px solid #665D1E;
            color: #B8860B;
            padding: 15px 30px;
            border-radius: 25px;
            font-size: 1.1em;
            width: 100%;
            max-width: 500px;
            font-family: 'Courier New', monospace;
        }}

        .search-input:focus {{
            outline: none;
            border-color: #FFD700;
            box-shadow: 0 0 20px rgba(255, 215, 0, 0.3);
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>SYNAPTIK</h1>
        <div class="subtitle">UI ELEMENT CATALOG</div>
        <div class="stats">
            <div class="stat">
                <div class="stat-value">{sum(len(items) for items in elements.values())}</div>
                <div class="stat-label">TOTAL ELEMENTS</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len(elements)}</div>
                <div class="stat-label">CATEGORIES</div>
            </div>
            <div class="stat">
                <div class="stat-value">{datetime.now().strftime('%Y-%m-%d')}</div>
                <div class="stat-label">GENERATED</div>
            </div>
        </div>
    </div>

    <div class="search-container">
        <input type="text" class="search-input" id="searchInput" placeholder="Search elements...">
    </div>
"""

        # Generate categories
        for category, items in sorted(elements.items()):
            html += f"""
    <div class="category" data-category="{category}">
        <div class="category-header">
            <div class="category-title">{category}</div>
            <div class="category-count">{len(items)} elements</div>
        </div>
        <div class="elements-grid">
"""

            for element in sorted(items, key=lambda x: x['name']):
                sizes_html = ''.join([f'<span class="size-badge">{size}px</span>'
                                     for size in element['sizes']])

                html += f"""
            <div class="element-card" data-name="{element['name']}"
                 onclick="showModal('{element['preview']}', '{element['name']}', '{json.dumps(element['files'])}')">
                <div class="element-preview">
                    <img src="{element['preview']}" alt="{element['name']}">
                </div>
                <div class="element-name">{element['name']}</div>
                <div class="element-sizes">
                    {sizes_html}
                </div>
            </div>
"""

            html += """
        </div>
    </div>
"""

        # Add modal and scripts
        html += """
    <div class="modal" id="modal" onclick="closeModal(event)">
        <div class="modal-content" onclick="event.stopPropagation()">
            <img class="modal-image" id="modalImage" src="">
            <div class="modal-info">
                <h2 id="modalTitle"></h2>
                <div id="modalSizes"></div>
            </div>
            <button class="close-modal" onclick="closeModal()">CLOSE</button>
        </div>
    </div>

    <script>
        function showModal(imagePath, name, filesJson) {
            const modal = document.getElementById('modal');
            const modalImage = document.getElementById('modalImage');
            const modalTitle = document.getElementById('modalTitle');
            const modalSizes = document.getElementById('modalSizes');

            modalImage.src = imagePath;
            modalTitle.textContent = name;

            const files = JSON.parse(filesJson);
            let sizesHtml = '<h3>Available Sizes:</h3><ul>';
            for (const [size, path] of Object.entries(files)) {
                sizesHtml += `<li>${size}px: ${path}</li>`;
            }
            sizesHtml += '</ul>';
            modalSizes.innerHTML = sizesHtml;

            modal.classList.add('active');
        }

        function closeModal(event) {
            const modal = document.getElementById('modal');
            modal.classList.remove('active');
        }

        // Search functionality
        document.getElementById('searchInput').addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const cards = document.querySelectorAll('.element-card');

            cards.forEach(card => {
                const name = card.dataset.name.toLowerCase();
                if (name.includes(searchTerm)) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                closeModal();
            }
        });
    </script>
</body>
</html>
"""

        # Save HTML file
        output_file = self.catalog_dir / "index.html"
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w') as f:
            f.write(html)

        return output_file

def main():
    import sys
    project_root = sys.argv[1] if len(sys.argv) > 1 else '/Users/noisebox/Repos/GenerativeMIDI'

    generator = VisualCatalogGenerator(project_root)
    output_file = generator.generate_html_catalog()

    print(f"✅ Visual catalog generated: {output_file}")
    print(f"🌐 Open in browser: file://{output_file.absolute()}")

if __name__ == "__main__":
    main()
