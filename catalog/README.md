# UI Element Visual Catalog

Interactive visual catalog of all SYNAPTIK UI elements for easy reference and mockup design.

## 📖 View the Catalog

**Open in your browser:**
```
file:///Users/noisebox/Repos/GenerativeMIDI/art/catalog/index.html
```

Or double-click: `index.html`

## ✨ Features

- **Interactive Grid**: Visual display of all UI elements
- **Search**: Filter elements by name
- **Click to Expand**: View full details and all size variants
- **Category Organization**: Elements grouped by type
- **Live Statistics**: Total count of elements and categories
- **Victorian Steampunk Theme**: Matches plugin aesthetic

## 🎨 Current Elements

### Knobs (Rotary Controls)
- Astrolabe Rings - Victorian compass-style knob
- Clock Face - Timepiece-inspired knob
- Ornate Filigree - Detailed brass knob

### Sliders (Linear Controls)
- Brass Vertical - Art Deco rail
- Aether Staff Pointer - Crystal-tipped slider thumb

### Buttons
- Cross Ornate - Decorative cross button

### Frames
- Art Deco Panel - Geometric brass frame
- Oval Victorian - Classic oval frame
- Label Brass Plate - Engraved label holder

### Decorative
- Honeycomb Brass - Textured pattern

## 🔄 Regenerating

Update the catalog after adding new elements:

```bash
python3 ../tools/create_visual_catalog.py
```

The catalog auto-scans `/art/ui-ready/` and generates the HTML.

## 📐 Size Variants

All elements available in multiple sizes:
- **64px** - Small icons
- **128px** - Standard UI
- **256px** - Large elements
- **512px** - Retina/high-res

## 🎨 Using for Mockups

1. **Open catalog** in browser
2. **Browse elements** by category
3. **Click element** to see all sizes
4. **Copy file paths** for your mockup tool
5. **Reference visuals** when designing layouts

## 💡 Tips

- Use **search** to quickly find specific elements
- **Click any element** for full-size preview and file paths
- **Press ESC** to close modals
- **Bookmark** the page for quick access

## 🔧 Integration

Elements are ready to use in:
- **JUCE** (ImageCache::getFromFile)
- **Figma/Sketch** (import PNGs)
- **Photoshop** (transparent PNGs)
- **Web mockups** (standard image formats)

Example JUCE code:
```cpp
auto knobImage = juce::ImageCache::getFromFile(
    File("art/ui-ready/knobs/knob_astrolabe_rings_256.png")
);
```

## 📊 Statistics

The catalog shows:
- Total element count
- Categories count
- Generation date

Updated automatically on regeneration.
