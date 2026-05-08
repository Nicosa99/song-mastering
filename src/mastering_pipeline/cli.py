import argparse
import os
import logging
import sys
from mastering_pipeline.mastering import MasteringPipeline

def setup_logging(log_level=logging.INFO):
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )

def main():
    parser = argparse.ArgumentParser(description="SoulTune Mastering Pipeline CLI")
    parser.add_argument("--input", "-i", help="Input audio file or directory")
    parser.add_argument("--output", "-o", help="Output audio file or directory")
    parser.add_argument("--genre", "-g", help="Override genre (house, techno, goa, soul, rap, reggae)")
    parser.add_argument("--no-stems", action="store_true", help="Disable stem separation (stereo-only mastering)")
    parser.add_argument("--config", "-c", help="Path to custom genres.yaml")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    parser.add_argument("--temp-dir", default="temp", help="Temporary directory for processing")
    parser.add_argument("--device", help="Device to use for Demucs (e.g., cpu, cuda)")

    args = parser.parse_args()

    log_level = logging.DEBUG if args.debug else logging.INFO
    setup_logging(log_level)

    if not args.input:
        parser.print_help()
        sys.exit(1)

    pipeline = MasteringPipeline(config_path=args.config)

    if os.path.isfile(args.input):
        # Single file mode
        input_file = args.input
        if args.output:
            if os.path.isdir(args.output):
                output_file = os.path.join(args.output, f"mastered_{os.path.basename(input_file)}")
            else:
                output_file = args.output
        else:
            output_file = f"mastered_{os.path.basename(input_file)}"

        try:
            pipeline.master_track(
                input_file, 
                output_file, 
                genre=args.genre, 
                use_stems=not args.no_stems,
                temp_dir=args.temp_dir,
                device=args.device
            )
        except Exception as e:
            logging.error(f"Failed to master {input_file}: {e}")
            sys.exit(1)

    elif os.path.isdir(args.input):
        # Batch mode
        input_dir = args.input
        output_dir = args.output or "output"
        os.makedirs(output_dir, exist_ok=True)

        files = [f for f in os.listdir(input_dir) if f.lower().endswith(('.wav', '.flac', '.mp3'))]
        if not files:
            logging.info(f"No audio files found in {input_dir}")
            return

        logging.info(f"Found {len(files)} files in {input_dir}. Starting batch processing.")

        for filename in files:
            input_file = os.path.join(input_dir, filename)
            output_file = os.path.join(output_dir, f"mastered_{filename}")
            
            # Idempotency check (simplified)
            if os.path.exists(output_file):
                logging.info(f"Skipping {filename}, already mastered.")
                continue

            try:
                pipeline.master_track(
                    input_file, 
                    output_file, 
                    genre=args.genre, 
                    use_stems=not args.no_stems,
                    temp_dir=os.path.join(args.temp_dir, os.path.splitext(filename)[0]),
                    device=args.device
                )
            except Exception as e:
                logging.error(f"Failed to master {filename}: {e}")
                # Continue with next file in batch
                continue

    else:
        logging.error(f"Input {args.input} not found.")
        sys.exit(1)

if __name__ == "__main__":
    main()
