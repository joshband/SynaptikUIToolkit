#!/bin/bash
# Extract all UI elements from mockups and process existing extracted elements

set -e

PROJECT_ROOT="/Users/noisebox/Repos/GenerativeMIDI"
EXTRACTED_DIR="$PROJECT_ROOT/art/extracted"
UI_READY_DIR="$PROJECT_ROOT/art/ui-ready"

echo "======================================"
echo "Extracting All UI Elements"
echo "======================================"
echo ""

# Process all extracted elements that haven't been made UI-ready
echo "📦 Processing extracted elements..."

categories=("knobs" "sliders" "buttons" "frames" "decorative" "panels" "indicators")

for category in "${categories[@]}"; do
    extracted_cat="$EXTRACTED_DIR/$category"
    ui_ready_cat="$UI_READY_DIR/$category"

    if [ -d "$extracted_cat" ]; then
        echo ""
        echo "Processing category: $category"

        # Create output directory
        mkdir -p "$ui_ready_cat"

        # Process each raw image
        for raw_file in "$extracted_cat"/*_raw.png "$extracted_cat"/*_raw.jpg; do
            if [ -f "$raw_file" ]; then
                filename=$(basename "$raw_file")
                basename_file="${filename%_raw.*}"

                echo "  → Processing: $basename_file"

                # Create 4 sizes: 64, 128, 256, 512
                for size in 64 128 256 512; do
                    output_file="$ui_ready_cat/${basename_file}_${size}.png"

                    magick "$raw_file" \
                        -fuzz 20% \
                        -transparent white \
                        -background none \
                        -resize "${size}x${size}" \
                        -gravity center \
                        -extent "${size}x${size}" \
                        "$output_file" 2>/dev/null

                    if [ $? -eq 0 ]; then
                        echo "    ✓ Created ${size}px variant"
                    fi
                done
            fi
        done
    fi
done

echo ""
echo "======================================"
echo "✅ Extraction Complete!"
echo "======================================"
echo ""

# Generate catalog
echo "📊 Generating visual catalog..."
python3 "$PROJECT_ROOT/art/tools/create_visual_catalog.py"

echo ""
echo "🎉 All done! Check art/ui-ready/ for processed elements"
echo "📖 Open art/catalog/index.html to view the catalog"
