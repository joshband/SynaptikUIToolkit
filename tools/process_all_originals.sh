#!/bin/bash
#
# Process ALL original images into UI-ready elements
# This script extracts and processes images from art/original/
# into art/ui-elements/ with multiple size variants
#

set -e

ARTDIR="/Users/noisebox/Repos/GenerativeMIDI/art"
ORIGINAL_DIR="$ARTDIR/original"
UI_ELEMENTS_DIR="$ARTDIR/ui-elements"

# Ensure output directories exist
mkdir -p "$UI_ELEMENTS_DIR"/{knobs,sliders,buttons,frames,panels,labels,decorative,indicators}

echo "🎨 Processing All Original Images"
echo "========================================================================"
echo ""
echo "Source: $ORIGINAL_DIR"
echo "Output: $UI_ELEMENTS_DIR"
echo ""

# Count total images
total_images=$(find "$ORIGINAL_DIR" -type f \( -name "*.JPG" -o -name "*.jpg" -o -name "*.png" -o -name "*.jpeg" \) | wc -l | tr -d ' ')
echo "Total images to process: $total_images"
echo ""

processed=0
skipped=0

# Process each category
for category in buttons decorative frames knobs panels sliders; do
    category_dir="$ORIGINAL_DIR/$category"
    output_dir="$UI_ELEMENTS_DIR/$category"

    if [ ! -d "$category_dir" ]; then
        echo "⚠️  Skipping $category (not found)"
        continue
    fi

    # Count images in category
    count=$(find "$category_dir" -type f \( -name "*.JPG" -o -name "*.jpg" -o -name "*.png" -o -name "*.jpeg" \) | wc -l | tr -d ' ')

    if [ "$count" -eq 0 ]; then
        echo "⏭️  Skipping $category (no images)"
        continue
    fi

    echo "📂 Processing $category ($count images)"
    echo "────────────────────────────────────────────────────────────────────"

    # Process each image in category
    find "$category_dir" -type f \( -name "*.JPG" -o -name "*.jpg" -o -name "*.png" -o -name "*.jpeg" \) | while read img_file; do
        if [ ! -f "$img_file" ]; then
            continue
        fi

        # Get base name without extension
        filename=$(basename "$img_file")
        basename="${filename%.*}"

        # Clean up name (remove spaces, convert to lowercase)
        clean_name=$(echo "$basename" | tr '[:upper:]' '[:lower:]' | tr ' ' '_' | tr -d '\r')

        # Check if already processed (check if 128px version exists)
        if [ -f "$output_dir/${clean_name}_128.png" ]; then
            echo "   ⏭️  $filename (already processed)"
            ((skipped++))
            continue
        fi

        echo "   ⚙️  $filename → ${clean_name}..."

        # Generate all size variants (64, 128, 256, 512)
        for size in 64 128 256 512; do
            output_file="$output_dir/${clean_name}_${size}.png"

            magick "$img_file" \
                -fuzz 20% \
                -transparent white \
                -background none \
                -resize "${size}x${size}" \
                -gravity center \
                -extent "${size}x${size}" \
                "$output_file" 2>/dev/null

            if [ $? -eq 0 ]; then
                : # Success, continue silently
            else
                echo "      ❌ Failed to create ${size}px"
            fi
        done

        echo "      ✓ Created 4 sizes (64,128,256,512px)"
        ((processed++))
    done

    echo ""
done

echo "========================================================================"
echo "✅ Processing Complete!"
echo "   Processed: $processed images"
echo "   Skipped: $skipped images (already processed)"
echo "   Total UI elements: $(find "$UI_ELEMENTS_DIR" -name "*_128.png" | wc -l | tr -d ' ')"
echo "========================================================================"
echo ""
echo "Next step: Regenerate catalog"
echo "   python3 $ARTDIR/tools/create_visual_catalog.py"
echo ""
