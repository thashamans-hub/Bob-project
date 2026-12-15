/**
 * SIMON SAYZ - PLOT PRESET LOADER IMPLEMENTATION
 * Loads presets from JSON configuration files
 */

#include "preset_manager.h"
#include <fstream>
#include <nlohmann/json.hpp>  // Modern C++ JSON library
#include <iostream>

// ============================================================================
// JSON FILE FORMAT FOR SIMON SAYZ PRESETS
// Example preset file: synths_pad_warm.json
/*
{
    "name": "Synth Pad Warm",
    "category": "EDM",
    "osc1Frequency": 300.0,
    "osc2Frequency": 440.0,
    "wavetableIndex": 0.3,
    "filterCutoff": 2500.0,
    "filterResonance": 6.0,
    "reverbWet": 0.6,
    "delayTime": 0.4,
    "distortionAmount": 0.1,
    "masterVolume": 0.8,
    "tags": ["warm", "ambient", "pad"]
}
*/

// ============================================================================
// PRESET LOADER - READS JSON FILES INTO PLUGIN MEMORY
// ============================================================================
class SimonSayzPresetLoader {
public:
    // Load a single preset from JSON file
    bool loadFromJsonFile(const std::string& jsonFilePath) {
        try {
            // Read JSON file content
            std::ifstream file(jsonFilePath);
            if (!file.is_open()) {
                std::cerr << "Failed to open preset file: " << jsonFilePath << std::endl;
                return false;
            }
            
            nlohmann::json jsonData = file.get<nlohmann::json>();
            
            // Populate preset structure from JSON data
            SimonSayzPreset preset;
            preset.name = jsonData["name"].get<std::string>();
            preset.category = jsonData["category"].get<std::string>();
            preset.osc1Frequency = jsonData.value("osc1Frequency", 440.0f);
            preset.osc2Frequency = jsonData.value("osc2Frequency", 440.0f);
            preset.wavetableIndex = jsonData.value("wavetableIndex", 0.5f);
            preset.filterCutoff = jsonData.value("filterCutoff", 2000.0f);
            preset.filterResonance = jsonData.value("filterResonance", 5.0f);
            preset.reverbWet = jsonData.value("reverbWet", 0.3f);
            preset.delayTime = jsonData.value("delayTime", 0.333f);
            preset.distortionAmount = jsonData.value("distortionAmount", 0.0f);
            preset.masterVolume = jsonData.value("masterVolume", 1.0f);
            
            // Add to loaded presets collection
            m_loadedPresets.push_back(preset);
            
            return true;
        } catch (const std::exception& e) {
            std::cerr << "Error loading preset from JSON: " << e.what() << std::endl;
            return false;
        }
    }
    
    // Load all presets from directory (recursive scan for .json files)
    bool loadAllFromDirectory(const std::string& directoryPath) {
        std::vector<std::string> jsonFiles = {
            "edm_pads.json",
            "hiphop_808s.json",
            "ambient_textures.json",
            "techno_basses.json"
        };
        
        bool allLoaded = true;
        for (const auto& file : jsonFiles) {
            std::string fullPath = directoryPath + "/" + file;
            allLoaded &= loadFromJsonFile(fullPath);
        }
        
        return allLoaded;
    }
    
    // Save preset to JSON file (for user-created profiles)
    bool saveToJsonFile(const std::string& filePath, const SimonSayzPreset& preset) {
        try {
            nlohmann::json jsonData = {
                {"name", preset.name},
                {"category", preset.category},
                {"osc1Frequency", preset.osc1Frequency},
                {"osc2Frequency", preset.osc2Frequency},
                {"wavetableIndex", preset.wavetableIndex},
                {"filterCutoff", preset.filterCutoff},
                {"reverbWet", preset.reverbWet},
                {"delayTime", preset.delayTime},
                {"masterVolume", preset.masterVolume}
            };
            
            std::ofstream file(filePath);
            if (file.is_open()) {
                file << jsonData.dump(2);  // Pretty-print with indentation
                file.close();
                return true;
            }
        } catch (const std::exception& e) {
            std::cerr << "Error saving preset to JSON: " << e.what() << std::endl;
        }
        return false;
    }
    
private:
    std::vector<SimonSayzPreset> m_loadedPresets;
};

// ============================================================================
// SIMPLE FILE-BASED PRESET MANAGER (NO JSON DEPENDENCY)
// Fallback implementation for compatibility with minimal build systems
// ============================================================================
class SimonSayzSimplePresetLoader {
public:
    // Load basic presets from hardcoded values (demonstration only)
    void loadDemoPresets() {
        m_presets.clear();
        
        // Demo preset 1: Warm synth pad for ambient hip-hop tracks
        SimonSayzPreset pad1;
        pad1.name = "Warm Ambient Pad";
        pad1.category = "Hip-Hop";
        pad1.osc1Frequency = 250.0f;
        pad1.filterCutoff = 3000.0f;
        pad1.reverbWet = 0.6f;
        m_presets.push_back(pad1);
        
        // Demo preset 2: Hard techno bass for industrial drops
        SimonSayzPreset techno1;
        techno1.name = "Techno Bass Industrial";
        techno1.category = "EDM";
        techno1.osc1Frequency = 60.0f;
        techno1.filterCutoff = 350.0f;
        techno1.distortionAmount = 0.8f;
        m_presets.push_back(techno1);
        
        // Demo preset 3: Funky house pluck for dance tracks  
        SimonSayzPreset house1;
        house1.name = "House Pluck Funky";
        house1.category = "House";
        house1.osc1Frequency = 220.0f;
        house1.wavetableIndex = 0.4f;
        house1.delayTime = 0.333f;
        m_presets.push_back(house1);
    }
    
    // Get preset by index (for UI dropdown)
    const SimonSayzPreset& getPresetsByIndex(int index) {
        if (index >= 0 && index < static_cast<int>(m_presets.size())) {
            return m_presets[index];
        }
        return m_presets[0];  // Return first preset as default
    }
    
private:
    std::vector<SimonSayzPreset> m_presets;
};
