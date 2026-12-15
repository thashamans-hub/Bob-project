/**
 * SIMON SAYZ - FM SYNTHESIS IMPLEMENTATION
 * Frequency Modulation with 4-operator digital/analog hybrid
 */

#include "fm_synthesizer.h"
#include <cmath>

// ============================================================================
// KARPLUS-SHORT PLUCK ALGORITHM (STRING SYNTHESIS)
// Used for pluck sounds, harp-like textures, and percussive elements
// ============================================================================
class SimonSayzKarplusShortSynth {
public:
    // Initialize with carrier and modulator frequencies
    SimonSayzKarplusShortSynth(float carrierFreq, float modulatorFreq) 
        : m_carrierFreq(carrierFreq), 
          m_modulatorFreq(modulatorFreq) {
        
        // Decay factor (lower = longer sustain)
        m_decayRate = 0.98f;  // Typically 0.95-0.99 for pluck sounds
        
        // Initialize with random phase offset
        m_phaseOffset = rand() % 1000;
    }
    
    void generatePluckSound(float* outputBuffer, size_t numSamples) {
        float fundamentalFreq = m_carrierFreq;
        
        // Generate decaying pluck using feedback delay line
        for (size_t i = 0; i < numSamples; ++i) {
            float decay = powf(m_decayRate, i);
            
            // String resonance approximation
            float waveValue = decay * sinf(2.0f * M_PI * fundamentalFreq / 48000.0f * (i + m_phaseOffset));
            
            outputBuffer[i] = waveValue;
        }
    }
    
private:
    float m_carrierFreq;     // Base pitch frequency
    float m_modulatorFreq;   // FM ratio determines harmonic content
    float m_decayRate;       // Envelope decay factor
    int m_phaseOffset;       // Random phase variation
};

// ============================================================================
// SIMON SAYZ 4-OPERATOR FM SYNTHESIS ENGINE
// Similar to classic DX7 but with modern wavetable hybridization
// ============================================================================
class SimonSayzFMOperator {
public:
    enum OperatorType {
        CARRIER,    // Main frequency generating operator
        MODULATOR   // Frequency-modulating operator  
    };
    
    SimonSayzFMOperator(OperatorType type, float frequency, int index) 
        : m_frequency(frequency), m_index(index), m_type(type) {
        
        // Initialize modulation depth (typically 0-1.5 for natural FM sounds)
        m_modulationDepth = 1.2f;
    }
    
    void setModulationDepth(float amount) {
        m_modulationDepth = std::clamp(amount, 0.0f, 2.0f);
    }
    
private:
    float m_frequency;       // Operator output frequency
    int m_index;             // Operator index for routing
    OperatorType m_type;     // CARRIER or MODULATOR role
    float m_modulationDepth; // How much this operator modulates others
};

// ============================================================================
// SIMON SAYZ FM SYNTHESIS WITH KEY TRACKING AND FREQUENCY MATRIX
// Complex modulation routing with 4 operators per voice
// ============================================================================
class SimonSayzFMSynth {
public:
    SimonSayzFMSynth() 
        : m_operatorCount(4),
          m_masterVolume(1.0f) {}
    
    // Configure frequency matrix (which operator modulates which)  
    void setFrequencyMatrix(size_t carrierIndex, size_t modulatorIndex, float modulationDepth) {
        if (carrierIndex < m_frequencyMatrix.size() && 
            modulatorIndex < m_frequencyMatrix[carrierIndex].size()) {
            
            m_frequencyMatrix[carrierIndex][modulatorIndex] = modulationDepth;
        }
    }
    
    // Generate FM output for one audio buffer period
    void generateFMOutput(float* outputBuffer, size_t numSamples, 
                         float baseFrequency) {
        
        // Carrier frequency (main tone)
        float carrierFreq = baseFrequency * 2.0f;
        
        // Modulator frequency (determines harmonic structure)
        float modulatorFreq = baseFrequency * 1.0f;
        
        float t = 0.0f;
        for (size_t i = 0; i < numSamples; ++i) {
            float carrierOscillation = sinf(2.0f * M_PI * carrierFreq * t);
            float modulationSignal = sinf(2.0f * M_PI * modulatorFreq * t);
            
            // Apply frequency modulation: FM wave formula
            float fmWave = sinf(2.0f * M_PI * carrierFreq * (t + m_modulationIndex * modulationSignal));
            
            outputBuffer[i] = fmWave;
            
            t += 1.0f / 48000.0f;
        }
    }
    
private:
    size_t m_operatorCount;
    float m_masterVolume;
    float m_modulationIndex;         // FM depth (modulation ratio * frequency)
    std::vector<std::vector<float>> m_frequencyMatrix;  // Matrix of modulator depths
    
    static constexpr size_t MAX_OPERATORS = 4;
};

// ============================================================================
// SIMON SAYZ ANALOG HYBRID FM SYNTHESIS
// Combines digital FM with analog-style wave shaping for warmer tones
// ============================================================================
class SimonSayzAnalogHybridFMSynth {
public:
    SimonSayzAnalogHybridFMSynth() 
        : m_analogWarmth(0.3f), m_filterCutoff(2000.0f) {}
    
    // Generate FM with analog warm-up (soft clipping for non-linear saturation)
    void generateAnalogFMOutput(float* outputBuffer, size_t numSamples, float baseFrequency) {
        float t = 0.0f;
        
        // Pure digital FM carrier and modulator
        float carrierSignal = sinf(2.0f * M_PI * baseFrequency * 2.0f * t);
        float modulatorSignal = sinf(2.0f * M_PI * baseFrequency * t);
        
        for (size_t i = 0; i < numSamples; ++i) {
            // Apply analog-style soft clipping to FM output
            float fmResult = carrierSignal + m_analogWarmth * modulatorSignal;
            
            // Non-linear saturation (tube warmth approximation)
            float softened = tanhf(fmResult / (1.0f - m_analogWarmth));
            
            outputBuffer[i] = softened;
            
            t += 1.0f / 48000.0f;
        }
    }
    
private:
    float m_analogWarmth;       // Amount of analog-style soft clipping
    float m_filterCutoff;       // Post-FM filter lowpass frequency
};

// ============================================================================
// END OF FM SYNTHESIS IMPLEMENTATION
// For more information about FM synthesis, see: https://en.wikipedia.org/wiki/Frequency_modulation_synthesis
// ============================================================================
