import os
import sys

try:
    from dotenv import load_dotenv
except ImportError:
    print(
        "ERROR: python-dotenv is not installed. Run:\n"
        "\tpip install python-dotenv")
    sys.exit(1)

load_dotenv(sys.argv[1])

WIDTH = os.getenv("WIDTH", )
HEIGHT = os.getenv("HEIGHT", )
ENTRY = os.getenv("ENTRY", )
EXIT = os.getenv("EXIT", )
OUTPUT_FILE = os.getenv("OUTPUT_FILE", )
PERFECT = os.getenv("PERFECT", )
SEED = os.getenv("SEED", "None")
ALGORITHM = os.getenv("ALGORITHM", "simple")
DISPLAY_MODE = os.getenv("DISPLAY_MODE", "standard")

print(type(WIDTH))
print(type(HEIGHT))
print(type(ENTRY))
print(type(EXIT))
print(type(OUTPUT_FILE))
print(type(PERFECT))
print(type(SEED))
print(type(ALGORITHM))
print(type(DISPLAY_MODE))

# class egal(enum):
#     WIDTH=1
    
# class Cell

# class MazeGenerator():
#     def __init__(self)
#         self.width = WIDTH