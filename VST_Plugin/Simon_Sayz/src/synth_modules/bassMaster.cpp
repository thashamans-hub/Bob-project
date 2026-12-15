#include "bassMaster.h"
#include <cmath>
#include <memory>

namespace simon_sayz {

BassMaster::BassMaster(std::shared_ptr<AudioProcessor>& audioProcessor)
    : AudioModule(audioProcessor), sampleRate(AudioProcessor::getSampleRate()) {}

BassMaster::~BassMaster() = default;

void BassMaster::initialize() {
    filterCutoffFrequency = 200.0f;
    filterResonanceQ = 5.0f;
    oscMixLeft = 0.5f;
    oscMixRight = 0.5f;
    lowPassFilter = true;
    highPassFilter = false;
    bandPassFilter = false;
}

void BassMaster::cleanup() {
    // Reset all parameters to default values
}

void BassMaster::processAudio(const float* input, float* output, int sampleCount) {
    const float* samples = AudioProcessor::getCurrentSamples();
    
    for (int i = 0; i < sampleCount; ++i) {
        float sum = 0.0f;
        
        // Process oscillators
        if (oscMixLeft > 0.0f) {
            auto [leftFreq, leftAmplitude] = leftOscillator.computeOutput(i);
            sum += leftAmplitude * leftFreq * oscMixLeft;
        }
        
        if (oscMixRight > 0.0f) {
            auto [rightFreq, rightAmplitude] = rightOscillator.computeOutput(i);
            sum += rightAmplitude * rightFreq * oscMixRight;
        }
        
        // Apply filter and gain
        float filteredSum = applyFilter(sum);
        output[i] = input[i] + filteredSum * envelopeGainValue;
    }
}

void BassMaster::setOscillatorMixes(float left, float right) {
    oscMixLeft = std::clamp(left, 0.0f, 1.0f);
    oscMixRight = std::clamp(right, 0.0f, 1.0f);
    
    // Update oscillator parameters
    if (oscMixLeft > 0.0f) {
        leftOscillator.setFrequency(oscMixLeft * baseFreq);
    }
    
    if (oscMixRight > 0.0f) {
        rightOscillator.setFrequency(oscMixRight * baseFreq);
    }
}

void BassMaster::setSubtoneLevel(float level) {
    subToneLevel = std::clamp(level, 0.0f, 1.0f);
    
    // Apply sub-tone to oscillators if active
    if (subToneEnabled && leftOscillator.isVoiceActive()) {
        leftOscillator.setSubtoneLevel(subToneLevel);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setSubtoneLevel(subToneLevel);
    }
}

void BassMaster::setWaveformTypes(const std::vector<Waveform>& waveforms) {
    if (waveforms.size() == 2) {
        oscillatorWaveforms = waveforms;
        
        // Apply new waveforms to oscillators
        if (leftOscillator.isVoiceActive()) {
            leftOscillator.setWaveform(oscillatorWaveforms[0]);
        }
        
        if (rightOscillator.isVoiceActive()) {
            rightOscillator.setWaveform(oscillatorWaveforms[1]);
        }
    }
}

void BassMaster::setBaseFreq(float freq) {
    baseFreq = std::clamp(freq, 20.0f, 500.0f); // Lower range for bass
    
    // Update oscillators with new base frequency
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setFrequency(oscMixLeft * baseFreq);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setFrequency(oscMixRight * baseFreq);
    }
}

void BassMaster::setFilterParameters(float cutoff, float resonance) {
    filterCutoffFrequency = std::clamp(cutoff, 20.0f, 1000.0f);
    filterResonanceQ = std::clamp(resonance, 0.0f, 15.0f);
    
    // Apply new filter parameters to audio processing
}

void BassMaster::setFilterMode(FilterMode mode) {
    switch (mode) {
        case FilterMode::LOW_PASS:
            lowPassFilter = true;
            highPassFilter = false;
            bandPassFilter = false;
            break;
        case FilterMode::HIGH_PASS:
            lowPassFilter = false;
            highPassFilter = true;
            bandPassFilter = false;
            break;
        case FilterMode::BAND_PASS:
            lowPassFilter = false;
            highPassFilter = false;
            bandPassFilter = true;
            break;
        default:
            lowPassFilter = true;
            highPassFilter = false;
            bandPassFilter = false;
            break;
    }
}

void BassMaster::setAmpEnvelope(float attack, float decay, float sustain, float release) {
    ampEnvelope.attack = std::clamp(attack, 0.0f, 1.0f);
    ampEnvelope.decay = std::clamp(decay, 0.0f, 2.0f);
    ampEnvelope.sustain = std::clamp(sustain, 0.0f, 1.0f);
    ampEnvelope.release = std::clamp(release, 0.0f, 3.0f);
    
    // Apply to all active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setAmpEnvelope(ampEnvelope.attack, 
                                       ampEnvelope.decay, ampEnvelope.sustain, ampEnvelope.release);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setAmpEnvelope(ampEnvelope.attack,
                                        ampEnvelope.decay, ampEnvelope.sustain, ampEnvelope.release);
    }
}

void BassMaster::setDetuneAmount(float amount) {
    detuneAmount = std::clamp(amount, 0.0f, 50.0f); // Cents
    
    // Apply detuning to oscillators if active
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setDetuneFactor(1.0f + (amount / 1200.0f) * cosf(M_PI_f));
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setDetuneFactor(1.0f - (amount / 1200.0f) * cosf(M_PI_f));
    }
}

void BassMaster::setChorusEffect(float rate, float depth) {
    chorusRate = std::clamp(rate, 0.5f, 6.0f);
    chorusDepth = std::clamp(depth, 0.0f, 0.3f);
    
    // Apply to left oscillator if active
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.applyChorus(chorusRate, chorusDepth);
    }
    
    // Apply to right oscillator if active
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.applyChorus(chorusRate, chorusDepth);
    }
}

void BassMaster::setFlangerEffect(float rate, float depth) {
    flangerRate = std::clamp(rate, 0.1f, 8.0f);
    flangerDepth = std::clamp(depth, 0.0f, 0.2f);
    
    // Apply to left oscillator if active
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.applyFlanger(flangerRate, flangerDepth);
    }
    
    // Apply to right oscillator if active
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.applyFlanger(flangerRate, flangerDepth);
    }
}

void BassMaster::applyVibrato(float rate, float depth) {
    vibratoRate = std::clamp(rate, 4.0f, 12.0f);
    vibratoDepth = std::clamp(depth, 50.0f, 300.0f); // Cents
    
    // Apply to left oscillator if active
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.applyVibrato(vibratoRate / 100.0f, vibratoDepth / 100.0f);
    }
    
    // Apply to right oscillator if active
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.applyVibrato(vibratoRate / 100.0f, vibratoDepth / 100.0f);
    }
}

void BassMaster::setDelayTime(float time) {
    delayTime = std::clamp(time, 0.0f, 0.3f); // Seconds
    
    // Apply to left oscillator if active
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setDelayTime(delayTime);
    }
    
    // Apply to right oscillator if active
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setDelayTime(delayTime);
    }
}

void BassMaster::setReverbMix(float mix) {
    reverbMix = std::clamp(mix, 0.0f, 1.0f);
    
    // Apply to left oscillator if active
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setReverbMix(reverbMix);
    }
    
    // Apply to right oscillator if active
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setReverbMix(reverbMix);
    }
}

void BassMaster::triggerNoteOn(int voiceIdx, float note, float velocity) {
    float freq = noteToFreq(note);
    
    if (voiceIdx == 0 && leftOscillator.isVoiceActive()) {
        leftOscillator.triggerNoteOn(freq, velocity);
    } else if (voiceIdx == 1 && rightOscillator.isVoiceActive()) {
        rightOscillator.triggerNoteOn(freq, velocity);
    }
}

void BassMaster::triggerNoteOff(int voiceIdx) {
    if (voiceIdx == 0 && leftOscillator.isVoiceActive()) {
        leftOscillator.triggerNoteOff();
    } else if (voiceIdx == 1 && rightOscillator.isVoiceActive()) {
        rightOscillator.triggerNoteOff();
    }
}

float BassMaster::noteToFreq(float noteNumber) const {
    return 440.0f * powf(2.0f, (noteNumber - 69.0f) / 12.0f);
}

int BassMaster::freqToNote(float freq) const {
    return static_cast<int>(roundf(69.0f + 12.0f * log2f(freq / 440.0f)));
}

float BassMaster::applyFilter(float input) const {
    // Simple filter approximation based on current mode
    if (lowPassFilter) {
        return smoothLowPass(input, sampleRate);
    } else if (highPassFilter) {
        return highPass(input, filterCutoffFrequency);
    } else if (bandPassFilter) {
        return bandPass(input, filterCutoffFrequency, filterResonanceQ);
    }
    
    return input;
}

float BassMaster::smoothLowPass(float input, float sampleRate) const {
    // Simple one-pole lowpass filter for bass smoothing
    const float decay = 1.0f / (1.0f + expf(-filterCutoffFrequency * 0.01f));
    static float lastOutput = 0.0f;
    
    float filtered = input * decay + lastOutput * (1.0f - decay);
    lastOutput = filtered;
    
    return filtered;
}

float BassMaster::highPass(float input, float cutoff) const {
    // Simple highpass using lowpass complement
    float lp = smoothLowPass(input, sampleRate);
    return input - lp;
}

float BassMaster::bandPass(float input, float cutoff, float q) const {
    // Approximate bandpass filter
    float lpCenter = smoothLowPass(input * 2.0f / (1.0f + expf(-cutoff * 0.02f)), sampleRate);
    return (lpCenter - smoothLowPass(input, sampleRate)) / q;
}

void BassMaster::setSampleRate(int rate) {
    sampleRate = std::clamp(rate, 44100, 192000);
    
    // Update filter calculations with new sample rate
}

float BassMaster::getOutputVolume() const {
    return envelopeGainValue;
}

void BassMaster::setOscillatorCount(int count) {
    oscillatorCount = std::clamp(count, 1, MAX_OSCILLATORS);
    
    // Currently supporting up to 2 oscillators for bass synth
}

std::string BassMaster::getName() const {
    return "BassMaster - Sub Synthesizer";
}

std::vector<float> BassMaster::getOscillatorFrequencies() const {
    std::vector<float> freqs;
    
    if (oscMixLeft > 0.0f) {
        freqs.push_back(leftOscillator.getFrequency());
    }
    
    if (oscMixRight > 0.0f) {
        freqs.push_back(rightOscillator.getFrequency());
    }
    
    return freqs;
}

std::string BassMaster::getOscillatorNames() const {
    std::string names;
    
    if (oscMixLeft > 0.0f) {
        names += "Left Oscillator - ";
    }
    
    if (oscMixRight > 0.0f) {
        names += "Right Oscillator";
    }
    
    return names.empty() ? "Stereo Bass" : names;
}

bool BassMaster::hasStereoSupport() const {
    return true;
}

float BassMaster::getDetuneAmount() const {
    return detuneAmount;
}

void BassMaster::setHarmonicContent(float level) {
    harmonicLevel = std::clamp(level, 0.1f, 2.0f);
    
    // Apply to all active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setHarmonicContent(harmonicLevel);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setHarmonicContent(harmonicLevel);
    }
}

void BassMaster::setPolyphony(int voices) {
    polyphony = std::clamp(voices, 1, MAX_VOICING);
    
    // Reconfigure oscillator array to support new polyphony
    if (polyphony > 2) {
        // Bass synth designed for mono/duo operation, but can extend if needed
    }
}

void BassMaster::setMorphing(int currentTableIndex) {
    morphingCurrentTable = std::clamp(currentTableIndex, 0, static_cast<int>(morphingTables.size()) - 1);
    
    // Apply to oscillators that support wavetables
    if (leftOscillator.isVoiceActive() && leftOscillator.supportsWavetables()) {
        leftOscillator.setMorphing(morphingCurrentTable, morphingNextTable, morphingBlend);
    }
    
    if (rightOscillator.isVoiceActive() && rightOscillator.supportsWavetables()) {
        rightOscillator.setMorphing(morphingCurrentTable, morphingNextTable, morphingBlend);
    }
}

void BassMaster::applyWavefolder(float depth, float rate) {
    wavefolderDepth = std::clamp(depth, 0.0f, 1.0f);
    wavefolderRate = std::clamp(rate, 20.0f, 8000.0f);
    
    // Apply to oscillators that support wavefolding
    if (leftOscillator.isVoiceActive() && leftOscillator.supportsWavefolding()) {
        leftOscillator.applyWavefolder(wavefolderDepth, wavefolderRate);
    }
    
    if (rightOscillator.isVoiceActive() && rightOscillator.supportsWavefolding()) {
        rightOscillator.applyWavefolder(wavefolderDepth, wavefolderRate);
    }
}

void BassMaster::setBitCrush(int bits, int samples) {
    bitCrushBits = std::clamp(bits, 1, 24);
    bitCrushSamples = std::clamp(samples, 0, 48000);
    
    // Apply bitcrushing to active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.applyBitCrush(bitCrushBits, bitCrushSamples);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.applyBitCrush(bitCrushBits, bitCrushSamples);
    }
}

void BassMaster::applyPitchEnvelope(float amount, float attack, float decay, 
                                     float sustain, float release) {
    pitchEnvelope.amount = std::clamp(amount, 0.0f, 12.0f);
    pitchEnvelope.attack = std::clamp(attack, 0.01f, 5.0f);
    pitchEnvelope.decay = std::clamp(decay, 0.01f, 5.0f);
    pitchEnvelope.sustain = std::clamp(sustain, -12.0f, 12.0f);
    pitchEnvelope.release = std::clamp(release, 0.01f, 5.0f);
    
    // Apply to oscillators that support pitch envelopes
    if (leftOscillator.isVoiceActive() && leftOscillator.supportsPitchEnvelope()) {
        leftOscillator.setPitchEnvelope(pitchEnvelope.amount, 
                                         pitchEnvelope.attack, pitchEnvelope.decay,
                                         pitchEnvelope.sustain, pitchEnvelope.release);
    }
    
    if (rightOscillator.isVoiceActive() && rightOscillator.supportsPitchEnvelope()) {
        rightOscillator.setPitchEnvelope(pitchEnvelope.amount,
                                          pitchEnvelope.attack, pitchEnvelope.decay,
                                          pitchEnvelope.sustain, pitchEnvelope.release);
    }
}

void BassMaster::setLFO(float rate, float amplitude) {
    lfoRate = std::clamp(rate, 0.5f, 20.0f);
    lfoAmplitude = std::clamp(amplitude, 0.0f, 1.0f);
    
    // Apply LFO to all active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.applyLFO(lfoRate, lfoAmplitude);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.applyLFO(lfoRate, lfoAmplitude);
    }
}

void BassMaster::applyAmpEnvelope(float amount, float attack, float decay, 
                                   float sustain, float release) {
    ampEnvelope.amount = std::clamp(amount, 0.0f, 1.0f);
    ampEnvelope.attack = std::clamp(attack, 0.01f, 5.0f);
    ampEnvelope.decay = std::clamp(decay, 0.01f, 5.0f);
    ampEnvelope.sustain = std::clamp(sustain, 0.0f, 1.0f);
    ampEnvelope.release = std::clamp(release, 0.01f, 5.0f);
    
    // Apply to all active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setAmpEnvelope(ampEnvelope.attack, 
                                       ampEnvelope.decay, ampEnvelope.sustain, ampEnvelope.release);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setAmpEnvelope(ampEnvelope.attack,
                                        ampEnvelope.decay, ampEnvelope.sustain, ampEnvelope.release);
    }
}

void BassMaster::applyPitchEnvelope(float amount, float attack, float decay, 
                                     float sustain, float release) {
    pitchEnvelope.amount = std::clamp(amount, 0.0f, 12.0f);
    pitchEnvelope.attack = std::clamp(attack, 0.01f, 5.0f);
    pitchEnvelope.decay = std::clamp(decay, 0.01f, 5.0f);
    pitchEnvelope.sustain = std::clamp(sustain, -12.0f, 12.0f);
    pitchEnvelope.release = std::clamp(release, 0.01f, 5.0f);
    
    // Apply to all active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setPitchEnvelope(pitchEnvelope.amount, 
                                         pitchEnvelope.attack, pitchEnvelope.decay,
                                         pitchEnvelope.sustain, pitchEnvelope.release);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setPitchEnvelope(pitchEnvelope.amount,
                                          pitchEnvelope.attack, pitchEnvelope.decay,
                                          pitchEnvelope.sustain, pitchEnvelope.release);
    }
}

void BassMaster::setModulationDepth(float depth) {
    modulationDepth = std::clamp(depth, 0.0f, 1.0f);
    
    // Apply to all active oscillators
    if (leftOscillator.isVoiceActive()) {
        leftOscillator.setModulationDepth(modulationDepth);
    }
    
    if (rightOscillator.isVoiceActive()) {
        rightOscillator.setModulationDepth(modulationDepth);
    }
}

} // namespace simon_sayz
