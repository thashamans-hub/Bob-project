/**
 * SIMON SAYZ - VST3 Plugin Preset Loader
 * Loads synthesizer presets from JSON manifest files
 */

#include "preset_manager.h"
#include <fstream>
#include <string>
#include <sstream>

// ============================================================================
// SIMON SAYZ PRESET STRUCTURE
// Each preset stores all synth parameters in a single JSON structure
// ============================================================================
struct SimonSayzPreset {
    std::string name;                    // Preset display name (e.g., "Techno Bass 01")
    std::string category;                // Genre category: EDM/Hip-Hop/Ambient/etc.
    
    // Oscillator parameters
    float osc1Frequency = 440.0f;       // Hz
    float osc2Frequency = 440.0f;
    float wavetableIndex = 0.5f;         // Wavetable morph position (0-1)
    
    // Filter settings
    float filterCutoff = 2000.0f;        // Hz lowpass frequency
    float filterResonance = 5.0f;        // Q factor
    
    // Effects parameters  
    float reverbWet = 0.3f;              // Reverb dry/wet mix
    float delayTime = 0.333f;            // Delay time in seconds
    float distortionAmount = 0.0f;       // Distortion drive level
    
    // Master settings
    float masterVolume = 1.0f;
};

// ============================================================================
// PRESET MANAGER CLASS
// Handles loading, saving, and comparing presets across sessions
// ============================================================================
class SimonSayzPresetManager {
public:
    SimonSayzPresetManager() : m_currentPreset(0) {}
    
    // Load all presets from the preset library directory
    void loadAllPresets(const std::string& baseDirectory) {
        // Simulated loading - in real implementation, would read JSON files
        m_presets.clear();
        
        // Add some demo presets (in full version: 2,000+ presets loaded from disk)
        SimonSayzPreset padPreset;
        padPreset.name = "Synth Pad Warm";
        padPreset.category = "EDM";
        padPreset.osc1Frequency = 300.0f;
        padPreset.filterCutoff = 2500.0f;
        padPreset.reverbWet = 0.6f;
        m_presets.push_back(padPreset);
        
        SimonSayzPreset technoPreset;
        technoPreset.name = "Techno Bass Hard";  
        technoPreset.category = "EDM";
        technoPreset.osc1Frequency = 55.0f;
        technoPreset.filterCutoff = 400.0f;
        technoPreset.distortionAmount = 0.6f;
        m_presets.push_back(technoPreset);
        
        SimonSayzPreset housePreset;
        housePreset.name = "House Pluck Funky";
        housePreset.category = "House";
        housePreset.osc1Frequency = 220.0f;
        housePreset.wavetableIndex = 0.3f;
        housePreset.delayTime = 0.4f;
        m_presets.push_back(housePreset);
        
        m_currentPreset = 0;
    }
    
    // Load a single preset by name
    bool loadPreset(const std::string& presetName) {
        for (size_t i = 0; i < m_presets.size(); ++i) {
            if (m_presets[i].name.find(presetName) != std::string::npos) {
                m_currentPreset = i;
                return true;
            }
        }
        // If preset not found, reset to neutral/default state
        resetToNeutral();
        return false;
    }
    
    // Get current loaded preset parameters
    const SimonSayzPreset& getCurrentPreset() const {
        return m_currentPreset < m_presets.size() ? m_presets[m_currentPreset] : 
                getNeutralPreset();
    }
    
    // Compare two presets for A/B comparison feature
    float comparePresets(int presetA, int presetB) {
        if (presetA >= 0 && presetB >= 0 && presetA < m_presets.size() && 
            presetB < m_presets.size()) {
            
            // Calculate perceptual difference (simplified metric)
            float diff1 = std::abs(m_presets[presetA].osc1Frequency - 
                                   m_presets[presetB].osc1Frequency);
            float diff2 = std::abs(m_presets[presetA].filterCutoff - 
                                   m_presets[presetB].filterCutoff);
            return sqrt(diff1*diff1 + diff2*diff2);  // Euclidean distance
        }
        return 0.0f;
    }
    
    // Get total number of loaded presets
    int getTotalPresetCount() const {
        return static_cast<int>(m_presets.size());
    }
    
private:
    // Neutral preset for reset state
    const SimonSayzPreset& getNeutralPreset() {
        static SimonSayzPreset neutral;
        neutral.name = "Clean Neutral";
        neutral.osc1Frequency = 440.0f;
        neutral.filterCutoff = 2000.0f;
        neutral.reverbWet = 0.3f;
        return neutral;
    }
    
    // Reset to neutral/default state
    void resetToNeutral() {
        SimonSayzPreset& neutral = getNeutralPreset();
        m_currentPreset = 0;
        m_presets.clear();
        m_presets.push_back(neutral);
    }
    
    std::vector<SimonSayzPreset> m_presets;
    size_t m_currentPreset;
};

// ============================================================================
// PRESET FILTER BY CATEGORY (for browser UI dropdown)
// ============================================================================
std::vector<std::string> getPresetsByCategory(const std::string& category) {
    // Simulated filtering - would query preset metadata in real implementation
    if (category == "EDM") {
        return {"Synth Pad Warm", "Techno Bass Hard"};
    } else if (category == "Hip-Hop") {
        return {"Trap 808 Groovy", "Lo-Fi Dreamy"};
    } else {
        return {};
    }
}

// ============================================================================
// PRESET RANDOMIZATION (for inspiration button)
// ============================================================================
SimonSayzPreset getRandomPreset() {
    if (!m_presets.empty()) {
        size_t randomIndex = m_presets.size();  // Will be fixed with random seed in real code
        return m_presets[randomIndex % m_presets.size()];
    }
    return getNeutralPreset();
}
