import curses

entry: tuple[int, int] = (1, 1)      # (x, y)
exit_pos: tuple[int, int] = (19, 14) # (x, y)
path: str = "ESEENEEESSSEESESSESESSSSEEEEEESES"

# Each cell is [N, E, S, W] (bit 0 = N, bit 1 = E, bit 2 = S, bit 3 = W)
maze: list[list[list[int]]] = [
    [[1,0,0,1],[1,0,0,0],[1,1,0,0],[1,0,0,1],[1,0,1,0],[1,0,1,0],[1,0,0,0],[1,0,0,0],[1,0,0,0],[1,0,0,0],[1,0,1,0],[1,0,1,0],[1,0,1,0],[1,0,1,0],[1,0,0,0],[1,0,1,0],[1,0,1,0],[1,0,0,0],[1,0,1,0],[1,1,0,0],[1,0,0,1],[1,0,1,0],[1,0,0,0],[1,0,1,0],[1,1,0,0]],
    [[0,1,0,1],[0,0,1,1],[0,1,0,0],[0,1,0,1],[1,0,0,1],[1,0,0,0],[0,0,0,0],[0,1,0,0],[0,0,0,1],[0,1,0,0],[1,0,0,1],[1,0,0,0],[1,0,0,0],[1,1,0,0],[0,0,0,1],[1,0,1,0],[1,0,1,0],[0,1,1,0],[1,0,0,1],[0,1,0,0],[0,0,1,1],[1,1,0,0],[0,1,0,1],[1,0,0,1],[0,1,0,0]],
    [[0,0,0,1],[1,0,0,0],[0,0,1,0],[0,0,1,0],[0,0,0,0],[0,1,0,0],[0,1,0,1],[0,1,0,1],[0,0,1,1],[0,0,1,0],[0,1,0,0],[0,1,0,1],[0,0,1,1],[0,1,0,0],[0,1,0,1],[1,0,0,1],[1,0,0,0],[1,1,0,0],[0,0,0,1],[0,0,1,0],[1,0,1,0],[0,1,0,0],[0,1,0,1],[0,0,0,1],[0,1,1,0]],
    [[0,1,0,1],[0,0,0,1],[1,0,0,0],[1,0,0,0],[0,1,1,0],[0,1,0,1],[0,1,0,1],[0,0,0,1],[1,0,1,0],[1,0,1,0],[0,1,0,0],[0,0,0,1],[1,0,0,0],[0,1,0,0],[0,0,1,1],[0,0,0,0],[0,0,0,0],[0,1,0,0],[0,0,0,1],[1,0,0,0],[1,1,0,0],[0,0,0,1],[0,1,1,0],[0,0,0,1],[1,1,0,0]],
    [[0,0,0,1],[0,1,1,0],[0,0,0,1],[0,1,1,0],[1,0,0,1],[0,1,1,0],[0,0,0,1],[0,0,1,0],[1,0,1,0],[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,1,0,1],[0,0,0,1],[1,1,0,0],[0,0,0,1],[0,1,1,0],[0,0,0,1],[0,0,1,0],[0,1,1,0],[0,0,1,1],[0,1,1,0],[1,0,0,1],[0,0,1,0],[0,1,0,0]],
    [[0,0,0,1],[1,0,0,0],[0,1,0,0],[1,0,0,1],[0,0,1,0],[1,0,0,0],[0,0,1,0],[1,1,0,0],[1,0,0,1],[0,0,1,0],[1,1,0,0],[0,1,0,1],[0,0,0,1],[0,1,0,0],[0,0,0,1],[0,0,1,0],[1,0,1,0],[0,1,0,0],[1,0,0,1],[1,0,1,0],[1,0,1,0],[1,1,0,0],[0,0,0,1],[1,0,0,0],[0,1,0,0]],
    [[0,0,0,1],[0,0,1,0],[0,0,1,0],[0,1,1,0],[1,0,0,1],[0,0,1,0],[1,1,0,0],[0,1,0,1],[0,0,0,1],[1,0,1,0],[0,1,0,0],[0,0,1,1],[0,1,0,0],[0,0,1,1],[0,0,1,0],[1,0,1,0],[1,0,0,0],[0,1,0,0],[0,1,0,1],[1,0,0,1],[1,0,1,0],[0,1,0,0],[0,0,0,1],[0,1,1,0],[0,1,0,1]],
    [[0,1,0,1],[1,0,0,1],[1,0,1,0],[1,0,0,0],[0,1,0,0],[1,0,0,1],[0,1,0,0],[0,0,1,1],[0,1,0,0],[1,1,1,1],[0,0,0,1],[1,0,0,0],[0,1,1,0],[1,1,1,1],[1,1,1,1],[1,1,1,1],[0,1,0,1],[0,1,0,1],[0,0,1,1],[0,1,0,0],[1,0,0,1],[0,1,1,0],[0,0,0,1],[1,0,1,0],[0,1,0,0]],
    [[0,0,0,1],[0,0,1,0],[1,0,0,0],[0,1,1,0],[0,0,1,1],[0,1,0,0],[0,0,0,1],[1,0,1,0],[0,1,0,0],[1,1,1,1],[0,0,1,1],[0,0,1,0],[1,0,0,0],[1,0,1,0],[1,1,1,0],[1,1,1,1],[0,0,0,1],[0,1,0,0],[1,0,0,1],[0,1,0,0],[0,0,0,1],[1,0,1,0],[0,0,1,0],[1,0,1,0],[0,1,0,0]],
    [[0,0,0,1],[1,0,0,0],[0,0,1,0],[1,0,1,0],[1,1,0,0],[0,1,0,1],[0,0,1,1],[1,0,1,0],[0,1,1,0],[1,1,1,1],[1,1,1,1],[1,1,1,1],[0,1,0,1],[1,1,1,1],[1,1,1,1],[1,1,1,1],[0,0,0,1],[0,1,1,0],[0,1,0,1],[0,1,0,1],[0,0,0,1],[1,0,0,0],[1,0,1,0],[1,1,0,0],[0,1,0,1]],
    [[0,0,0,1],[0,0,1,0],[1,0,0,0],[1,0,0,0],[0,1,0,0],[0,0,0,1],[1,0,0,0],[1,1,0,0],[1,0,0,1],[1,0,0,0],[1,1,0,0],[1,1,1,1],[0,1,0,1],[1,1,1,1],[1,0,1,1],[1,0,1,0],[0,0,0,0],[1,1,0,0],[0,0,1,1],[0,1,0,0],[0,1,0,1],[0,0,1,1],[1,0,0,0],[0,0,0,0],[0,1,0,0]],
    [[0,0,0,1],[1,0,0,0],[0,1,0,0],[0,1,0,1],[0,0,0,1],[0,1,0,0],[0,1,0,1],[0,0,1,1],[0,1,1,0],[0,0,1,1],[0,1,0,0],[1,1,1,1],[0,1,0,1],[1,1,1,1],[1,1,1,1],[1,1,1,1],[0,1,0,1],[0,0,1,1],[1,0,1,0],[0,0,1,0],[0,1,1,0],[1,0,0,1],[0,1,0,0],[0,1,0,1],[0,1,0,1]],
    [[0,1,0,1],[0,1,0,1],[0,1,0,1],[0,1,0,1],[0,1,0,1],[0,0,0,1],[0,0,1,0],[1,0,1,0],[1,1,0,0],[1,0,0,1],[0,0,1,0],[1,1,0,0],[0,0,1,1],[1,0,0,0],[1,0,0,0],[1,0,0,0],[0,0,1,0],[1,0,0,0],[1,1,0,0],[1,0,0,1],[1,0,1,0],[0,1,1,0],[0,1,0,1],[0,1,0,1],[0,1,0,1]],
    [[0,0,0,1],[0,1,1,0],[0,0,0,1],[0,1,0,0],[0,0,1,1],[0,0,1,0],[1,0,1,0],[1,1,0,0],[0,0,1,1],[0,0,1,0],[1,1,0,0],[0,0,1,1],[1,1,0,0],[0,0,1,1],[0,1,1,0],[0,0,1,1],[1,1,0,0],[0,1,0,1],[0,0,0,1],[0,1,0,0],[1,0,0,1],[1,0,0,0],[0,1,1,0],[0,0,1,1],[0,1,0,0]],
    [[0,0,0,1],[1,1,0,0],[0,1,0,1],[0,0,1,1],[1,0,0,0],[1,0,0,0],[1,0,0,0],[0,0,1,0],[1,0,1,0],[1,0,0,0],[0,1,1,0],[1,0,0,1],[0,1,0,0],[1,0,0,1],[1,0,0,0],[1,0,1,0],[0,1,0,0],[0,0,0,1],[0,1,1,0],[0,1,0,1],[0,0,0,1],[0,1,1,0],[1,0,0,1],[1,0,1,0],[0,1,1,0]],
    [[0,0,0,1],[0,1,0,0],[0,0,1,1],[1,1,0,0],[0,0,0,1],[0,1,1,0],[0,0,0,1],[1,0,0,0],[1,0,1,0],[0,0,1,0],[1,0,0,0],[0,1,1,0],[0,0,1,1],[0,0,1,0],[0,1,0,0],[1,0,0,1],[0,1,0,0],[0,1,0,1],[1,0,0,1],[0,1,1,0],[0,0,0,1],[1,0,1,0],[0,1,1,0],[1,0,0,1],[1,1,0,0]],
    [[0,0,0,1],[0,1,0,0],[1,0,0,1],[0,0,1,0],[0,1,0,0],[1,0,0,1],[0,1,1,0],[0,0,0,1],[1,0,0,0],[1,0,0,0],[0,0,1,0],[1,0,0,0],[1,0,0,0],[1,1,0,0],[0,0,0,1],[0,0,1,0],[0,0,1,0],[0,0,1,0],[0,1,0,0],[1,0,0,1],[0,0,1,0],[1,0,1,0],[1,0,1,0],[0,1,0,0],[0,1,0,1]],
    [[0,1,0,1],[0,0,1,1],[0,1,1,0],[1,0,0,1],[0,0,1,0],[0,0,1,0],[1,1,0,0],[0,1,0,1],[0,1,0,1],[0,0,0,1],[1,1,0,0],[0,1,0,1],[0,1,0,1],[0,0,0,1],[0,0,1,0],[1,0,0,0],[1,1,0,0],[1,0,0,1],[0,1,0,0],[0,0,1,1],[1,1,0,0],[1,0,0,1],[1,1,0,0],[0,0,0,1],[0,1,0,0]],
    [[0,0,0,1],[1,1,0,0],[1,0,0,1],[0,0,1,0],[1,0,1,0],[1,1,0,0],[0,1,0,1],[0,0,0,1],[0,1,0,0],[0,0,1,1],[0,0,1,0],[0,1,1,0],[0,0,0,1],[0,0,1,0],[1,0,1,0],[0,1,1,0],[0,0,0,1],[0,1,0,0],[0,0,0,1],[1,0,0,0],[0,1,0,0],[0,1,0,1],[0,1,0,1],[0,0,0,1],[0,1,0,0]],
    [[0,0,1,1],[0,0,1,0],[0,0,1,0],[1,0,1,0],[1,0,1,0],[0,1,1,0],[0,0,1,1],[0,1,1,0],[0,0,1,1],[1,0,1,0],[1,0,1,0],[1,0,1,0],[0,0,1,0],[1,0,1,0],[1,0,1,0],[1,0,1,0],[0,0,1,0],[0,1,1,0],[0,0,1,1],[0,0,1,0],[0,0,1,0],[0,1,1,0],[0,0,1,1],[0,0,1,0],[0,1,1,0]],
]
import curses

CORNER_GLYPHS: dict[int, str] = {
    0: " ",
    1: "╵",
    2: "╶",
    3: "└",
    4: "╷",
    5: "│",
    6: "┌",
    7: "├",
    8: "╴",
    9: "┘",
    10: "─",
    11: "┴",
    12: "┐",
    13: "┤",
    14: "┬",
    15: "┼",
}

PATH_GLYPHS: dict[int, str] = {
    0: "●",
    1: "╹",
    2: "╺",
    3: "┗",
    4: "╻",
    5: "┃",
    6: "┏",
    7: "┣",
    8: "╸",
    9: "┛",
    10: "━",
    11: "┻",
    12: "┓",
    13: "┫",
    14: "┳",
    15: "╋",
}

WALL_THEMES: list[tuple[str, int]] = [
    ("White", curses.COLOR_WHITE),
    ("Cyan", curses.COLOR_CYAN),
    ("Blue", curses.COLOR_BLUE),
    ("Magenta", curses.COLOR_MAGENTA),
    ("Green", curses.COLOR_GREEN),
]


def build_path_coords(
    start: tuple[int, int], moves: str
) -> list[tuple[int, int]]:
    deltas = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    x, y = start
    coords = [(x, y)]
    for move in moves:
        dx, dy = deltas[move]
        x += dx
        y += dy
        coords.append((x, y))
    return coords


def get_corner_glyph(
    grid: list[list[list[int]]], vx: int, vy: int
) -> str:
    rows = len(grid)
    cols = len(grid[0])

    up = (
        vy > 0
        and (
            (vx < cols and grid[vy - 1][vx][3] == 1)
            or (vx > 0 and grid[vy - 1][vx - 1][1] == 1)
        )
    )
    down = (
        vy < rows
        and (
            (vx < cols and grid[vy][vx][3] == 1)
            or (vx > 0 and grid[vy][vx - 1][1] == 1)
        )
    )
    left = (
        vx > 0
        and (
            (vy < rows and grid[vy][vx - 1][0] == 1)
            or (vy > 0 and grid[vy - 1][vx - 1][2] == 1)
        )
    )
    right = (
        vx < cols
        and (
            (vy < rows and grid[vy][vx][0] == 1)
            or (vy > 0 and grid[vy - 1][vx][2] == 1)
        )
    )

    mask = (int(up) << 0) | (int(right) << 1) | (int(down) << 2) | (int(left) << 3)
    return CORNER_GLYPHS[mask]


def draw_path(
    stdscr: curses.window,
    coords: list[tuple[int, int]],
    ox: int,
    oy: int,
    attr: int,
) -> None:
    connections: dict[tuple[int, int], int] = {pos: 0 for pos in coords}

    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        if x2 == x1 + 1:
            connections[(x1, y1)] |= 2  # E
            connections[(x2, y2)] |= 8  # W
        elif x2 == x1 - 1:
            connections[(x1, y1)] |= 8  # W
            connections[(x2, y2)] |= 2  # E
        elif y2 == y1 + 1:
            connections[(x1, y1)] |= 4  # S
            connections[(x2, y2)] |= 1  # N
        elif y2 == y1 - 1:
            connections[(x1, y1)] |= 1  # N
            connections[(x2, y2)] |= 4  # S

    for (x, y), mask in connections.items():
        cy = oy + y * 2
        cx = ox + x * 3
        stdscr.addstr(cy + 1, cx + 1, PATH_GLYPHS[mask], attr)
        if mask & 2:  # connects East
            stdscr.addstr(cy + 1, cx + 2, "━", attr)
            stdscr.addstr(cy + 1, cx + 3, "━", attr)
        if mask & 4:  # connects South
            stdscr.addstr(cy + 2, cx + 1, "┃", attr)


def draw_maze(
    stdscr: curses.window,
    grid: list[list[list[int]]],
    start: tuple[int, int],
    end: tuple[int, int],
    moves: str,
) -> None:
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()

    theme_idx = 0
    curses.init_pair(1, WALL_THEMES[theme_idx][1], -1)  # walls
    curses.init_pair(2, curses.COLOR_GREEN, -1)         # entry
    curses.init_pair(3, curses.COLOR_RED, -1)           # exit
    curses.init_pair(4, curses.COLOR_YELLOW, -1)        # path
    curses.init_pair(5, curses.COLOR_CYAN, -1)          # "42" closed blocks
    curses.init_pair(6, curses.COLOR_WHITE, -1)         # HUD

    rows = len(grid)
    cols = len(grid[0])
    maze_h = rows * 2 + 1
    maze_w = cols * 3 + 1
    req_h = maze_h + 3
    req_w = maze_w + 2

    path_coords = build_path_coords(start, moves)
    show_path = True
    animating = False
    visible_steps = len(path_coords)

    while True:
        stdscr.erase()
        max_h, max_w = stdscr.getmaxyx()

        if max_h < req_h or max_w < req_w:
            msg = (
                f"Resize terminal to at least {req_w}x{req_h} "
                f"(current: {max_w}x{max_h}) | [q] quit"
            )
            stdscr.addstr(0, 0, msg[: max_w - 1])
            stdscr.refresh()
            stdscr.timeout(-1)
            if stdscr.getch() in (ord("q"), ord("Q"), 27):
                break
            continue

        oy = max(0, (max_h - req_h) // 2)
        ox = max(0, (max_w - maze_w) // 2)

        wall_attr = curses.color_pair(1)
        path_attr = curses.color_pair(4) | curses.A_BOLD
        block_attr = curses.color_pair(5)

        # 1. Draw wall segments and "42" solid cells
        for y in range(rows):
            for x in range(cols):
                n, e, s, w = grid[y][x]
                cy = oy + y * 2
                cx = ox + x * 3

                if n:
                    stdscr.addstr(cy, cx + 1, "──", wall_attr)
                if s:
                    stdscr.addstr(cy + 2, cx + 1, "──", wall_attr)
                if w:
                    stdscr.addstr(cy + 1, cx, "│", wall_attr)
                if e:
                    stdscr.addstr(cy + 1, cx + 3, "│", wall_attr)

                if n and e and s and w:
                    stdscr.addstr(cy + 1, cx + 1, "██", block_attr)

        # 2. Draw exact Unicode corner junctions
        for vy in range(rows + 1):
            for vx in range(cols + 1):
                glyph = get_corner_glyph(grid, vx, vy)
                if glyph != " ":
                    stdscr.addstr(oy + vy * 2, ox + vx * 3, glyph, wall_attr)

        # 3. Draw solution path
        if show_path:
            draw_path(stdscr, path_coords[:visible_steps], ox, oy, path_attr)

        # 4. Draw entry & exit markers on top
        sx, sy = start
        ex, ey = end
        stdscr.addstr(
            oy + sy * 2 + 1,
            ox + sx * 3 + 1,
            "S▶",
            curses.color_pair(2) | curses.A_BOLD,
        )
        stdscr.addstr(
            oy + ey * 2 + 1,
            ox + ex * 3 + 1,
            "◎E",
            curses.color_pair(3) | curses.A_BOLD,
        )

        # 5. Draw HUD
        theme_name = WALL_THEMES[theme_idx][0]
        path_state = "ON" if show_path else "OFF"
        hud = (
            f" {cols}x{rows} | Path: {len(moves)} steps ({path_state}) | "
            f"Theme: {theme_name} | "
            "[p]ath  [a]nimate  [c]olor  [q]uit"
        )
        hud_y = oy + maze_h + 1
        hud_x = max(0, (max_w - len(hud)) // 2)
        stdscr.addstr(
            hud_y,
            hud_x,
            hud[: max_w - hud_x - 1],
            curses.color_pair(6) | curses.A_DIM,
        )

        stdscr.refresh()

        if animating:
            stdscr.timeout(45)
            key = stdscr.getch()
            if key == -1:
                visible_steps += 1
                if visible_steps >= len(path_coords):
                    visible_steps = len(path_coords)
                    animating = False
                    stdscr.timeout(-1)
                continue
        else:
            stdscr.timeout(-1)
            key = stdscr.getch()

        if key in (ord("q"), ord("Q"), 27):
            break
        if key in (ord("p"), ord("P")):
            animating = False
            show_path = not show_path
            visible_steps = len(path_coords)
        elif key in (ord("a"), ord("A")):
            show_path = True
            animating = True
            visible_steps = 1
        elif key in (ord("c"), ord("C")):
            theme_idx = (theme_idx + 1) % len(WALL_THEMES)
            curses.init_pair(1, WALL_THEMES[theme_idx][1], -1)


if __name__ == "__main__":
    curses.wrapper(draw_maze, maze, entry, exit_pos, path)