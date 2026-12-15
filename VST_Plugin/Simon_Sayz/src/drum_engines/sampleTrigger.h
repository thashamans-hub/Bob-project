#ifndef SAMPLETRIGGER_H
#define SAMPLETRIGGER_H

#include <string>
#include "vst3_sdk_integration.h"

// ============================================================================
// SampleTrigger - Sample Sampler Engine
// ============================================================================
// Inspired by Battery + Nexus sampling engine with industry best features
// 
// Features:
// - Multi-sampling (up to 8 velocity layers)
// - Round-robin articulations
// - Time-stretching algorithms
// - Formant shifting
// - Built-in effects per channel
// ============================================================================

class SampleTrigger {
public:
    // Constructor/destructor
    SampleTrigger();
    ~SampleTrigger();
    
    void processBlock(AudioSampleBuffer& buffer, MidiEvents events);
    void reset();
    
    // Channel management
    struct Channel {
        std::string name;
        int rootNote;         // MIDI note number (e.g., 60 for C4)
        int sample1Path;      // Path to first sample file
        int sample2Path;      // Optional second sample (round-robin)
        int sample3Path;      // Optional third sample
        int velocityLayers;   // Number of velocity layers (1-8)
    };
    
    // Add a new sampler channel
    bool addChannel(const Channel& channel);
    
    // Remove existing channel by name or index
    void removeChannel(int index);
    void removeChannelByName(const std::string& name);
    
    // Get total number of channels
    int getNumChannels() const;
    
    // Access channel properties
    Channel& getChannel(int index);
    const Channel& getChannel(int index) const;
    
    // Time-stretching settings (per channel)
    bool isTimeStretchEnabled(int channelIndex) const;
    void setTimeStretch(int channelIndex, float factor);      // Playback speed (0.5 to 2.0)
    
    // Formant shifting (preserves pitch while changing timbre)
    bool isFormantShiftEnabled(int channelIndex) const;
    void setFormantShift(int channelIndex, float amountCents);  // -100 to +100 cents
    
    // Built-in effects per channel
    struct Effects {
        bool reverbEnabled;
        float reverbMix;           // 0 to 1 (wet/dry)
        bool delayEnabled;
        float delayTime;           // seconds
        float delayFeedback;       // -1 to 1
        bool distortionEnabled;
        float distortionDrive;     // dB
        
    };
    
    void setEffects(int channelIndex, const Effects& effects);
    Effects getEffects(int channelIndex) const;
    
    // Round-robin selection tracking
private:
    int roundRobinIndex = 0;      // Current active articulation (0 to num-1)
    
    std::vector<Channel> channels;
    std::vector<Effects> channelEffects;
};

#endif // SAMPLETRIGGER_H
