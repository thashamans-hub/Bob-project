#ifndef BASSTMART_H
#define BASSMASTER_H

#include <string>
#include "vst3_sdk_integration.h"

// ============================================================================
// BassMaster - Sub Synthesizer Module
// ============================================================================
// Inspired by SubFilter + Massive subs with industry best features
// 
// Features:
// - Deep sub sine oscillators
// - Square waves for growl character
// - PWM (pulse width modulation)
// - Soft clipping distortion
// - Tube saturation
// - Bass booster emulation
// - Sidechain compression
// - Octave up/down control
// ============================================================================

class BassMaster {
public:
    // Constructor/destructor
    BassMaster();
    ~BassMaster();
    
    void processBlock(AudioSampleBuffer& buffer, MidiEvents events);
    void reset();
    
    // Oscillator controls
    void enableSubOscillator(bool enabled);
    void setSquareWaveLevel(float level);  // 0 to 1
    void setPWMDepth(float depthCents);    // -96 to +96 cents
    
    // Distortion/saturation
    void enableSoftClip(bool enabled);
    void setDistortionDrive(float drive);  // -inf to +30dB
    void setTubeSaturation(float saturation);  // 0 to 100%
    
    // Frequency processing
    void enableBassBooster(bool enabled);
    float getBoostFrequency() const;
    void setBoostFrequency(float frequency);
    
    // Sidechain compression (ducking)
    void enableSidechain(bool enabled);
    void setInputKeyFilterCutoff(int filterIndex, float frequency);
    void setInputKeyThreshold(float threshold);
    void setInputKeyRatio(float ratio);
    
    // Octave shifting
    int getCurrentOctave() const;
    void setOctaveShift(int octaveChange);  // -2 to +2
    
private:
    bool subOscillatorEnabled = true;
    float squareWaveLevel = 0.5f;
    float pwmDepth = 0.0f;
    
    bool softClipEnabled = false;
    float distortionDrive = 0.0f;  // dB
    float tubeSaturation = 0.0f;   // 0 to 100%
    
    bool bassBoosterEnabled = true;
    float boostFrequency = 120.0f;  // Hz
    
    bool sidechainEnabled = false;
    int inputKeyFilterIndex = 0;
    float inputKeyFilterCutoff = 300.0f;  // Hz
    float inputKeyThreshold = -60.0f;     // dB
    float inputKeyRatio = 4.0f;           // unity
    
    int currentOctave = 0;  // Base octave (current selected key)
    
    void processSubOscillator(const AudioSampleBuffer&, AudioSampleBuffer&);
    void processSquareWave(const AudioSampleBuffer&, AudioSampleBuffer&, float level);
    void processPWM(float*, float depthCents);
    void applyDistortion(const AudioSampleBuffer&, AudioSampleBuffer&);
    void applyTubeSaturation(const AudioSampleBuffer&, AudioSampleBuffer&);
    void processOctaveShift(const AudioSampleBuffer&, AudioSampleBuffer&, int octaveChange);
};

#endif // BASSMASTER_H
