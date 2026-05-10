import cv2
import numpy as np


def extract_color_distribution(image_path, grid_size=12):
    """Extract color distribution from a pre-cropped 12x12 grid image.

    The input image should be a cropped grid without coordinate axes.
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f'Failed to load image at {image_path}')

    # Resize to exactly grid_size x grid_size
    resized = cv2.resize(image, (grid_size, grid_size), interpolation=cv2.INTER_AREA)

    # Extract pixel colors and quantize into 12 color groups
    raw_grid = []
    for i in range(grid_size):
        row_colors = []
        for j in range(grid_size):
            cell = resized[i, j]
            hex_color = '#{:02x}{:02x}{:02x}'.format(cell[2], cell[1], cell[0])
            row_colors.append(hex_color)
        raw_grid.append(row_colors)

    # Quantize into exactly 12 color groups
    color_distribution = quantize_colors(raw_grid, num_colors=grid_size)

    return color_distribution


def quantize_colors(grid, num_colors=12):
    """Group similar hex colors into exactly num_colors distinct categories."""
    all_colors = {}
    for i, row in enumerate(grid):
        for j, color in enumerate(row):
            if color not in all_colors:
                all_colors[color] = []
            all_colors[color].append((i, j))

    if len(all_colors) <= num_colors:
        return grid

    color_list = list(all_colors.keys())
    rgb_values = []
    for c in color_list:
        r = int(c[1:3], 16)
        g = int(c[3:5], 16)
        b = int(c[5:7], 16)
        rgb_values.append([r, g, b])

    rgb_array = np.float32(rgb_values)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    _, labels, centers = cv2.kmeans(rgb_array, num_colors, None, criteria, 10, cv2.KMEANS_PP_CENTERS)

    color_map = {}
    for idx, original_color in enumerate(color_list):
        cluster = labels[idx][0]
        center_rgb = centers[int(cluster)]
        new_hex = '#{:02x}{:02x}{:02x}'.format(
            int(round(center_rgb[0])),
            int(round(center_rgb[1])),
            int(round(center_rgb[2]))
        )
        color_map[original_color] = new_hex

    new_grid = []
    for row in grid:
        new_row = [color_map[c] for c in row]
        new_grid.append(new_row)

    return new_grid