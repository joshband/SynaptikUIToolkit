# SYNAPTIK UI Toolkit

> Victorian steampunk UI asset library and extraction pipeline for audio plugins

A complete toolkit for generating, processing, and managing UI assets for JUCE audio plugins. Features transparent PNG elements, multi-size variants, and an interactive visual catalog.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ✨ Features

- **156 UI Elements** - Knobs, sliders, buttons, frames, panels, decorative elements
- **Transparent Backgrounds** - Clean alpha channel extraction from concept art
- **Multi-Size Variants** - 64px, 128px, 256px, 512px for different use cases
- **Interactive Catalog** - HTML browser to preview all assets
- **Extraction Pipeline** - Automated ImageMagick-based processing
- **JUCE Integration** - Ready-to-use in JUCE audio plugin projects
- **Theme Support** - Organized by visual theme (Victorian Steampunk included)

## 🎨 Available Themes

### Victorian Steampunk
Gilded brass, copper, and aether cyan aesthetic inspired by Victorian-era instruments and steampunk machinery.

**Elements**:
- 6 Rotary knobs (astrolabe, clock-face, ornate filigree)
- 4 Sliders (brass tracks, aether pointers)
- 2 Buttons (ornate toggles)
- 7 Frames (Art Deco panels, oval Victorian borders)
- 3 Panels (brass section backgrounds)
- 134 Decorative elements (ornaments, textures, filigree)

**Color Palette**:
- Abyss Navy `#0A1628`
- Brass Aged `#B8860B`
- Gold Temple `#FFD700`
- Copper Steam `#B87333`
- Aether Cyan `#00CED1`

## 📦 Installation

### As Git Submodule (Recommended)

```bash
# Add to your JUCE project
cd YourAudioPlugin
git submodule add https://github.com/YOUR_USERNAME/SynaptikUIToolkit.git art

# Update submodule
git submodule update --init --recursive
```

### Manual Download

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/SynaptikUIToolkit.git
cd SynaptikUIToolkit
```

## 🚀 Quick Start

### 1. Browse the Catalog

```bash
# Open interactive HTML catalog
open catalog/index.html
```

### 2. Use in JUCE Project

```cpp
// Load UI element
juce::Image knob = juce::ImageCache::getFromFile(
    File("art/themes/victorian-steampunk/ui-elements/knobs/knob_astrolabe_rings_128.png")
);

// Draw in your CustomLookAndFeel
void drawRotarySlider(juce::Graphics& g, int x, int y, ...) {
    g.drawImageAt(knob, x, y);
}
```

### 3. Extract Your Own Assets

```bash
# Process images with transparent backgrounds
cd tools
bash reprocess_decorative_transparent.sh
```

## 📂 Directory Structure

```
SynaptikUIToolkit/
├── themes/
│   └── victorian-steampunk/       # Victorian steampunk theme
│       ├── ui-elements/           # 156 elements × 4 sizes
│       │   ├── knobs/
│       │   ├── sliders/
│       │   ├── buttons/
│       │   ├── frames/
│       │   ├── panels/
│       │   └── decorative/
│       ├── mockups/               # Concept art references
│       └── reference/             # Original source photos
│
├── tools/                         # Processing scripts
│   ├── reprocess_decorative_transparent.sh
│   ├── process_all_originals.sh
│   ├── create_visual_catalog.py
│   └── audit_and_cleanup.py
│
├── catalog/                       # Visual asset browser
│   ├── index.html
│   └── ui_elements.json
│
├── docs/                          # Documentation
│   ├── JUCE_INTEGRATION.md
│   ├── EXTRACTION_GUIDE.md
│   └── ADDING_THEMES.md
│
└── examples/                      # Sample code
    ├── JUCELookAndFeel.cpp
    └── CMakeLists.txt
```

## 🎯 Use Cases

### Audio Plugin Development
- JUCE-based synthesizers, effects, MIDI processors
- Custom LookAndFeel implementations
- Branded plugin interfaces

### UI Mockups
- Rapid prototyping of plugin interfaces
- Visual design exploration
- Client presentations

### Asset Management
- Centralized asset library across multiple plugins
- Version-controlled UI elements
- Theme switching between projects

## 🔧 Tools

### Extraction Scripts

**`reprocess_decorative_transparent.sh`** - Aggressive background removal
```bash
bash tools/reprocess_decorative_transparent.sh
```
- Multi-color chroma key removal
- Alpha channel refinement
- Edge trimming and cleanup

**`process_all_originals.sh`** - Batch process reference images
```bash
bash tools/process_all_originals.sh
```

**`create_visual_catalog.py`** - Generate HTML catalog
```bash
python3 tools/create_visual_catalog.py
```

### Audit Tools

**`audit_and_cleanup.py`** - Verify asset organization
```bash
python3 tools/audit_and_cleanup.py
```

## 📖 Documentation

- **[JUCE Integration Guide](docs/JUCE_INTEGRATION.md)** - How to use assets in JUCE projects
- **[Extraction Guide](docs/EXTRACTION_GUIDE.md)** - Creating transparent UI elements
- **[Adding Themes](docs/ADDING_THEMES.md)** - Contributing new visual themes
- **[Asset Specifications](docs/SPECIFICATIONS.md)** - File naming, sizes, formats

## 💡 Examples

### Basic Knob Implementation

```cpp
class VictorianLookAndFeel : public juce::LookAndFeel_V4 {
private:
    juce::Image knobImage;

public:
    VictorianLookAndFeel() {
        knobImage = juce::ImageCache::getFromFile(
            File("art/themes/victorian-steampunk/ui-elements/knobs/knob_astrolabe_rings_128.png")
        );
    }

    void drawRotarySlider(juce::Graphics& g, int x, int y, int width, int height,
                         float sliderPos, float rotaryStartAngle, float rotaryEndAngle,
                         juce::Slider& slider) override {
        auto centreX = x + width * 0.5f;
        auto centreY = y + height * 0.5f;
        auto angle = rotaryStartAngle + sliderPos * (rotaryEndAngle - rotaryStartAngle);

        // Draw knob with rotation
        juce::Graphics::ScopedSaveState ss(g);
        g.addTransform(juce::AffineTransform::rotation(angle, centreX, centreY));
        g.drawImageAt(knobImage, x, y);
    }
};
```

### CMake Integration

```cmake
# Copy UI assets to build directory
add_custom_command(TARGET YourPlugin POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
        ${CMAKE_SOURCE_DIR}/art/themes/victorian-steampunk/ui-elements
        $<TARGET_FILE_DIR:YourPlugin>/assets
)
```

## 🤝 Contributing

Contributions welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Adding New Themes
1. Create `themes/your-theme-name/` directory
2. Add UI elements in standard structure (knobs/, sliders/, etc.)
3. Include mockups and documentation
4. Submit pull request

### Improving Extraction Tools
- Better background removal algorithms
- Support for additional file formats
- Automated element detection

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

### Assets License
UI assets are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ⚠️ Attribution required

## 🙏 Credits

- **Concept Art**: Generated visual concepts for Victorian steampunk aesthetic
- **Extraction Pipeline**: ImageMagick-based transparent background removal
- **JUCE Framework**: Cross-platform audio plugin framework

## 🔗 Links

- **Documentation**: [Full Docs](docs/)
- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/SynaptikUIToolkit/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/SynaptikUIToolkit/discussions)

## 📊 Stats

- **156 UI Elements** across 6 categories
- **624 PNG Files** (4 size variants each)
- **~142 MB** total size
- **100% Transparent** backgrounds
- **JUCE-Ready** for immediate use

---

Made with ⚙️ for audio plugin developers

**Related Projects**:
- [GenerativeMIDI](https://github.com/YOUR_USERNAME/GenerativeMIDI) - Example usage in production plugin
