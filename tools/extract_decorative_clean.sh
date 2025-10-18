#!/bin/bash
#
# Extract decorative elements with aggressive background removal
# Creates clean, isolated UI elements with transparency
#
# This script uses advanced ImageMagick techniques:
# - Chroma key background removal (multiple colors)
# - Edge detection and trimming
# - Alpha channel cleanup
# - Proper centering in canvas
#

set -e

ARTDIR="/Users/noisebox/Repos/GenerativeMIDI/art"
ORIGINAL_DIR="$ARTDIR/original/decorative"
OUTPUT_DIR="$ARTDIR/ui-elements/decorative"

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "🎨 Extracting Decorative Elements (Clean Isolation)"
echo "========================================================================"
echo ""
echo "Source: $ORIGINAL_DIR"
echo "Output: $OUTPUT_DIR"
echo ""
echo "Processing modes:"
echo "  1. Aggressive background removal (chroma key)"
echo "  2. Edge trim and cleanup"
echo "  3. Alpha channel refinement"
echo "  4. Multiple size variants"
echo ""

# Count images
total=$(find "$ORIGINAL_DIR" -type f \( -name "*.JPG" -o -name "*.jpg" \) | wc -l | tr -d ' ')
echo "Total images: $total"
echo ""

processed=0
skipped=0

# Process each image
find "$ORIGINAL_DIR" -type f \( -name "*.JPG" -o -name "*.jpg" \) | sort | while read img_file; do
    filename=$(basename "$img_file")
    basename="${filename%.*}"
    clean_name=$(echo "$basename" | tr '[:upper:]' '[:lower:]' | tr ' ' '_')

    # Check if already processed
    if [ -f "$OUTPUT_DIR/${clean_name}_128.png" ]; then
        echo "⏭️  $filename (already processed)"
        ((skipped++))
        continue
    fi

    echo "🔧 $filename → ${clean_name}..."

    # Temporary working file
    temp_work="/tmp/extract_work_${clean_name}.png"
    temp_trimmed="/tmp/extract_trimmed_${clean_name}.png"
    temp_alpha="/tmp/extract_alpha_${clean_name}.png"

    # Step 1: Aggressive background removal
    # Try multiple background colors (gray, blue-gray, teal, white)
    magick "$img_file" \
        -fuzz 25% \
        \( +clone -fill "rgb(128,128,128)" -colorize 100 \) \
        \( -clone 0 -fuzz 25% -transparent "rgb(128,140,145)" \) \
        -delete 0,1 \
        \( +clone -fuzz 25% -transparent "rgb(90,110,115)" \) \
        -delete 0 \
        \( +clone -fuzz 30% -transparent "rgb(60,90,95)" \) \
        -delete 0 \
        -background none \
        -alpha remove -alpha on \
        "$temp_work" 2>/dev/null

    if [ ! -f "$temp_work" ]; then
        echo "   ⚠️  Background removal failed, trying simple transparency"
        # Fallback: simple fuzz transparency
        magick "$img_file" \
            -fuzz 30% \
            -transparent white \
            -fuzz 25% \
            -transparent "rgb(90,110,115)" \
            -background none \
            "$temp_work" 2>/dev/null
    fi

    # Step 2: Trim excess transparency and add border back
    magick "$temp_work" \
        -trim \
        +repage \
        -bordercolor none \
        -border 10 \
        "$temp_trimmed" 2>/dev/null

    # Step 3: Refine alpha channel (remove semi-transparent artifacts)
    magick "$temp_trimmed" \
        -channel A \
        -threshold 25% \
        +channel \
        -alpha on \
        "$temp_alpha" 2>/dev/null

    # Step 4: Generate size variants
    success=0
    for size in 64 128 256 512; do
        output_file="$OUTPUT_DIR/${clean_name}_${size}.png"

        magick "$temp_alpha" \
            -background none \
            -resize "${size}x${size}" \
            -gravity center \
            -extent "${size}x${size}" \
            "$output_file" 2>/dev/null

        if [ -f "$output_file" ]; then
            ((success++))
        fi
    done

    if [ $success -eq 4 ]; then
        echo "   ✅ Extracted and created 4 sizes"
        ((processed++))
    else
        echo "   ⚠️  Partial success ($success/4 sizes)"
    fi

    # Cleanup temp files
    rm -f "$temp_work" "$temp_trimmed" "$temp_alpha"
done

echo ""
echo "========================================================================"
echo "✅ Extraction Complete!"
echo "   Processed: $processed images"
echo "   Skipped: $skipped images (already processed)"
echo "========================================================================"
echo ""
echo "Next steps:"
echo "   1. Review extracted elements: open $OUTPUT_DIR"
echo "   2. Regenerate catalog: python3 $ARTDIR/tools/create_visual_catalog.py"
echo "   3. Remove poorly extracted elements manually if needed"
echo ""
