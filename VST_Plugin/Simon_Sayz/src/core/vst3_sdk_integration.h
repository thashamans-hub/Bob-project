// ============================================================================
// SIMON SAYZ - VST3 SDK INTEGRATION HEADER
// This header includes necessary VST3 SDK declarations and compatibility layers
// ============================================================================

#ifndef SIMON_SAYZ_VST3_H
#define SIMON_SAYZ_VST3_H

// Required includes for VST3 SDK (would be included from plugin SDK path)
// Uncomment when integrating with actual VST3 SDK headers:
// #include <vst3/public/AU.h>
// #include <vst3/public/AAX.h>  
// #include <vst3/public/PlugView.h>

// ============================================================================
// SIMON SAYZ PLUGIN INFORMATION STRUCTURE
// This structure holds metadata displayed in VST host browser
// ============================================================================
struct VstPluginInfo {
    char name[256];              // Plugin name (e.g., "Simon Sayz Synthesizer")
    char vendor[128];            // Vendor/company name
    char description[512];       // Full description and features list
    int majorVersion = 1;        // Major version number
    int minorVersion = 0;        // Minor version number  
    int patchVersion = 0;        // Patch/build number
};

// ============================================================================
// SIMON SAYZ PLUGIN PARAMETERS STRUCTURE
// Defines all synthesizer parameters accessible via host automation/UI
// ============================================================================
struct VstPluginParameters {
    float masterVolume;          // Master output volume (0.0 to 1.0)
    float osc1Frequency;         // First oscillator frequency in Hz (20-16000 Hz)
    float osc2Frequency;         // Second oscillator frequency
    float wavetableIndex;        // Wavetable morph position (0.0 = sine, 1.0 = sawtooth)
    float filterCutoff;          // Lowpass filter cutoff frequency (20-20000 Hz)
    float filterResonance;       // Filter Q/resonance factor
    float reverbWet;             // Reverb wet signal level (-1.0 to +1.0 dB)
    float delayTime;             // Delay time in seconds (0.1-2.0 s)
    float distortionAmount;      // Distortion drive level (0.0-1.0 full saturation)
    float lfoRate;               // LFO modulation rate in Hz (0.0-8.0 Hz)
    float lfoDepth;              // LFO modulation depth in cents (-120 to +120)
    
    enum class SynthesisMode {
        WAVE_TABLE,      // Wavetable synthesis mode
        FM_SYNTHESIS,    // Frequency modulation synthesis
        GRANULAR,        // Granular synthesis  
        PHYSICAL         // Physical modeling
    };
    
    SynthesisMode currentSynthMode;  // Currently active synthesis engine
    
    enum class VoicePreset {
        SYNTH_PAD_01,        // Warm wide pad sound
        TECHNO_BASS_01,      // Hard industrial bass  
        HOUSE_PLUCK_01,      // Deep house pluck texture
        AMBIENT_DRONE_01,    // Ethereal atmospheric drone
        TRAP_808_01,         // Trap 808 bass pattern
        RETRO_CHIPTUNE_01,   // NES-style chiptune lead
        DREAM_WAVES_01       // Reverb-heavy dreamy atmosphere
    };
    
    VoicePreset loadedPreset;      // Currently selected preset name
};

// ============================================================================
// SIMON SAYZ AUDIO PROCESSING CONTEXT
// Manages audio buffer lifecycle and sample rate conversion
// ============================================================================
struct VstAudioContext {
    float* leftChannelBuffer;        // Left channel output buffer pointer
    float* rightChannelBuffer;       // Right channel output buffer pointer  
    size_t numSamples;               // Number of audio samples in this buffer
    float sampleRate;                // Current processing sample rate
};

// ============================================================================
// SIMON SAYZ MODULATION MATRIX STRUCTURE
// Defines modulation routing between nodes (LFOs → parameters)
// ============================================================================
struct VstModulationNode {
    int nodeId;                      // Unique node identifier  
    float parameterAmount;           // Amount of modulation effect
    int sourceType;                  // Source: 0=manual, 1=LFO, 2=envelope
};

// ============================================================================
// END OF SIMON SAYZ VST3 HEADER DECLARATIONS
// ============================================================================

#endif  // SIMON_SAYZ_VST3_H
