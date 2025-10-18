#!/bin/bash
#
# Reprocess ALL decorative elements with PROPER transparency
# Removes gray/teal backgrounds and creates clean isolated elements
#

set -e

ARTDIR="/Users/noisebox/Repos/GenerativeMIDI/art"
ORIGINAL_DIR="$ARTDIR/original/decorative"
OUTPUT_DIR="$ARTDIR/ui-elements/decorative"

# Backup existing (in case we need to revert)
BACKUP_DIR="$ARTDIR/ui-elements/decorative_backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "🎨 Reprocessing Decorative Elements with Transparency"
echo "========================================================================"
echo ""
echo "Creating backup: $BACKUP_DIR"
cp -r "$OUTPUT_DIR"/* "$BACKUP_DIR/" 2>/dev/null || true
echo "✓ Backup created"
echo ""

# Clear existing decorative elements
rm -f "$OUTPUT_DIR"/*.png
echo "✓ Cleared existing elements"
echo ""

echo "Processing $ORIGINAL_DIR"
echo "========================================================================"

processed=0
failed=0

# Process each image with AGGRESSIVE background removal
find "$ORIGINAL_DIR" -type f \( -name "*.JPG" -o -name "*.jpg" \) | sort | while read img_file; do
    filename=$(basename "$img_file")
    basename="${filename%.*}"
    clean_name=$(echo "$basename" | tr '[:upper:]' '[:lower:]' | tr ' ' '_')

    echo "🔧 $filename..."

    # Temp files
    temp_bg_removed="/tmp/bg_removed_${clean_name}.png"
    temp_trimmed="/tmp/trimmed_${clean_name}.png"

    # STEP 1: Aggressive multi-color background removal
    # Remove gray, blue-gray, teal, and dark backgrounds
    magick "$img_file" \
        -fuzz 20% -fill none \
        -opaque "rgb(90,110,115)" \
        -fuzz 20% -fill none \
        -opaque "rgb(80,100,105)" \
        -fuzz 25% -fill none \
        -opaque "rgb(70,90,95)" \
        -fuzz 30% -fill none \
        -opaque "rgb(60,80,85)" \
        -fuzz 15% -fill none \
        -opaque "rgb(128,128,128)" \
        -alpha set -channel RGBA \
        -fuzz 20% -transparent "rgb(90,110,115)" \
        -fuzz 25% -transparent "rgb(70,90,95)" \
        -fuzz 30% -transparent "rgb(60,80,85)" \
        -background none \
        "$temp_bg_removed" 2>/dev/null

    if [ ! -f "$temp_bg_removed" ]; then
        echo "   ❌ Background removal failed"
        ((failed++))
        continue
    fi

    # STEP 2: Trim transparent edges
    magick "$temp_bg_removed" \
        -trim +repage \
        -bordercolor none -border 5 \
        "$temp_trimmed" 2>/dev/null

    # STEP 3: Generate clean size variants
    success_count=0
    for size in 64 128 256 512; do
        output_file="$OUTPUT_DIR/${clean_name}_${size}.png"

        magick "$temp_trimmed" \
            -background none \
            -resize "${size}x${size}>" \
            -gravity center \
            -extent "${size}x${size}" \
            -alpha on \
            "$output_file" 2>/dev/null

        if [ -f "$output_file" ]; then
            ((success_count++))
        fi
    done

    if [ $success_count -eq 4 ]; then
        echo "   ✅ Created 4 transparent sizes"
        ((processed++))
    else
        echo "   ⚠️  Partial ($success_count/4)"
        ((failed++))
    fi

    # Cleanup
    rm -f "$temp_bg_removed" "$temp_trimmed"
done

echo ""
echo "========================================================================"
echo "✅ Reprocessing Complete!"
echo "   Successful: $processed elements"
echo "   Failed: $failed elements"
echo "   Backup: $BACKUP_DIR"
echo "========================================================================"
echo ""
echo "Next: python3 $ARTDIR/tools/create_visual_catalog.py"
echo ""
