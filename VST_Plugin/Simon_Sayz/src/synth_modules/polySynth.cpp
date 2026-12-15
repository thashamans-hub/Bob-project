#include "polySynth.h"
#include <cmath>
#include <memory>

namespace simon_sayz {

PolySynth::PolySynth(std::shared_ptr<AudioProcessor>& audioProcessor)
    : AudioModule(audioProcessor), numOscillators(4), waveforms{Waveform::SINE, Waveform::SAW, Waveform::SQUARE, Waveform::TRIANGLE} {}

PolySynth::~PolySynth() = default;

void PolySynth::initialize() {
    for (auto& osc : oscillators) {
        osc.reset();
    }
    oscillatorCount = 0;
    envelopeGainValue = 0.7f;
    detuneFactor = 1.0f;
    modulationDepth = 0.5f;
}

void PolySynth::cleanup() {
    for (auto& osc : oscillators) {
        osc.reset();
    }
}

void PolySynth::processAudio(const float* input, float* output, int sampleCount) {
    const float* samples = AudioProcessor::getCurrentSamples();
    
    for (int i = 0; i < sampleCount; ++i) {
        float sum = 0.0f;
        
        // Process each oscillator
        for (auto& osc : oscillators) {
            if (osc->isVoiceActive()) {
                auto [freq, amplitude] = osc->computeOscillatorOutput(i);
                sum += amplitude * freq;
            }
        }
        
        output[i] = input[i] + sum;
    }
}

void PolySynth::setNumberOscillators(int num) {
    numOscillators = std::clamp(num, 1, MAX_OSCILLATORS);
    
    // Reallocate oscillator array
    oscillators.resize(numOscillators);
    
    for (auto& osc : oscillators) {
        osc.reset();
    }
}

void PolySynth::setEnvelopeGain(float gain) {
    envelopeGainValue = std::clamp(gain, 0.0f, 1.0f);
}

float PolySynth::getEnvelopeGain() const {
    return envelopeGainValue;
}

void PolySynth::setDetuneFactor(float factor) {
    detuneFactor = std::clamp(factor, 0.5f, 2.0f);
}

float PolySynth::getDetuneFactor() const {
    return detuneFactor;
}

void PolySynth::setModulationDepth(float depth) {
    modulationDepth = std::clamp(depth, 0.0f, 1.0f);
}

float PolySynth::getModulationDepth() const {
    return modulationDepth;
}

int PolySynth::getNumOscillators() const {
    return numOscillators;
}

std::vector<WaveformType>& PolySynth::getWaveforms() {
    return waveforms;
}

const std::vector<WaveformType>& PolySynth::getWaveforms() const {
    return waveforms;
}

void PolySynth::setWaveform(int oscIndex, WaveformType type) {
    if (oscIndex >= 0 && oscIndex < static_cast<int>(waveforms.size())) {
        waveforms[oscIndex] = type;
    }
}

WaveformType PolySynth::getWaveform(int oscIndex) const {
    if (oscIndex >= 0 && oscIndex < static_cast<int>(waveforms.size())) {
        return waveforms[oscIndex];
    }
    return Waveform::SINE;
}

    for (int i = 0; i < numOscillators; ++i) {
        auto osc = std::make_shared<Oscillator>(std::shared_ptr<AudioProcessor>(nullptr), 
                                                  waveforms[i], baseFreq, detuneFactor, envelopeGainValue);
        oscillators[i] = osc;
    }
}

void PolySynth::setWaveforms(const std::vector<Waveform>& newWaveforms) {
    if (newWaveforms.size() == 4) {
        waveforms = newWaveforms;
        // Update all active oscillators with new waveforms
        for (auto& osc : oscillators) {
            if (osc->isVoiceActive()) {
                osc->setWaveform(waveforms[osc->currentWaveformIdx]);
            }
        }
    }
}

void PolySynth::setBaseFrequency(float freq) {
    baseFreq = std::clamp(freq, 20.0f, 10000.0f);
    
    // Update all oscillators with new base frequency
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setFrequency(baseFreq);
        }
    }
}

void PolySynth::setDetuneFactor(float factor) {
    detuneFactor = std::clamp(factor, 0.8f, 1.2f);
    
    // Update all oscillators with new detune
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setDetuneFactor(detuneFactor);
        }
    }
}

void PolySynth::setEnvelopeGain(float gain) {
    envelopeGainValue = std::clamp(gain, 0.0f, 1.0f);
    
    // Update all active oscillators with new envelope gain
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setEnvelopeGain(envelopeGainValue);
        }
    }
}

void PolySynth::triggerAttack(int voiceIdx, float velocity) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        oscillators[voiceIdx]->triggerAttack(velocity);
    }
}

void PolySynth::triggerRelease(int voiceIdx, bool releaseToZero) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        oscillators[voiceIdx]->triggerRelease(releaseToZero);
    }
}

void PolySynth::setModulationDepth(float depth) {
    modulationDepth = std::clamp(depth, 0.0f, 1.0f);
    
    // Update all active oscillators with new modulation depth
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setModulationDepth(modulationDepth);
        }
    }
}

void PolySynth::applyLFO(float rate, float amplitude) {
    lfoRate = std::clamp(rate, 0.5f, 20.0f);
    lfoAmplitude = std::clamp(amplitude, 0.0f, 1.0f);
    
    // Apply LFO to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyLFO(lfoRate, lfoAmplitude);
        }
    }
}

void PolySynth::setHarmonicContent(float level) {
    harmonicLevel = std::clamp(level, 0.1f, 2.0f);
    
    // Update all active oscillators with new harmonic content
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setHarmonicContent(harmonicLevel);
        }
    }
}

void PolySynth::applyChorus(float rate, float depth) {
    chorusRate = std::clamp(rate, 0.1f, 10.0f);
    chorusDepth = std::clamp(depth, 0.0f, 0.5f);
    
    // Apply chorus effect to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyChorus(chorusRate, chorusDepth);
        }
    }
}

void PolySynth::applyFlanger(float rate, float depth) {
    flangerRate = std::clamp(rate, 0.1f, 20.0f);
    flangerDepth = std::clamp(depth, 0.0f, 0.3f);
    
    // Apply flanger effect to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyFlanger(flangerRate, flangerDepth);
        }
    }
}

void PolySynth::setFilterCutoff(float cutoff, float resonance) {
    filterCutoff = std::clamp(cutoff, 20.0f, 20000.0f);
    filterResonance = std::clamp(resonance, 0.0f, 15.0f);
    
    // Apply filter to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setFilterCutoff(filterCutoff, filterResonance);
        }
    }
}

void PolySynth::addLayer(int voiceIdx, std::shared_ptr<LayeredOscillator> layer) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        oscillators[voiceIdx]->addLayer(layer);
    }
}

void PolySynth::setVoicing(int voiceIdx, const Voicing& voicing) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        oscillators[voiceIdx]->setVoicing(voicing);
    }
}

std::vector<std::shared_ptr<Oscillator>> PolySynth::getOscillatorInfo() const {
    std::vector<std::shared_ptr<Oscillator>> info;
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            info.push_back(osc);
        }
    }
    return info;
}

void PolySynth::applyAmpEnvelope(float amount, float attack, float decay, float sustain, float release) {
    ampEnvelope.attack = std::clamp(attack, 0.01f, 5.0f);
    ampEnvelope.decay = std::clamp(decay, 0.01f, 5.0f);
    ampEnvelope.sustain = std::clamp(sustain, 0.0f, 1.0f);
    ampEnvelope.release = std::clamp(release, 0.01f, 5.0f);
    ampEnvelope.amount = std::clamp(amount, 0.0f, 1.0f);
    
    // Apply amplitude envelope to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setAmpEnvelope(ampEnvelope.attack, ampEnvelope.decay, ampEnvelope.sustain, ampEnvelope.release);
        }
    }
}

void PolySynth::applyPitchEnvelope(float amount, float attack, float decay, float sustain, float release) {
    pitchEnvelope.amount = std::clamp(amount, 0.0f, 12.0f); // Semitones
    pitchEnvelope.attack = std::clamp(attack, 0.01f, 5.0f);
    pitchEnvelope.decay = std::clamp(decay, 0.01f, 5.0f);
    pitchEnvelope.sustain = std::clamp(sustain, -12.0f, 12.0f);
    pitchEnvelope.release = std::clamp(release, 0.01f, 5.0f);
    
    // Apply pitch envelope to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setPitchEnvelope(pitchEnvelope.amount, pitchEnvelope.attack, 
                                  pitchEnvelope.decay, pitchEnvelope.sustain, pitchEnvelope.release);
        }
    }
}

void PolySynth::applyVibrato(float rate, float depth) {
    vibratoRate = std::clamp(rate, 4.0f, 16.0f);
    vibratoDepth = std::clamp(depth, 5.0f, 500.0f); // Cents
    
    // Apply vibrato to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyVibrato(vibratoRate, vibratoDepth);
        }
    }
}

void PolySynth::setDelayTime(float time) {
    delayTime = std::clamp(time, 0.0f, 0.5f); // Seconds
    
    // Apply delay to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setDelayTime(delayTime);
        }
    }
}

void PolySynth::setReverbMix(float mix) {
    reverbMix = std::clamp(mix, 0.0f, 1.0f);
    
    // Apply reverb to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setReverbMix(reverbMix);
        }
    }
}

void PolySynth::applyWavetable(const std::vector<float>& table, float playbackRate) {
    wavetable.setTable(table);
    wavetable.playbackRate = std::clamp(playbackRate, 0.1f, 2.0f);
    
    // Apply wavetable to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyWavetable(wavetable.table, wavetable.playbackRate);
        }
    }
}

void PolySynth::setPolyphony(int voices) {
    polyphony = std::clamp(voices, 1, MAX_VOICING);
    
    // Reconfigure oscillator array to support new polyphony
    oscillators.resize(polyphony);
    for (int i = 0; i < polyphony; ++i) {
        auto osc = std::make_shared<Oscillator>(std::shared_ptr<AudioProcessor>(nullptr), 
                                                  waveforms[i % 4], baseFreq, detuneFactor, envelopeGainValue);
        oscillators[i] = osc;
    }
}

void PolySynth::setAttack(float attack) {
    attackTime = std::clamp(attack, 0.0f, 5.0f);
    
    // Apply to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setAttack(attackTime);
        }
    }
}

void PolySynth::setRelease(float release) {
    releaseTime = std::clamp(release, 0.01f, 10.0f);
    
    // Apply to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setRelease(releaseTime);
        }
    }
}

void PolySynth::setSustain(float sustain) {
    sustainLevel = std::clamp(sustain, 0.0f, 1.0f);
    
    // Apply to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setSustain(sustainLevel);
        }
    }
}

void PolySynth::setVelocity(float velocity) {
    velocityValue = std::clamp(velocity, 0.0f, 1.0f);
    
    // Apply to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setVelocity(velocityValue);
        }
    }
}

void PolySynth::setPitch(float pitch) {
    pitchFrequency = std::clamp(pitch, 20.0f, 10000.0f);
    
    // Apply to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setPitch(pitchFrequency);
        }
    }
}

void PolySynth::triggerNoteOn(int voiceIdx, float note, float velocity) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        auto& osc = oscillators[voiceIdx];
        osc->triggerNoteOn(note, velocity);
        
        // Update oscillator with new parameters
        osc->setFrequency(noteToFreq(note));
        osc->setVelocity(velocityValue);
    }
}

void PolySynth::triggerNoteOff(int voiceIdx) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        oscillators[voiceIdx]->triggerNoteOff();
    }
}

float PolySynth::noteToFreq(float noteNumber) const {
    // MIDI note to frequency conversion
    return 440.0f * powf(2.0f, (noteNumber - 69.0f) / 12.0f);
}

int PolySynth::freqToNote(float freq) const {
    // Frequency to MIDI note conversion
    return static_cast<int>(roundf(69.0f + 12.0f * log2f(freq / 440.0f)));
}

void PolySynth::setAllOscillatorsActive(bool active) {
    for (auto& osc : oscillators) {
        if (active) {
            osc->triggerNoteOn(69.0f, velocityValue); // A4 as default
        } else {
            osc->triggerNoteOff();
        }
    }
}

void PolySynth::applyBitCrush(int bits, int samples) {
    bitCrushBits = std::clamp(bits, 1, 24);
    bitCrushSamples = std::clamp(samples, 0, 48000);
    
    // Apply bitcrushing to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyBitCrush(bitCrushBits, bitCrushSamples);
        }
    }
}

void PolySynth::setSampleRate(int rate) {
    sampleRate = std::clamp(rate, 44100, 192000);
    
    // Update all active oscillators with new sample rate
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setSampleRate(sampleRate);
        }
    }
}

void PolySynth::applyWavefolder(float depth, float rate) {
    wavefolderDepth = std::clamp(depth, 0.0f, 1.0f);
    wavefolderRate = std::clamp(rate, 20.0f, 8000.0f);
    
    // Apply wavefolding to all active oscillators
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->applyWavefolder(wavefolderDepth, wavefolderRate);
        }
    }
}

void PolySynth::setMorphing(int currentTableIndex) {
    morphingCurrentTable = std::clamp(currentTableIndex, 0, static_cast<int>(morphingTables.size()) - 1);
    
    // Update all active oscillators with new morphing configuration
    for (auto& osc : oscillators) {
        if (osc->isVoiceActive()) {
            osc->setMorphing(morphingCurrentTable, morphingNextTable, morphingBlend);
        }
    }
}

void PolySynth::applyFrequencyModulation(float targetOscIdx, float sourceOscIdx, float depth) {
    if (targetOscIdx >= 0 && targetOscIdx < static_cast<int>(oscillators.size()) &&
        sourceOscIdx >= 0 && sourceOscIdx < static_cast<int>(oscillators.size())) {
        oscillators[targetOscIdx]->applyFrequencyModulation(sourceOscIdx, depth);
    }
}

void PolySynth::setArpeggiator(int voiceIdx, const ArpeggiatorConfig& config) {
    if (voiceIdx >= 0 && voiceIdx < static_cast<int>(oscillators.size())) {
        oscillators[voiceIdx]->setArpeggiator(config);
    }
}

PolySynthFactory::PolySynthFactory() = default;

std::unique_ptr<AudioModule> PolySynthFactory::create() {
    return std::make_unique<PolySynth>(nullptr);
}

bool PolySynthFactory::supportsPolyphony() const {
    return true;
}

size_t PolySynthFactory::getMaxVoices() const {
    return MAX_VOICING;
}

std::string PolySynthFactory::getName() const {
    return "PolySynth - Multi-oscillator Synthesizer";
}

void PolySynthFactory::setBaseFreq(float freq) {
    baseFreq = std::clamp(freq, 20.0f, 10000.0f);
}

float PolySynthFactory::getBaseFreq() const {
    return baseFreq;
}

void PolySynthFactory::setWaveforms(const std::vector<Waveform>& waveforms) {
    if (waveforms.size() == 4) {
        this->waveforms = waveforms;
    }
}

std::vector<Waveform> PolySynthFactory::getWaveforms() const {
    return this->waveforms;
}

void PolySynthFactory::setEnvelopes(const std::vector<std::shared_ptr<AudioEnvelope>>& envelopes) {
    if (envelopes.size() == 4) {
        this->envelopes = envelopes;
    }
}

std::vector<std::shared_ptr<AudioEnvelope>> PolySynthFactory::getEnvelopes() const {
    return this->envelopes;
}

} // namespace simon_sayz
