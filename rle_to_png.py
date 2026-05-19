import re
import os
from PIL import Image

def rle_to_png_custom_canvas(rle_string, output_path, grid_size, offset_x, offset_y, scale=10):
    # 1. Strip comments and isolate pattern data
    lines = [line for line in rle_string.splitlines() if not line.startswith('#')]
    clean_rle = "\n".join(lines)

    # 2. Find the end of the header
    header_match = re.search(r"x\s*=\s*\d+,\s*y\s*=\s*\d+.*?\n", clean_rle, re.IGNORECASE)
    data_start = header_match.end() if header_match else 0
    
    # Isolate data before the "!" stopper
    pattern_data = clean_rle[data_start:].replace("\n", "").replace("\r", "").split("!")[0]

    # 3. Create a square blank grid
    grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
    
    # 4. Parse RLE and place it at the offset
    curr_x, curr_y = offset_x, offset_y
    count_str = ""
    
    for char in pattern_data:
        if char.isdigit():
            count_str += char
        else:
            count = int(count_str) if count_str else 1
            count_str = ""
            if char == 'b': # dead cell
                curr_x += count
            elif char == 'o': # alive cell
                for _ in range(count):
                    if 0 <= curr_y < grid_size and 0 <= curr_x < grid_size:
                        grid[curr_y][curr_x] = 1
                    curr_x += 1
            elif char == '$': # end of line
                curr_y += count
                curr_x = offset_x

    # 5. Generate the PNG (White on Black)
    img_dim = grid_size * scale
    img = Image.new("RGB", (img_dim, img_dim), "black")
    pixels = img.load()

    for row in range(grid_size):
        for col in range(grid_size):
            if grid[row][col] == 1:
                for sy in range(scale):
                    for sx in range(scale):
                        pixels[col * scale + sx, row * scale + sy] = (255, 255, 255)

    img.save(output_path)
    print(f"Successfully saved {output_path}")

def main():
    source_dir = r"D:\Projects\GameOfLife\RLEs"
#THIS IS WHERE YOU SPECIFY YOUR OUTPUT FILE LOCATION.
    filename = input("Enter RLE filename: ")
    full_path = os.path.join(source_dir, filename)
    
    try:
        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        # Extract and display native pattern size from header metadata
        dim_match = re.search(r"x\s*=\s*(\d+),\s*y\s*=\s*(\d+)", content, re.IGNORECASE)
        if dim_match:
            pattern_w = dim_match.group(1)
            pattern_h = dim_match.group(2)
            print(f"\n---> Pattern file size: Width = {pattern_w} cells, Height = {pattern_h} cells\n")
        else:
            print("\n---> Notice: Could not extract native dimensions from the file header.\n")

        # User Prompts
        size = int(input("Enter grid dimension (square): "))
        ox = int(input("Placement X offset: "))
        oy = int(input("Placement Y offset: "))
        sc_input = input("Scale (default 10): ")
        sc = int(sc_input) if sc_input.strip() else 10
        
        base_path = full_path.rsplit('.', 1)[0]
        out_name = f"{base_path}_{size}.png"
        
        rle_to_png_custom_canvas(content, out_name, size, ox, oy, sc)
        
    except FileNotFoundError:
        print(f"Error: Could not find '{filename}' in {source_dir}")
    except ValueError as e:
        print(f"Input Error: {e}. Please ensure you enter whole numbers.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        # REVISED: Replaced the timer with an explicit prompt to wait for the user
        print("\n----------------------------------------")
        input("Press Enter to close this window...")

if __name__ == "__main__":
    main()