import subprocess
import os
import logging

logger = logging.getLogger(__name__)

def separate_stems(input_file, output_dir, model="htdemucs", device=None):
    """
    Separates an audio file into 4 stems using Demucs.
    Returns a dictionary of stem paths.
    """
    logger.info(f"Starting stem separation for {input_file} using model {model} on device {device or 'auto'}")
    
    # demucs -o output_dir --name model input_file
    try:
        cmd = [
            "demucs",
            "-o", output_dir,
            "--name", model,
        ]
        if device:
            cmd.extend(["--device", device])
        cmd.append(input_file)
        
        # We assume 'demucs' is in the PATH (it should be in the venv's bin)
        result = subprocess.run(cmd, check=True, capture_output=True)
        
        # Demucs structure: output_dir/model/filename/stem.wav
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        stems_path = os.path.join(output_dir, model, base_name)
        
        stems = {
            "vocals": os.path.join(stems_path, "vocals.wav"),
            "drums": os.path.join(stems_path, "drums.wav"),
            "bass": os.path.join(stems_path, "bass.wav"),
            "other": os.path.join(stems_path, "other.wav")
        }
        
        # Verify stems exist
        for name, path in stems.items():
            if not os.path.exists(path):
                raise FileNotFoundError(f"Stem {name} not found at {path}")
        
        logger.info(f"Stem separation completed for {input_file}")
        return stems
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Demucs failed: {e.stderr.decode()}")
        raise
    except Exception as e:
        logger.error(f"Error during stem separation: {e}")
        raise
