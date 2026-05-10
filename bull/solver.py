def find_cows(color_distribution, grid_size=12):
    """Solve the cow placement puzzle using backtracking.

    Rules:
    1. 12 cows total
    2. Each row and column has exactly one cow
    3. Each color has exactly one cow
    4. No two cows are adjacent (8 directions)

    Returns a list of (col, row) coordinates where row=0 is the bottom row.
    """
    # Build color groups: map each color to its possible positions
    color_groups = {}
    for r in range(grid_size):
        for c in range(grid_size):
            color = color_distribution[r][c]
            if color not in color_groups:
                color_groups[color] = []
            color_groups[color].append((r, c))

    # Sort colors by number of possible positions (fewest first for pruning)
    sorted_colors = sorted(color_groups.keys(), key=lambda clr: len(color_groups[clr]))

    # Backtracking search
    result = {}  # color -> (row, col)

    def is_valid_placement(row, col, placed):
        """Check if placing a cow at (row, col) violates any constraints."""
        for clr, (pr, pc) in placed.items():
            # No two cows in the same row or column
            if pr == row or pc == col:
                return False
            # No two cows adjacent (8 directions)
            if abs(pr - row) <= 1 and abs(pc - col) <= 1:
                return False
        return True

    def backtrack(color_index, placed):
        """Try to place cows for remaining colors."""
        if color_index == len(sorted_colors):
            return True  # All colors placed successfully

        color = sorted_colors[color_index]
        for row, col in color_groups[color]:
            if is_valid_placement(row, col, placed):
                placed[color] = (row, col)
                if backtrack(color_index + 1, placed):
                    return True
                del placed[color]

        return False  # No valid placement found for this color

    # Run the solver
    if backtrack(0, result):
        # Convert to grid format AND coordinate list
        # Grid format: grid[row][col] = color if cow is there, None otherwise
        # Note: display grid uses row 0 = top of image (row 12 in game coords)
        grid = [[None for _ in range(grid_size)] for _ in range(grid_size)]
        for color, (row, col) in result.items():
            grid[row][col] = color

        # Coordinates: (col, game_row) where game_row 0 is at the bottom
        # Image row 0 = game row 12, image row 11 = game row 0
        # But per the spec, coordinate from bottom-left: game_row = grid_size - 1 - image_row
        # Actually the spec says coordinate (0,0) from bottom-left with 1-12 numbers
        # Let's use 1-based coordinates matching the image's 1-12 labels
        # Image row index 0 -> game row 12, image row index 11 -> game row 1
        # Image col index 0 -> game col 1, image col index 11 -> game col 12
        coordinates = []
        for color, (row, col) in sorted(result.items()):
            game_row = grid_size - row  # row 0 in image = row 12 in game, row 11 = row 1
            game_col = col + 1          # col 0 in image = col 1 in game
            coordinates.append((game_col, game_row))

        # Sort coordinates by row then column
        coordinates.sort(key=lambda x: (x[1], x[0]))

        return grid, coordinates
    else:
        return None, None


def print_grid(grid):
    if grid is None:
        print("No solution found")
        return
    for row in grid:
        print(' '.join(str(cell) if cell else '.' for cell in row))