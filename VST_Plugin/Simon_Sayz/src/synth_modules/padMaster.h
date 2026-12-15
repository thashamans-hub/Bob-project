#ifndef PADMASTER_H
#define PADMASTER_H

#include <string>
#include "vst3_sdk_integration.h"

// ============================================================================
// PadMaster - Ambient Pad Synthesizer Module
// ============================================================================
// Inspired by Diva Pads + Serum pads with industry best features
// 
// Features:
// - Warm analog oscillators
// - Piano/pluck samples
// - String ensemble emulations
// - Long attack times (1-10s)
// - Chord detection and voicing
// - Stereo width modulation
// ============================================================================

class PadMaster {
public:
    // Constructor/destructor
    PadMaster();
    ~PadMaster();
    
    void processBlock(AudioSampleBuffer& buffer, MidiEvents events);
    void reset();
    
    // Oscillator layer selection
    enum LayerType { WARM_ANALOG, PIANO_PLUCK, STRING_ENSEMBLE, CHORD_SAW };
    
    // Chord voicing
    bool isChordDetectionEnabled() const;
    int getVoicingSpread() const;           // % from center (0-100)
    void setVoicingSpread(int spreadPercent);
    
    // Stereo width control
    float getStereoWidth() const;           // 0 to 1.0
    void setStereoWidth(float width);
    
    // Long attack time envelope
    float getAttackTime() const;            // 1-10 seconds
    void setAttackTime(float seconds);
    
    // Release and decay
    float getReleaseTime() const;           // 1-30 seconds
    void setReleaseTime(float seconds);
    float getDecayTime() const;             // seconds
    void setDecayTime(float seconds);
    
    // Layer mixing
    float getWarmAnalogLevel() const;       // 0 to 1
    void setWarmAnalogLevel(float level);
    float getPianoPluckLevel() const;
    void setPianoPluckLevel(float level);
    float getStringEnsembleLevel() const;
    void setStringEnsembleLevel(float level);
    float getChordSawLevel() const;
    void setChordSawLevel(float level);
    
    // Modulation depth
    float getLfoDepth() const;              // %
    void setLfoDepth(float percent);
    float getLfoRate() const;               // Hz
    void setLfoRate(float rateHz);

private:
    LayerType currentLayer = WARM_ANALOG;
    
    bool chordDetectionEnabled = true;
    int voicingSpread = 20;                 // % from center
    
    float stereoWidth = 1.0f;                // Full stereo
    float attackTime = 3.0f;                // seconds
    float releaseTime = 6.0f;               // seconds
    float decayTime = 2.0f;                 // seconds
    
    float warmAnalogLevel = 0.6f;           // Default mix
    float pianoPluckLevel = 0.3f;
    float stringEnsembleLevel = 0.5f;
    float chordSawLevel = 0.4f;
    
    float lfoDepth = 25.0f;                  // % depth
    float lfoRate = 0.15f;                   // Hz
    
    void processAnalogOscillators(const AudioSampleBuffer&, AudioSampleBuffer&);
    void processPluckSamples(const AudioSampleBuffer&, AudioSampleBuffer&);
    void processStringEmulation(const AudioSampleBuffer&, AudioSampleBuffer&);
    void applyChordVoicing(AudioSampleBuffer&, int spreadPercent);
};

#endif // PADMASTER_H
