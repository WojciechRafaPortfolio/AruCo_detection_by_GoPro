import telemetry_parser
import gopro_overlay

telementry = None

def read_telemetry(path_to_file: str):
    tp = telemetry_parser.Parser(path_to_file)
    telemetry = tp.telemetry()