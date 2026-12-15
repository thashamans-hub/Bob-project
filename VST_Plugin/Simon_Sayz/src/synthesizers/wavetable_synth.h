/**
 * SIMON SAYZ - WAVE TABLE SYNTHESIS MODULE  
 * Implements wavetable morphing with phase modulation
 */

#include "wavetable_synth.h"
#include <cmath>
#include <algorithm>

// ============================================================================
// WAVE TABLE DATA STRUCTURE
// Each wavetable contains 1024 sample points in the range [-1.0, +1.0]
// ============================================================================
struct SimonSayzWavetable {
    float samples[1024];       // Waveform data (normalized -1 to +1)
    int harmonicContent;        // Number of harmonics present  
};

// ============================================================================
// SIMON SAYZ WAVE TABLE SYNTHESIS ENGINE
// Generates continuous, morphable waveforms using wavetable interpolation
// ============================================================================
class SimonSayzWavetableSynth {
public:
    SimonSayzWavetableSynth(int wavetableCount = 10) 
        : m_wavetableSize(1024),
          m_currentTableIndex(0),
          m_waveTableCount(wavetableCount) {
        
        // Initialize first table as pure sine wave
        for (int i = 0; i < m_wavetableSize; ++i) {
            float t = static_cast<float>(i) / m_wavetableSize;
            m_sineTable.samples[i] = sinf(2.0f * M_PI * t);
        }
        
        // Initialize last table as sawtooth wave  
        for (int i = 0; i < m_wavetableSize; ++i) {
            float t = static_cast<float>(i) / m_wavetableSize;
            m_sawtoothTable.samples[i] = 2.0f * ((M_PI * t % M_PI) / M_PI - 0.5f);
        }
        
        // Create intermediate tables (triangular, square, etc.)
        for (int i = 1; i < wavetableCount - 1; ++i) {
            WaveformTable table;
            generateWaveform(table.samples, static_cast<float>(i), wavetableCount);
            m_wavetables.push_back(std::move(table));
        }
    }
    
    // Generate output buffer for one audio period (48kHz at 2ms = ~96 samples)
    void generate(float* outputBuffer, size_t numSamples, float frequency, 
                 float wavetableMorphIndex, float detuneCents) {
        
        // Calculate phase increment based on frequency and sample rate
        float phaseIncrement = 2.0f * M_PI * frequency / 48000.0f;
        float detunedFreq = frequency * (1.0 + detuneCents / 1200.0f);
        
        // Adjust phase increment for actual frequency being used  
        phaseIncrement = 2.0f * M_PI * detunedFreq / 48000.0f;
        
        float accumulatedPhase = 0.0f;
        
        for (size_t i = 0; i < numSamples; ++i) {
            // Morph wavetable index (smooth interpolation between tables)
            float morphedIndex = clamp(wavetableMorphIndex, 0.0f, 1.0f);
            
            // Accumulate phase for continuous waveform generation
            accumulatedPhase += phaseIncrement;
            
            // Wrap phase when exceeding 2*PI to stay in range [0, 2*PI)
            while (accumulatedPhase >= 2.0f * M_PI) {
                accumulatedPhase -= 2.0f * M_PI;
            }
            
            // Interpolate between current and next wavetable for smooth morphing
            float tablePosition = fmod(accumulatedPhase / (2.0f * M_PI), 1.0f);
            
            // Output a single sample from morphed wavetable at this phase position  
            outputBuffer[i] = interpolateWavetable(morphedIndex, accumulatedPhase);
        }
    }
    
private:
    // Interpolate between two wavetables for smooth morphing
    float interpolateWavetable(float index, float accumulatedPhase) {
        int tableIndex = static_cast<int>(m_currentTableIndex + (index * m_waveTableCount));
        
        // Extract phase position in current table
        float normalizedPosition = fmod(accumulatedPhase / (2.0f * M_PI), 1.0f);
        size_t sampleIndex = static_cast<size_t>(normalizedPosition * m_wavetableSize);
        
        // Clamp to valid index range
        if (tableIndex >= 0 && tableIndex < m_wavetables.size()) {
            const auto& firstTable = m_sineTable;
            const auto& secondTable = 
                (tableIndex == 0) ? m_sawtoothTable : m_wavetables[tableIndex];
            
            float firstVal = firstTable.samples[static_cast<int>(sampleIndex)];
            float secondVal = secondTable.samples[static_cast<int>(sampleIndex)];
            
            // Linear interpolation between two tables
            return firstVal + (secondVal - firstVal) * index;
        }
        
        return 0.0f;  // Fallback if tableIndex out of bounds
    }
    
    void generateWaveform(float* samples, float morphProgress, int totalTables) {
        // Create intermediate waveform by blending sine and sawtooth shapes
        for (int i = 0; i < m_wavetableSize; ++i) {
            float t = static_cast<float>(i) / m_wavetableSize;
            
            // Base sine component
            float sineVal = sinf(2.0f * M_PI * t);
            
            // Base sawtooth component  
            float sawVal = 2.0f * ((M_PI * t % M_PI) / M_PI - 0.5f);
            
            // Morph between them with weighted average
            samples[i] = sineVal + (sawVal - sineVal) * morphProgress;
        }
    }
    
    size_t m_wavetableSize;
    int m_currentTableIndex;
    int m_waveTableCount;
    SimonSayzWavetable m_sineTable, m_sawtoothTable;
    std::vector<SimonSayzWavetable> m_wavetables;
};

// ============================================================================
// SIMON SAYZ WAVETABLE SYNTHESIS WITH ADDITIONAL FEATURES  
// Ring modulation and detune controls for more complex sounds
// ============================================================================
class SimonSayzAdvancedWavetableSynth {
public:
    SimonSayzAdvancedWavetableSynth() 
        : m_morphRate(0.1f), m_ringModulatorAmount(0.25f) {}
    
    // Process ring modulation (frequency mixing creates metallic harmonics)
    void applyRingModulation(float* inputBuffer, float amount, size_t numSamples) {
        for (size_t i = 0; i < numSamples; ++i) {
            float carrier = sinf(2.0f * M_PI * 400.0f / 48000.0f * static_cast<float>(i));
            inputBuffer[i] += carrier * inputBuffer[i] * amount;
        }
    }
    
private:
    float m_morphRate;      // Rate at which wavetable index changes (Hz)
    float m_ringModulatorAmount;  // Depth of ring modulation effect
};

// ============================================================================
// SIMON SAYZ OSCILLATOR MATRIX (MULTIPLE WAVETABLES PLAYING IN PARALLEL)
// Enables rich harmonics and stereo width
// ============================================================================
class SimonSayzOscillatorMatrix {
public:
    SimonSayzOscillatorMatrix(int oscillatorCount = 4, int wavetableCount = 10) 
        : m_numOscillators(oscillatorCount),
          m_wavetableCount(wavetableCount) {}
    
    // Generate multi-oscillator output with detuning for stereo width
    void generateMultiOscillator(float* outputBuffer, size_t numSamples, 
                                 float baseFrequency, std::vector<float> wavetableIndices) {
        
        // Each oscillator is slightly detuned from the others  
        for (size_t oscIdx = 0; oscIdx < m_numOscillators; ++oscIdx) {
            float detune = (static_cast<int>(oscIdx) - (m_numOscillators - 1) / 2) * 23.0f;
            float detunedFreq = baseFrequency * (1.0 + detune / 1200.0f);
            
            // Generate from assigned wavetable morph index  
            for (size_t i = 0; i < numSamples; ++i) {
                float t = static_cast<float>(i) / 48000.0f;
                
                // Calculate phase with detuned frequency
                float phase = 2.0f * M_PI * detunedFreq * t;
                float accumulatedPhase = fmod(phase, 2.0f * M_PI);
                
                // Sample from wavetable at this position  
                outputBuffer[i] += std::sin(accumulatedPhase) * 0.7f;
            }
        }
    }
    
private:
    int m_numOscillators;
    int m_wavetableCount;
};
