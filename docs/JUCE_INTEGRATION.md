# JUCE Integration Guide

How to integrate SYNAPTIK UI Toolkit assets into your JUCE audio plugin projects.

## Installation

### Option 1: Git Submodule (Recommended)

```bash
cd YourJUCEProject
git submodule add https://github.com/YOUR_USERNAME/SynaptikUIToolkit.git art
git submodule update --init --recursive
```

### Option 2: Manual Copy

```bash
# Copy just the assets you need
cp -r SynaptikUIToolkit/themes/victorian-steampunk/ui-elements YourProject/Resources/
```

## Basic Usage

### Load Images in CustomLookAndFeel

```cpp
// CustomLookAndFeel.h
#pragma once
#include <JuceHeader.h>

class VictorianLookAndFeel : public juce::LookAndFeel_V4 {
public:
    VictorianLookAndFeel();

    void drawRotarySlider(...) override;
    void drawLinearSlider(...) override;

private:
    juce::Image knobImage;
    juce::Image sliderTrack;
    juce::Image sliderThumb;

    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(VictorianLookAndFeel)
};
```

```cpp
// CustomLookAndFeel.cpp
#include "CustomLookAndFeel.h"

VictorianLookAndFeel::VictorianLookAndFeel() {
    // Load UI elements
    auto artPath = File::getCurrentWorkingDirectory()
        .getChildFile("art/themes/victorian-steampunk/ui-elements");

    knobImage = juce::ImageCache::getFromFile(
        artPath.getChildFile("knobs/knob_astrolabe_rings_128.png")
    );

    sliderTrack = juce::ImageCache::getFromFile(
        artPath.getChildFile("sliders/slider_brass_vertical_128.png")
    );

    sliderThumb = juce::ImageCache::getFromFile(
        artPath.getChildFile("sliders/pointer_aether_staff_64.png")
    );
}
```

### Rotary Slider with Image

```cpp
void VictorianLookAndFeel::drawRotarySlider(juce::Graphics& g,
                                           int x, int y, int width, int height,
                                           float sliderPos,
                                           float rotaryStartAngle, float rotaryEndAngle,
                                           juce::Slider& slider) {
    if (!knobImage.isValid())
        return;

    auto centreX = x + width * 0.5f;
    auto centreY = y + height * 0.5f;
    auto angle = rotaryStartAngle + sliderPos * (rotaryEndAngle - rotaryStartAngle);

    // Draw knob with rotation
    juce::Graphics::ScopedSaveState ss(g);
    g.addTransform(juce::AffineTransform::rotation(angle, centreX, centreY));
    g.drawImageAt(knobImage,
                  x + (width - knobImage.getWidth()) / 2,
                  y + (height - knobImage.getHeight()) / 2);
}
```

### Linear Slider with Image

```cpp
void VictorianLookAndFeel::drawLinearSlider(juce::Graphics& g,
                                           int x, int y, int width, int height,
                                           float sliderPos,
                                           float minSliderPos, float maxSliderPos,
                                           const juce::Slider::SliderStyle style,
                                           juce::Slider& slider) {
    if (!sliderTrack.isValid() || !sliderThumb.isValid())
        return;

    auto isVertical = slider.isVertical();

    // Draw track
    auto trackX = x + (width - sliderTrack.getWidth()) / 2;
    auto trackY = y;
    g.drawImageAt(sliderTrack, trackX, trackY);

    // Draw thumb at sliderPos
    auto thumbX = trackX + (sliderTrack.getWidth() - sliderThumb.getWidth()) / 2;
    auto thumbY = sliderPos - sliderThumb.getHeight() / 2;
    g.drawImageAt(sliderThumb, thumbX, thumbY);
}
```

## Advanced Usage

### Filmstrip Animation

For smooth knob rotation, use filmstrip images:

```cpp
class FilmstripKnob : public juce::Component {
public:
    FilmstripKnob(juce::Image filmstrip, int numFrames)
        : filmstrip(filmstrip), numFrames(numFrames) {
        frameHeight = filmstrip.getHeight() / numFrames;
    }

    void paint(juce::Graphics& g) override {
        int frame = (int)(value * (numFrames - 1));
        g.drawImage(filmstrip,
                   0, 0, getWidth(), getHeight(),
                   0, frame * frameHeight, filmstrip.getWidth(), frameHeight);
    }

    void setValue(float newValue) {
        value = juce::jlimit(0.0f, 1.0f, newValue);
        repaint();
    }

private:
    juce::Image filmstrip;
    int numFrames;
    int frameHeight;
    float value = 0.5f;
};
```

### Dynamic Size Selection

Choose size based on plugin window size:

```cpp
juce::Image loadKnobForSize(int desiredSize) {
    auto artPath = File::getCurrentWorkingDirectory()
        .getChildFile("art/themes/victorian-steampunk/ui-elements/knobs");

    // Choose closest available size (64, 128, 256, 512)
    int size = 64;
    if (desiredSize > 192) size = 256;
    else if (desiredSize > 96) size = 128;
    else if (desiredSize > 384) size = 512;

    return juce::ImageCache::getFromFile(
        artPath.getChildFile("knob_astrolabe_rings_" + juce::String(size) + ".png")
    );
}
```

### Decorative Frames

Use frames around components:

```cpp
void drawFrameAround(juce::Graphics& g, juce::Rectangle<int> bounds) {
    static auto frame = juce::ImageCache::getFromFile(
        File::getCurrentWorkingDirectory()
            .getChildFile("art/themes/victorian-steampunk/ui-elements/frames/frame_oval_victorian_256.png")
    );

    if (frame.isValid()) {
        // Draw frame scaled to bounds
        g.drawImage(frame, bounds.toFloat(),
                   juce::RectanglePlacement::centred);
    }
}
```

## CMake Integration

### Copy Assets to Build Directory

```cmake
# In your CMakeLists.txt
add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
        ${CMAKE_SOURCE_DIR}/art/themes/victorian-steampunk/ui-elements
        $<TARGET_FILE_DIR:${PROJECT_NAME}>/art/themes/victorian-steampunk/ui-elements
    COMMENT "Copying UI assets to build directory"
)
```

### Embed Assets in Binary

```cmake
# Convert PNGs to BinaryData
juce_add_binary_data(UIAssets SOURCES
    art/themes/victorian-steampunk/ui-elements/knobs/knob_astrolabe_rings_128.png
    art/themes/victorian-steampunk/ui-elements/sliders/slider_brass_vertical_128.png
    # ... add all assets you need
)

target_link_libraries(${PROJECT_NAME} PRIVATE UIAssets)
```

Then load from binary:

```cpp
auto knobImage = juce::ImageCache::getFromMemory(
    BinaryData::knob_astrolabe_rings_128_png,
    BinaryData::knob_astrolabe_rings_128_pngSize
);
```

## Projucer Integration

### Add as Resource Folder

1. Open your `.jucer` file
2. Go to **File Explorer** tab
3. Right-click → **Add Existing Files...**
4. Select `art/themes/victorian-steampunk/ui-elements/`
5. Choose **Create symbolic link** (recommended)

### Add to Binary Data

1. Go to **Settings** → **Binary Data**
2. Click **Add Files...**
3. Select PNGs you want embedded
4. Save `.jucer` and re-export

## Performance Tips

### Image Caching

```cpp
class AssetManager {
public:
    static juce::Image& getKnob(const juce::String& name, int size) {
        auto key = name + "_" + juce::String(size);

        if (!cache.contains(key)) {
            auto path = getAssetPath()
                .getChildFile("knobs/" + name + "_" + juce::String(size) + ".png");
            cache[key] = juce::ImageCache::getFromFile(path);
        }

        return cache[key];
    }

private:
    static std::map<juce::String, juce::Image> cache;
};
```

### Preload on Initialization

```cpp
class PluginEditor : public juce::AudioProcessorEditor {
public:
    PluginEditor() {
        // Preload all assets at startup
        AssetManager::preloadAll();
    }
};
```

### Use Appropriate Sizes

- **64px** - Small knobs, buttons
- **128px** - Default controls (good for most UIs)
- **256px** - Large focal controls, retina displays
- **512px** - Very large displays, zoom functionality

## Color Palette Constants

Match your UI colors to the Victorian theme:

```cpp
namespace VictorianColors {
    const juce::Colour ABYSS_NAVY      (0xff0A1628);
    const juce::Colour BRASS_AGED      (0xffB8860B);
    const juce::Colour GOLD_TEMPLE     (0xffFFD700);
    const juce::Colour COPPER_STEAM    (0xffB87333);
    const juce::Colour BRONZE_GOTHIC   (0xff665D1E);
    const juce::Colour STEEL_OBSIDIAN  (0xff1A2F3A);
    const juce::Colour AETHER_CYAN     (0xff00CED1);
    const juce::Colour AMBER_TESLA     (0xffFFBF00);
    const juce::Colour VIOLET_ALCHEMY  (0xff9370DB);
    const juce::Colour GREEN_VERDIGRIS (0xff50C878);
}
```

## Troubleshooting

### Images Not Loading

**Check paths**:
```cpp
auto artPath = File::getCurrentWorkingDirectory().getChildFile("art");
DBG("Art path: " + artPath.getFullPathName());
DBG("Exists: " + juce::String(artPath.exists() ? "YES" : "NO"));
```

**Use absolute paths during development**:
```cpp
auto knobImage = juce::ImageCache::getFromFile(
    File("/absolute/path/to/SynaptikUIToolkit/themes/victorian-steampunk/ui-elements/knobs/knob_astrolabe_rings_128.png")
);
```

### Transparency Not Working

Ensure you're using `drawImageAt()` or `drawImage()` with proper composition:

```cpp
// Correct - preserves transparency
g.drawImageAt(image, x, y);

// Correct - with alpha
g.drawImage(image, bounds.toFloat(), juce::RectanglePlacement::centred);

// Wrong - fills transparent areas
g.fillAll(juce::Colours::white);  // Do this BEFORE drawing images
g.drawImageAt(image, x, y);
```

### Performance Issues

- Preload images on construction, not in `paint()`
- Use `juce::ImageCache` to avoid reloading
- Choose appropriate image sizes (don't use 512px for 64px display)
- Consider filmstrips for animated controls

## Example Projects

See `examples/` directory for complete implementations:
- `BasicVictorianPlugin/` - Simple synth with Victorian UI
- `FilmstripKnobs/` - Animated knob example
- `ThemeSwitcher/` - Runtime theme switching

---

**Next**: See [EXTRACTION_GUIDE.md](EXTRACTION_GUIDE.md) for creating your own assets.
