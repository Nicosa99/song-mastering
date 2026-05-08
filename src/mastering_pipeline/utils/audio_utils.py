import ffmpeg
import json
import logging
import subprocess
import os

logger = logging.getLogger(__name__)

def loudnorm_pass1(input_file, target_i=-14.0, target_tp=-1.0, target_lra=7.0):
    """Runs the first pass of loudnorm to get measured values."""
    try:
        # We use subprocess directly to avoid ffmpeg-python issues with complex filter strings if needed, 
        # but loudnorm is simple enough.
        cmd = [
            'ffmpeg', '-i', input_file,
            '-af', f'loudnorm=i={target_i}:tp={target_tp}:lra={target_lra}:print_format=json',
            '-f', 'null', '-'
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        err_str = result.stderr
        
        json_start = err_str.find('{')
        if json_start == -1:
            logger.error(f"Loudnorm pass 1 raw stderr: {err_str}")
            raise ValueError("Loudnorm pass 1 did not return JSON.")
        
        json_end = err_str.rfind('}') + 1
        json_body = err_str[json_start:json_end]
        
        return json.loads(json_body)
    except Exception as e:
        logger.error(f"Loudnorm pass 1 failed: {e}")
        raise

def loudnorm_pass2(input_file, output_file, stats, target_i=-14.0, target_tp=-1.0, target_lra=7.0):
    """Runs the second pass of loudnorm using measured values."""
    try:
        filter_str = (
            f"loudnorm=i={target_i}:tp={target_tp}:lra={target_lra}:"
            f"measured_i={stats['input_i']}:measured_tp={stats['input_tp']}:"
            f"measured_lra={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
            f"offset={stats['target_offset']}:linear=true"
        )
        cmd = [
            'ffmpeg', '-y', '-i', input_file,
            '-af', filter_str,
            '-acodec', 'pcm_s24le', '-ar', '44100',
            output_file
        ]
        subprocess.run(cmd, check=True, capture_output=True)
    except Exception as e:
        logger.error(f"Loudnorm pass 2 failed: {e}")
        raise

def apply_genre_processing(input_file, output_file, genre_cfg, stems=None):
    """
    Applies genre-specific processing. 
    Uses subprocess to call FFmpeg with a manually constructed filter complex.
    """
    if stems:
        # Complex filter for stems
        filter_parts = []
        inputs = []
        
        # 0: vocals, 1: drums, 2: bass, 3: other
        inputs.extend(['-i', stems['vocals'], '-i', stems['drums'], '-i', stems['bass'], '-i', stems['other']])
        
        # Bass processing (input 2)
        bass_filters = []
        if genre_cfg.get('bass', {}).get('mono'):
            bass_filters.append("pan=1c|c0=0.5*c0+0.5*c1")
        if 'eq_low_shelf' in genre_cfg.get('bass', {}):
            cfg = genre_cfg['bass']['eq_low_shelf']
            bass_filters.append(f"anequalizer=c0 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=1|c1 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=1")
        
        if bass_filters:
            filter_parts.append(f"[2:a]{','.join(bass_filters)}[bass_p]")
        else:
            filter_parts.append("[2:a]anull[bass_p]")
            
        # Drums processing (input 1)
        drums_filters = []
        if 'eq_peak' in genre_cfg.get('drums', {}):
            cfg = genre_cfg['drums']['eq_peak']
            drums_filters.append(f"anequalizer=c0 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=3|c1 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=3")
        
        if drums_filters:
            filter_parts.append(f"[1:a]{','.join(drums_filters)}[drums_p]")
        else:
            filter_parts.append("[1:a]anull[drums_p]")
            
        # Vocals processing (input 0)
        vocals_filters = []
        if 'eq_presence' in genre_cfg.get('vocals', {}):
            cfg = genre_cfg['vocals']['eq_presence']
            vocals_filters.append(f"anequalizer=c0 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=3|c1 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=3")
        if 'eq_harshness_cut' in genre_cfg.get('vocals', {}):
            cfg = genre_cfg['vocals']['eq_harshness_cut']
            vocals_filters.append(f"anequalizer=c0 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=3|c1 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=3")
            
        if vocals_filters:
            filter_parts.append(f"[0:a]{','.join(vocals_filters)}[vocals_p]")
        else:
            filter_parts.append("[0:a]anull[vocals_p]")
            
        # Other processing (input 3)
        other_filters = []
        if 'eq_high_shelf_cut' in genre_cfg.get('other', {}):
            cfg = genre_cfg['other']['eq_high_shelf_cut']
            other_filters.append(f"anequalizer=c0 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=2|c1 f={cfg['freq']} w={cfg['Q']} g={cfg['gain']} t=2")
            
        if other_filters:
            filter_parts.append(f"[3:a]{','.join(other_filters)}[other_p]")
        else:
            filter_parts.append("[3:a]anull[other_p]")
            
        # Mix
        filter_parts.append("[vocals_p][drums_p][bass_p][other_p]amix=inputs=4[mixed]")
        
        # Final stereo processing
        final_filters = []
        if 'stereo' in genre_cfg and 'low_end_mono_freq' in genre_cfg['stereo']:
            freq = genre_cfg['stereo']['low_end_mono_freq']
            # Crossover mono
            final_filters.append(f"asplit[a][b];[a]lowpass=f={freq},pan=stereo|c0=c0+c1|c1=c0+c1[a_m];[b]highpass=f={freq}[b_h];[a_m][b_h]amix=inputs=2:normalize=false")
            
        if final_filters:
            filter_parts.append(f"[mixed]{','.join(final_filters)}[out]")
            output_label = "[out]"
        else:
            output_label = "[mixed]"
            
        filter_complex = ";".join(filter_parts)
        
        cmd = ['ffmpeg', '-y'] + inputs + [
            '-filter_complex', filter_complex,
            '-map', output_label,
            '-acodec', 'pcm_s24le', '-ar', '44100',
            output_file
        ]
        
    else:
        # Stereo processing
        filters = []
        if 'stereo' in genre_cfg and 'low_end_mono_freq' in genre_cfg['stereo']:
            freq = genre_cfg['stereo']['low_end_mono_freq']
            filters.append(f"asplit[a][b];[a]lowpass=f={freq},pan=stereo|c0=c0+c1|c1=c0+c1[a_m];[b]highpass=f={freq}[b_h];[a_m][b_h]amix=inputs=2:normalize=false")
            
        cmd = ['ffmpeg', '-y', '-i', input_file]
        if filters:
            cmd.extend(['-af', ",".join(filters)])
        cmd.extend(['-acodec', 'pcm_s24le', '-ar', '44100', output_file])
        
    logger.debug(f"Running FFmpeg: {' '.join(cmd)}")
    subprocess.run(cmd, check=True, capture_output=True)
