#ifndef LEADCRAFTER_H
#define LEADCRAFTER_H

#include <string>
#include "vst3_sdk_integration.h"

// ============================================================================
// LeadCraft - Lead Synthesizer Module
// ============================================================================
// Inspired by Serum Lead + Supersaw with industry best features
// 
// Features:
// - Sawtooth with supersaw stacking
// - Square waves with pulse width
// - Triangle waves
// - Sampled lead samples
// - Chorus/flanger effects
// - Vibrato
// - Bitcrusher for digital character
// - Pitch bend envelope
// ============================================================================

class LeadCraft {
public:
    // Constructor/destructor
    LeadCraft();
    ~LeadCraft();
    
    void processBlock(AudioSampleBuffer& buffer, MidiEvents events);
    void reset();
    
    // Waveform selection
    enum WaveformType { SAW_SUPER, SQUARE_PULSE, TRIANGLE, SAMPLED };
    WaveformType getWaveformType() const;
    void setWaveformType(WaveformType type);
    
    // Supersaw stacking
    int getSupersawLayers() const;
    void setSupersawLayers(int layers);  // 2 to 16
    
    // Pulse width control for square waves
    float getPulseWidth() const;
    void setPulseWidth(float widthCents);  // -96 to +96 cents
    
    // Bitcrusher settings (for digital texture)
    bool isBitcrusherEnabled() const;
    int getBitDepth() const;
    void setBitDepth(int bits);            // 8 to 24
    int getSampleRate() const;
    void setSampleRate(int rate);          // 44100 to 96000
    
    // Pitch bend envelope
    bool isPitchBendEnabled() const;
    float getPitchBendRange() const;       // semitones
    void setPitchBendRange(float rangeSemitones);
    
    // Chorus effect
    bool isChorusEnabled() const;
    float getChorusDepth() const;          // %
    void setChorusDepth(float depthCents); // -96 to +96 cents
    float getChorusRate() const;           // Hz
    void setChorusRate(float rateHz);
    
    // Flanger effect
    bool isFlangerEnabled() const;
    float getFlangerDepth() const;         // %
    void setFlangerDepth(float depthCents);
    float getFlangerRate() const;          // Hz
    void setFlangerRate(float rateHz);
    
    // Vibrato effect
    bool isVibratoEnabled() const;
    float getVibratoDepth() const;         // cents
    void setVibratoDepth(float depthCents);
    float getVibratoRate() const;          // Hz
    void setVibratoRate(float rateHz);

private:
    WaveformType waveformType = SAW_SUPER;
    
    int supersawLayers = 8;                // Default supersaw stack
    
    bool bitcrusherEnabled = false;
    int bitDepth = 16;                     // bits
    int sampleRate = 48000;               // Hz
    
    bool pitchBendEnabled = true;
    float pitchBendRange = 2.0f;          // semitones
    
    bool chorusEnabled = false;
    float chorusDepth = 50.0f;             // cents
    float chorusRate = 0.8f;              // Hz
    
    bool flangerEnabled = false;
    float flangerDepth = 60.0f;            // cents
    float flangerRate = 0.4f;             // Hz
    
    bool vibratoEnabled = false;
    float vibratoDepth = 50.0f;            // cents
    float vibratoRate = 5.0f;             // Hz
    
    void processWaveform(const AudioSampleBuffer&, AudioSampleBuffer&);
    void applySupersawStacking(AudioSampleBuffer&, int layers);
    void applyBitcrusher(AudioSampleBuffer&, int bits, int rate);
};

#endif // LEADCRAFTER_H
