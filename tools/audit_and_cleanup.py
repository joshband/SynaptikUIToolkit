#!/usr/bin/env python3
"""
Audit all concept art and create a cleanup/organization plan.

This script:
1. Analyzes all synaptyk original concept images
2. Identifies what UI elements have been extracted
3. Identifies what still needs extraction
4. Creates a cleanup plan for bloated/unused files
5. Generates a final organized structure
"""

import sys
from pathlib import Path
from typing import Dict, List, Set
import json

class ArtAudit:
    """Audit and cleanup art directory"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.art_dir = self.project_root / "art"

        # Directory structure
        self.mockups_dir = self.art_dir / "mockups"
        self.extracted_dir = self.art_dir / "extracted"
        self.ui_ready_dir = self.art_dir / "ui-ready"

        # Original concept art (the source images)
        self.concept_images = []

        # Extracted elements
        self.extracted_elements = {}

        # UI-ready elements (processed)
        self.ui_ready_elements = {}

        # Files to clean up
        self.cleanup_list = []

    def scan_all(self):
        """Scan all directories"""
        print("=" * 70)
        print("SYNAPTIK ART AUDIT")
        print("=" * 70)

        self._scan_concept_images()
        self._scan_extracted()
        self._scan_ui_ready()
        self._identify_cleanup()

        print("\n" + "=" * 70)
        print("AUDIT COMPLETE")
        print("=" * 70)

    def _scan_concept_images(self):
        """Scan original concept images"""
        print("\n📸 ORIGINAL CONCEPT IMAGES")
        print("-" * 70)

        for img_file in sorted(self.mockups_dir.glob("synaptyk_*")):
            if img_file.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                size_mb = img_file.stat().st_size / (1024 * 1024)
                self.concept_images.append({
                    'path': img_file,
                    'name': img_file.name,
                    'size_mb': size_mb
                })
                print(f"   ✓ {img_file.name:<25} {size_mb:>6.2f} MB")

        total_mb = sum(img['size_mb'] for img in self.concept_images)
        print(f"\n   Total: {len(self.concept_images)} images, {total_mb:.2f} MB")

    def _scan_extracted(self):
        """Scan extracted raw elements"""
        print("\n🔧 EXTRACTED RAW ELEMENTS")
        print("-" * 70)

        if not self.extracted_dir.exists():
            print("   ⚠️  No extracted directory found")
            return

        for category_dir in sorted(self.extracted_dir.iterdir()):
            if not category_dir.is_dir():
                continue

            category = category_dir.name
            elements = list(category_dir.glob("*_raw.*"))

            if elements:
                self.extracted_elements[category] = elements
                print(f"\n   {category.upper()}:")
                for elem in sorted(elements):
                    print(f"      • {elem.name}")

        total = sum(len(elems) for elems in self.extracted_elements.values())
        print(f"\n   Total: {total} raw extracted elements")

    def _scan_ui_ready(self):
        """Scan UI-ready processed elements"""
        print("\n✨ UI-READY PROCESSED ELEMENTS")
        print("-" * 70)

        if not self.ui_ready_dir.exists():
            print("   ⚠️  No ui-ready directory found")
            return

        for category_dir in sorted(self.ui_ready_dir.iterdir()):
            if not category_dir.is_dir():
                continue

            category = category_dir.name

            # Group by base name
            elements = {}
            for img_file in category_dir.glob("*.png"):
                parts = img_file.stem.split('_')
                if parts[-1].isdigit():
                    base_name = '_'.join(parts[:-1])
                    size = int(parts[-1])

                    if base_name not in elements:
                        elements[base_name] = []
                    elements[base_name].append(size)

            if elements:
                self.ui_ready_elements[category] = elements
                print(f"\n   {category.upper()}:")
                for base_name, sizes in sorted(elements.items()):
                    sizes_str = ', '.join(f"{s}px" for s in sorted(sizes))
                    print(f"      • {base_name:<35} [{sizes_str}]")

        total = sum(len(elems) for elems in self.ui_ready_elements.values())
        total_files = sum(
            sum(len(sizes) for sizes in cat.values())
            for cat in self.ui_ready_elements.values()
        )
        print(f"\n   Total: {total} unique elements ({total_files} files)")

    def _identify_cleanup(self):
        """Identify files to clean up"""
        print("\n🧹 CLEANUP IDENTIFICATION")
        print("-" * 70)

        # Check for generated mockups (concept_*.png) vs original (synaptyk_*.*)
        generated_mockups = list(self.mockups_dir.glob("concept_*.png"))

        if generated_mockups:
            print(f"\n   Generated mockups (can be regenerated):")
            for mockup in sorted(generated_mockups):
                size_mb = mockup.stat().st_size / (1024 * 1024)
                self.cleanup_list.append({
                    'path': mockup,
                    'reason': 'Generated mockup (can recreate)',
                    'size_mb': size_mb
                })
                print(f"      • {mockup.name:<30} {size_mb:>6.2f} MB")

        # Check for empty categories
        for category_dir in self.ui_ready_dir.glob("*"):
            if category_dir.is_dir():
                contents = list(category_dir.glob("*"))
                if not contents:
                    self.cleanup_list.append({
                        'path': category_dir,
                        'reason': 'Empty directory',
                        'size_mb': 0
                    })
                    print(f"      • {category_dir.name}/ (empty)")

        # Check for the interactive mockup viewer HTML (not needed if user doesn't want it)
        mockup_viewer = self.art_dir / "catalog" / "mockup_viewer.html"
        if mockup_viewer.exists():
            size_kb = mockup_viewer.stat().st_size / 1024
            print(f"\n   Interactive mockup viewer:")
            print(f"      • mockup_viewer.html ({size_kb:.1f} KB)")
            print(f"        Note: User wanted static mockups from synaptyk images,")
            print(f"              not interactive drag-and-drop tool")

    def generate_extraction_plan(self):
        """Generate plan for what still needs to be extracted"""
        print("\n📋 EXTRACTION PLAN")
        print("-" * 70)

        # Categories we should have
        expected_categories = {
            'knobs': 'Rotary controls',
            'sliders': 'Vertical/horizontal sliders',
            'buttons': 'Toggle switches, buttons',
            'frames': 'Pattern visualizer frames',
            'panels': 'Section backgrounds',
            'labels': 'Brass label plates',
            'decorative': 'Ornamental elements',
            'indicators': 'LEDs, status lights'
        }

        print("\n   Expected UI element categories:")
        for category, description in expected_categories.items():
            has_extracted = category in self.extracted_elements
            has_ready = category in self.ui_ready_elements

            status = "✓" if (has_extracted or has_ready) else "✗"
            count = len(self.ui_ready_elements.get(category, {}))

            print(f"      {status} {category:<15} - {description:<35} ({count} elements)")

        # Suggest what to extract from each synaptyk image
        print("\n   Suggested extractions from concept images:")

        extraction_suggestions = {
            'synaptyk_01.png': [
                'Main rotary knobs (LFO, SWING, SR+NCE)',
                'Waveform display frame',
                'Hexagonal pattern visualizer frame',
                'Aether crystal sliders (DYNAMICS section)',
                'Brass label plates (EUCLIDEAN, TONE, etc.)',
                'Corner decorative elements'
            ],
            'synaptyk_02.jpg': [
                'Rotary knobs with aether glow',
                'Neural pattern visualizer frames (2 types)',
                'Small indicator buttons (DYNAMICS section)',
                'Brass panel borders',
                'Top decorative header elements'
            ],
            'synaptyk_05.jpeg': [
                'Large ornate knobs (multiple styles)',
                'Brass panel textures',
                'Vertical sliders',
                'Toggle switches',
                'Label plates with engraving',
                'Decorative corners and borders'
            ]
        }

        for img_name, suggestions in extraction_suggestions.items():
            print(f"\n      {img_name}:")
            for suggestion in suggestions:
                print(f"         • {suggestion}")

    def generate_cleanup_script(self):
        """Generate cleanup shell script"""
        script_path = self.art_dir / "tools" / "cleanup_bloat.sh"

        script_content = """#!/bin/bash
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

"""

        if self.cleanup_list:
            script_content += "\n# Remove generated mockups\n"
            for item in self.cleanup_list:
                if item['path'].is_file():
                    script_content += f'rm "{item["path"]}"\n'
                    script_content += f'echo "   ✓ Removed {item["path"].name}"\n'
                elif item['path'].is_dir():
                    script_content += f'rmdir "{item["path"]}"\n'
                    script_content += f'echo "   ✓ Removed {item["path"].name}/"\n'

        script_content += """
echo ""
echo "✅ Cleanup complete!"
echo ""
echo "Original concept images preserved:"
ls -lh "$ARTDIR/mockups/synaptyk_"*
"""

        script_path.write_text(script_content)
        script_path.chmod(0o755)

        print(f"\n📝 Generated cleanup script: {script_path}")
        return script_path

    def generate_reorganization_plan(self):
        """Generate reorganization plan"""
        print("\n📐 REORGANIZATION PLAN")
        print("-" * 70)

        print("""
   Recommended structure:

   art/
   ├── concept/                    # Original concept images (SOURCE)
   │   ├── synaptyk_01.png         # Main UI concept
   │   ├── synaptyk_02.jpg         # Alternative layout
   │   ├── synaptyk_05.jpeg        # Detailed elements
   │   └── ... (all synaptyk_*.*)
   │
   ├── ui-elements/                # Extracted & processed UI elements
   │   ├── knobs/
   │   │   ├── knob_astrolabe_64.png
   │   │   ├── knob_astrolabe_128.png
   │   │   └── ...
   │   ├── sliders/
   │   ├── buttons/
   │   ├── frames/
   │   └── decorative/
   │
   ├── catalog/                    # Visual reference catalog
   │   ├── index.html              # Browse all elements
   │   └── README.md
   │
   └── tools/                      # Generation scripts
       ├── extract_priority_assets.sh
       ├── create_visual_catalog.py
       └── audit_and_cleanup.py

   Actions needed:
   1. Move synaptyk_*.* from mockups/ to concept/
   2. Consolidate extracted/ and ui-ready/ into ui-elements/
   3. Remove generated mockups (concept_*.png)
   4. Remove unused tools (mockup_viewer.html, generate_ui_mockups.py)
   5. Update catalog to point to new paths
        """)

    def generate_report(self):
        """Generate full audit report"""
        report_path = self.art_dir / "AUDIT_REPORT.md"

        report = f"""# SYNAPTIK Art Audit Report

Generated: {Path(__file__).name}

## Summary

### Original Concept Images
- **Count**: {len(self.concept_images)} images
- **Total Size**: {sum(img['size_mb'] for img in self.concept_images):.2f} MB
- **Location**: `art/mockups/synaptyk_*`

### Extracted Elements
- **Categories**: {len(self.extracted_elements)}
- **Total Raw Files**: {sum(len(elems) for elems in self.extracted_elements.values())}
- **Location**: `art/extracted/`

### UI-Ready Elements
- **Categories**: {len(self.ui_ready_elements)}
- **Unique Elements**: {sum(len(elems) for elems in self.ui_ready_elements.values())}
- **Total Files**: {sum(sum(len(sizes) for sizes in cat.values()) for cat in self.ui_ready_elements.values())}
- **Location**: `art/ui-ready/`

## Inventory

### Concept Images
"""

        for img in self.concept_images:
            report += f"\n- **{img['name']}** ({img['size_mb']:.2f} MB)"

        report += "\n\n### Extracted Elements\n"
        for category, elements in sorted(self.extracted_elements.items()):
            report += f"\n**{category}**: {len(elements)} files\n"
            for elem in sorted(elements):
                report += f"- {elem.name}\n"

        report += "\n### UI-Ready Elements\n"
        for category, elements in sorted(self.ui_ready_elements.items()):
            report += f"\n**{category}**: {len(elements)} elements\n"
            for base_name, sizes in sorted(elements.items()):
                sizes_str = ', '.join(f"{s}px" for s in sorted(sizes))
                report += f"- {base_name} [{sizes_str}]\n"

        report += "\n## Cleanup Recommendations\n"
        if self.cleanup_list:
            total_cleanup_mb = sum(item['size_mb'] for item in self.cleanup_list)
            report += f"\nTotal cleanup size: {total_cleanup_mb:.2f} MB\n\n"
            for item in self.cleanup_list:
                report += f"- **{item['path'].name}** - {item['reason']} ({item['size_mb']:.2f} MB)\n"
        else:
            report += "\nNo cleanup needed!\n"

        report += """
## Next Steps

1. **Extract remaining UI elements** from concept images
2. **Run cleanup script** to remove bloat
3. **Reorganize directory structure** (see reorganization plan)
4. **Update catalog** with new paths
5. **Document** which concept image each element came from

## Files to Keep

✅ All `synaptyk_*.{png,jpg,jpeg}` - Original concept art (SOURCE OF TRUTH)
✅ All `ui-ready/**/*.png` - Processed UI elements for JUCE
✅ `catalog/index.html` - Visual reference catalog
✅ `tools/extract_priority_assets.sh` - Extraction pipeline
✅ `tools/create_visual_catalog.py` - Catalog generator

## Files to Remove

❌ `mockups/concept_*.png` - Generated mockups (can recreate)
❌ `catalog/mockup_viewer.html` - Interactive tool (not needed)
❌ `tools/generate_ui_mockups.py` - Mockup generator (not needed)
❌ `tools/hybrid_ui_generator.py` - DALL-E generator (not needed)

"""

        report_path.write_text(report)
        print(f"\n📄 Generated audit report: {report_path}")
        return report_path


def main():
    # Detect project root
    script_path = Path(__file__).resolve()
    project_root = script_path.parent.parent.parent

    # Run audit
    audit = ArtAudit(str(project_root))
    audit.scan_all()
    audit.generate_extraction_plan()
    audit.generate_reorganization_plan()

    # Generate outputs
    print("\n" + "=" * 70)
    print("GENERATING OUTPUTS")
    print("=" * 70)

    cleanup_script = audit.generate_cleanup_script()
    report = audit.generate_report()

    print("\n" + "=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print(f"""
   1. Review audit report: {report}
   2. Run cleanup script: {cleanup_script}
   3. Extract remaining UI elements from concept images
   4. Reorganize directory structure
   5. Update catalog
    """)

    return 0

if __name__ == "__main__":
    sys.exit(main())
