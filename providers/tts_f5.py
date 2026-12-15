from pathlib import Path
import torch
import torchaudio
import logging
from typing import Optional, Dict, Any
from ...base.provider import BaseProvider
from ...utils._prepare_error import _prepare_error
from ..tts_f5 import F5TTSConfig

logger = logging.getLogger(__name__)

class F5TTSProvider(BaseProvider):
    def __init__(self, config: F5TTSConfig):
        self.config = config
        self.audio_config = config.get_audio_config()
        super().__init__()

    async def generate(self, request: Any) -> Dict[str, Any]:
        try:
            from f5_tts.app import F5TTSPreTrainedApp
            
            model = F5TTSPreTrainedApp(
                pretrained_path=self.config.get("pretrained_path", "checkpoints/f5-tts-fusion-v1.0/24khz"),
                device="cuda" if torch.cuda.is_available() else "cpu",
                threads=4,
            )

            # Prepare prompt and speaker embedding
            if hasattr(request, "text"):
                text = request.text
            else:
                text = ""
                
            if hasattr(request, "speaker_id") and request.speaker_id is not None:
                speaker_embed = model.get_speaker_embedding(request.speaker_id)
            else:
                speaker_embed = None

            # Generate audio samples using the model
            audio_samples = model.apply_inference(
                text=[text],
                spk_emb=speaker_embed,
                repetition_penalty=request.repetition_penalty if hasattr(request, "repetition_penalty") else 1.0,
                speed=request.speed if hasattr(request, "speed") else 1.0,
            )

            if audio_samples is None:
                raise ValueError("Model generation returned None.")

            # Reshape to (channels, time) and convert to numpy for audio file writing
            # The model usually outputs a single channel sequence or batched.
            if len(audio_samples.shape) == 2:
                audio_samples = audio_samples[0]  # Select first sample if batched
            
            audio_np = audio_samples.cpu().numpy()

            # Determine output path (simulated relative to installation folder for portability)
            install_folder = Path(self.config.get("install_folder", "C:/Users/Genc/Desktop/Bob"))
            output_dir = install_folder / "generated_audio"
            output_dir.mkdir(exist_ok=True, parents=True)
            
            filename = f"f5_tts_{request.text.replace(' ', '_').replace('.', '')}.wav"
            audio_path = str(output_dir / filename)

            # Save to WAV
            try:
                # Ensure sample rate matches model config (typically 24000 or 44100 depending on the variant)
                torchaudio.save(audio_path, torch.tensor(audio_np).unsqueeze(0), self.audio_config["sample_rate"])
                
                duration = len(audio_np) / self.audio_config["sample_rate"]
                
                logger.info(f"Generated audio: {filename} ({duration:.2f}s)")
                
                return {
                    "audio_path": audio_path,
                    "sample_rate": self.audio_config["sample_rate"],
                    "duration_seconds": duration,
                    "message": None
                }
            except Exception as save_exc:
                _prepare_error(save_exc)
                raise RuntimeError(f"Failed to write audio file: {save_exc}")

        except Exception as e:
            _prepare_error(e)
            raise RuntimeError(f"Inference failed: {e}")

    @staticmethod
    def available() -> bool:
        """Check if the F5-TTS provider and dependencies are available."""
        try:
            from importlib.util import find_spec
            return find_spec("f5_tts") is not None
        except ImportError:
            return False
