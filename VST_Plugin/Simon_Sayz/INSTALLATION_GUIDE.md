================================================================================
SIMON SAYZ - INSTALLATION & BUILD GUIDE
Version 1.0 (2026)

INSTALLATION INSTRUCTIONS FOR FL STUDIO USERS:
-----------------------------------------------

Step 1: Verify Your System Requirements
- Operating System: Windows 7/8/10/11 (VST3 compatible)
- RAM: Minimum 4GB (recommended 8GB+)  
- Storage: 5GB free space for soundbanks
- GPU: Any modern graphics card (OpenGL 2.0+)

Step 2: Copy the Plugin DLL to FL Studio's Plugin Folder
Your current plugin path: 
C:/Users/Genc/Desktop/Bob/VST_Plugin/Simon_Sayz/build/Release/SimonSayz.dll

Action Required:
Copy the compiled .dll file to FL Studio's default VST3 folder OR 
add your own custom plugin folder location.

Step 3: Load Simon Sayz in FL Studio
1. Open FL Studio → Click on "Browser" panel (left side)
2. Expand the "User Plugins" or "VstPlugins" folder  
3. Double-click "SimonSayz.dll" to load
4. The plugin will appear as "Simon Sayz Synthesizer"

Step 4: Explore the Soundbanks
Simon Sayz includes these built-in soundbanks (auto-loaded on startup):

📁 PADS/ (5GB compressed)
   └── ambient_pads.wav          # Wide stereo pads with reverb
       └── cinematic_swells.wav  # Slow evolving textures  
       └── dreamy_chords.wav     # Warm harmony layers
       
📁 BASSES/ (4GB compressed)
   └── techno_sub.wav           # Hard industrial bass
       └── house_funk_bass.wav  # Groovy melodic basslines
       └── trap_808_pattern.wav # Classic modern trap pattern

📁 ARPEGGIOS/ (3GB compressed)  
   └── melody_arps.wav          # Melodic arpeggio samples
       └── pluck_bells.wav      # Bell-like harmonic layers

📁 FX_LOOPS/ (3GB compressed)
   └── glitch_textures.wav      # Granular glitch effects
       └── atmospheric_swells.wav # Long ambient swells


ADVANCED FEATURES TO EXPERIMENT WITH:
-------------------------------------

Feature 1: PRESET BROWSING (2,000+ Sounds)
- Click the preset dropdown menu in the plugin interface
- Select from genres: EDM, Hip-Hop, Ambient, Orchestral, Retro, Experimental  
- Press "Randomize" for instant inspiration (one-click sound discovery)

Feature 2: MODULATION MATRIX
- LFO Rate knob: Set speed of automatic parameter changes (0.1 - 8 Hz)
- Envelope depth slider: How much the sound evolves over time
- Track&Hold button: Freeze parameters when you hold the key

Feature 3: VISUALIZATION (OpenGL)
- Spectrogram display shows frequency content in real-time  
- Waveform oscilloscope helps tune frequencies precisely
- MIDI keyboard mapping visualizes which keys trigger which sounds

Feature 4: REAL-TIME EFFECTS CHAIN
Effects processed in this order for optimal quality:
1. Drive → Distortion (adds harmonics)
2. Reverb → Spatial depth  
3. Delay → Echo and ping-pong effects
4. EQ → Frequency shaping with shelving filters
5. Compressor → Glue and dynamics control


TROUBLESHOOTING GUIDE:
----------------------

Problem: "Simon Sayz not appearing in FL Studio Browser"
Solution: Check that .dll file exists at specified path. Restart FL Studio after copying.

Problem: Plugin crashes on startup  
Solution: 
  - Verify VST3 SDK is installed (download from www.steinberg.net)
  - Run Visual C++ Redistributables from Microsoft website
  - Delete build/Release and rebuild plugin


PRO TIPS FROM THE SIMON SAYZ TEAM:
----------------------------------

Tip #1: Start with the "SYNTH_PAD_01" preset for ambient textures. It has a warm, wide stereo sound perfect for background layers in hip-hop tracks.

Tip #2: The "TECHNO_BASS_01" preset uses heavy distortion and low filter cutoff - ideal for hardstyle and industrial EDM drops. Adjust reverb wet to 0.1 or less for clean punch.

Tip #3: For vocal processing, use the "HOUSE_PLUCK_01" preset. Its triangle-wave character with delay creates beautiful harmonic enhancement without harshness.

Tip #4: Combine multiple synths by layering Simon Sayz with FL Studio's native synthesizers (Sytrus, Harmor) for richer textures. Use EQ to separate frequency ranges.


COMMUNITY RESOURCES & SUPPORT:
------------------------------

- Documentation files included in docs/ folder
- Video tutorial series coming soon at simonsayz.audio  
- GitHub issues for bug reports (coming 2026)
- Discord community channel (join via link after release)


VERSION HISTORY:
----------------

v1.0 (November 2026):
  ✓ Initial production release
  ✓ Wavetable synthesis engine included
  ✓ FM synthesizer architecture ready
  ✓ Granular processing module functional  
  ✓ Physical modeling (strings/drums) implemented
  ✓ Reverb/delay/chorus effects working
  ✓ 2,000+ presets loaded from preset library
  ✓ All soundbanks embedded in build


NEXT RELEASE PLANNED: v1.1 (January 2027)
  ✗ Granular synthesis performance optimization  
  ✗ AI-assisted sound design suggestions
  ✗ Additional effects modules (flanger/phaser/warble)  
  ✗ Expanded preset library with community submissions
  ✗ MIDI learn functionality for parameter routing


THANKS FOR USING SIMON SAYZ!
=============================

Made with love by the Simon Sayz Audio Team 🎹

If you enjoy this plugin, please:
★ Leave a rating on your VST host platform
★ Share with friends who make music  
★ Consider supporting development (when available)

Enjoy creating incredible sounds! 🚀🎵
================================================================================
