import os
import yaml
import logging
from mastering_pipeline.utils.audio_utils import (
    loudnorm_pass1, loudnorm_pass2, apply_genre_processing
)
from mastering_pipeline.utils.demucs_utils import separate_stems

logger = logging.getLogger(__name__)

class MasteringPipeline:
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), 'config', 'genres.yaml')
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
            
    def get_genre(self, filename, explicit_genre=None):
        if explicit_genre:
            return explicit_genre
        
        # Enhanced heuristic: look for genre name or synonyms in filename
        filename_lower = filename.lower()
        
        # Genre mapping with synonyms
        synonyms = {
            "rap": ["rap", "trap", "hiphop", "rnb", "hip-hop"],
            "house": ["house", "deep-house", "slap-house"],
            "techno": ["techno", "minimal"],
            "goa": ["goa", "psytrance", "psy"],
            "reggae": ["reggae", "dancehall", "dub"]
        }
        
        for genre, keys in synonyms.items():
            for key in keys:
                if key in filename_lower:
                    return genre
                    
        # Fallback to keys directly
        for genre in self.config['genres'].keys():
            if genre in filename_lower:
                return genre
                
        return "house" # Default genre
    
    def master_track(self, input_file, output_file, genre=None, use_stems=True, temp_dir="temp", device=None):
        genre = self.get_genre(input_file, genre)
        genre_cfg = self.config['genres'].get(genre)
        
        logger.info(f"Mastering track: {input_file} | Genre: {genre}")
        
        os.makedirs(temp_dir, exist_ok=True)
        
        processed_mix_path = os.path.join(temp_dir, f"processed_{os.path.basename(input_file)}")
        
        stems = None
        if use_stems:
            try:
                stems_dir = os.path.join(temp_dir, "stems")
                stems = separate_stems(input_file, stems_dir, device=device)
            except Exception as e:
                logger.warning(f"Stem separation failed, falling back to stereo mastering: {e}")
                use_stems = False

        # Apply genre-specific processing (stems or stereo)
        apply_genre_processing(input_file, processed_mix_path, genre_cfg, stems=stems if use_stems else None)
            
        # Loudness Normalization (Mastering)
        ln_cfg = genre_cfg.get('loudnorm', self.config['default_loudnorm'])
        target_i = ln_cfg.get('i', self.config['default_loudnorm']['i'])
        target_tp = ln_cfg.get('tp', self.config['default_loudnorm']['tp'])
        target_lra = ln_cfg.get('lra', self.config['default_loudnorm']['lra'])
        
        logger.info(f"Applying loudnorm: I={target_i}, TP={target_tp}, LRA={target_lra}")
        
        stats = loudnorm_pass1(processed_mix_path, target_i, target_tp, target_lra)
        loudnorm_pass2(processed_mix_path, output_file, stats, target_i, target_tp, target_lra)
        
        logger.info(f"Mastering finished: {output_file}")
        return output_file
