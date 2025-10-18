#!/bin/bash
# Auto-generated cleanup script
# Removes bloated/unnecessary files from art directory

set -e

ARTDIR="/Users/noisebox/Repos/GenerativeMIDI/art"

echo "🧹 SYNAPTIK Art Cleanup"
echo "======================="
echo ""
echo "This will remove:"
echo "  - Generated mockups (can be recreated)"
echo "  - Empty directories"
echo "  - Unused tools/files"
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled"
    exit 0
fi


# Remove generated mockups
rm "/Users/noisebox/Repos/GenerativeMIDI/art/mockups/concept_1_classic.png"
echo "   ✓ Removed concept_1_classic.png"
rm "/Users/noisebox/Repos/GenerativeMIDI/art/mockups/concept_2_modular.png"
echo "   ✓ Removed concept_2_modular.png"
rm "/Users/noisebox/Repos/GenerativeMIDI/art/mockups/concept_3_vertical.png"
echo "   ✓ Removed concept_3_vertical.png"

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "Original concept images preserved:"
ls -lh "$ARTDIR/mockups/synaptyk_"*
