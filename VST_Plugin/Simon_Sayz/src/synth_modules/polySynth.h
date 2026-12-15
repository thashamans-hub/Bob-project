#ifndef POLYSYNTH_H
#define POLYSYNTH_H

#include <vector>
#include <string>
#include "vst3_sdk_integration.h"

// ============================================================================
// PolySynth - Multi-Oscillator Synthesizer Module
// ============================================================================
// Based on Vital + Serum combination with features from industry best plugins
// 
// Features:
// - Multiple oscillator types (analog, FM, wavetable, sub)
// - VCF/VCF2 filter engines
// - Per-voice delay effects
// - Polyphonic voice management (16 voices)
// - Unison mode with detune
// - ADSR envelopes and LFO modulation
// ============================================================================

class Voice;  // Forward declaration

class Oscillator {
public:
    enum Type { SINE, SQUARE, SAW, PULSE, FM, WAVETABLE, SUB };
    
    std::string getTypeName() const;
    void setWaveform(Type type);
    
private:
    Type type = SINE;
};

class Filter {
public:
    enum Type { VCF, VCF2, LP, HP, BP, NOTCH };
    
    void setCutoffFrequency(float frequency);
    void setResonance(float resonance);
    float getCutoffFrequency() const;
    float getResonance() const;
    Type getType() const;
    
private:
    Type type = VCF;
    float cutoff = 2000.0f;
    float resonance = 1.0f;
};

class Envelope {
public:
    void setAttack(float seconds);
    void setDecay(float seconds);
    void setSustain(float level);
    void setRelease(float seconds);
    
private:
    float attack = 0.1f;
    float decay = 1.0f;
    float sustain = 0.7f;
    float release = 0.5f;
};

class Voice {
public:
    Oscillator osc1, osc2, subOsc;
    Filter filter;
    Envelope ampEnv, filterEnv;
    
private:
    friend class PolySynth;
};

class PolySynth {
public:
    // Constructor/destructor
    PolySynst();
    ~PolySynth();
    
    // Initialize audio processor interface
    void processBlock(AudioSampleBuffer& buffer, MidiEvents events);
    void reset();
    
    // Oscillator 1 controls
    void setOsc1Waveform(int voiceIndex, Oscillator::Type type);
    float getOsc1Detune(int voiceIndex);
    void setOsc1Detune(int voiceIndex, float detuneCents);
    
    // Oscillator 2 controls (analog-style)
    void setOsc2Waveform(int voiceIndex, Oscillator::Type type);
    float getOsc2Level(int voiceIndex);
    void setOsc2Level(int voiceIndex, float level);
    
    // Sub oscillator controls
    void enableSubOscillator(bool enabled);
    int setSubOscillatorOctave(int octave);
    
    // Oscillator mix
    void setWaveRatio(float ratio);  // 0 = pure osc1, 1 = pure osc2
    
    // Filter engine - common for all voices
    void enableFilterVCF(bool enabled);
    void enableFilterVCF2(bool enabled);
    void setCutoffFrequency(int vcfIndex, float frequency);
    float getCutoffFrequency(int vcfIndex) const;
    void setResonance(int vcfIndex, float resonance);
    
    // Delay effect
    void enableDelay(bool enabled);
    void setDelayTime(float timeSeconds);
    float getDelayTime() const;
    void setFeedback(float feedback);  // -1 to +1
    void setLowPassFilterCutoff(int vcfIndex, float frequency);
    
    // Voice management (polyphony)
    void triggerNote(int voiceIndex, float frequency);
    void triggerRelease(int voiceIndex);
    bool isVoiceActive(int voiceIndex) const;
    
private:
    std::vector<Voice> voices;
    Filter commonFilter;  // Global filter for all voices
    
    bool delayEnabled = true;
    float delayTime = 0.3f;  // seconds
    float feedback = 0.2f;   // -1 to +1
    float lowPassCutoff = 8000.0f;
    
    void processOscillator(Oscillator::Type, const float*, AudioSampleBuffer&, int);
    void processFilter(const AudioSampleBuffer&, AudioSampleBuffer&, Filter&);
    void processDelay(const AudioSampleBuffer&, AudioSampleBuffer&);
};

#endif // POLYSYNTH_H
