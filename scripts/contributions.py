"""Read the public contribution calendar and draw it as a landscape.

One block is one active day, one column is one week. Nothing is invented: the
blocks come from GitHub's own calendar, the one already visible on the profile.
"""
CALENDAR = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { contributionLevel } } } } } }"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

STEP, BLOCK, LEFT, GROUND = 15, 12, 24, 176
HEIGHT = 200
LOOP_SECONDS = 48
COLORS = {1: "#7A639A", 2: "#B08AB8", 3: "#F18745", 4: "#FFB84D"}
STARS = [(40, 22), (118, 48), (196, 16), (262, 60), (341, 28), (420, 14), (505, 44), (583, 20), (660, 52), (742, 18), (801, 40)]

# The walking character. One letter is one pixel, drawn at PIXEL size.
PIXEL = 2
SPRITE_COLORS = {"h": "#2A1510", "H": "#6B3618", "g": "#FFB84D", "s": "#F18745", "S": "#C4622F", "b": "#4A2412",
                 "e": "#160A0C", "j": "#0E080E", "J": "#40324A", "r": "#F18745", "t": "#3A3152", "k": "#0E080E"}
BODY = """
....hhhhhh....
...gHhhhhhh...
..gHhHhhhhh...
..gHhhhssss...
..gHhhsssss...
..gHhhssses...
..gHSssssssS..
...gSbssbbb...
...gSbbbbSb...
....Sbbbbb....
....Sjjjj.....
...rjjjjjj....
..rjJjjjjjj...
..rjJjjjjjj...
..rjJjjjjjj...
..rjJjjjjjj...
..rjjSsjjjj...
...jjjjjjj....
""".split()
LEGS_APART = """
...tttttt.....
..ttt..ttt....
..tt....ttt...
.ttt.....tt...
.kk......kkk..
kkk...........
""".split()
LEGS_TOGETHER = """
...tttttt.....
....tttt......
....tttt......
....tttt......
....tttt......
....kkkk......
""".split()


def read_calendar(answer):
    """Turn the GraphQL answer into {"total": int, "weeks": [[level per day], ...]}."""
    calendar = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[LEVELS[day["contributionLevel"]] for day in week["contributionDays"]] for week in calendar["weeks"]]
    if not weeks or any(len(week) > 7 for week in weeks):
        raise ValueError("unexpected contribution calendar")
    return {"total": int(calendar["totalContributions"]), "weeks": weeks}


def pixels(rows, top):
    """Draw sprite rows as rectangles, one for each run of the same color."""
    shapes = []
    for y, row in enumerate(rows, start=top):
        x = 0
        while x < len(row):
            width = 1
            while x + width < len(row) and row[x + width] == row[x]:
                width += 1
            if row[x] != ".":
                shapes.append(f'<rect x="{x * PIXEL}" y="{y * PIXEL}" width="{width * PIXEL}" height="{PIXEL}" '
                              f'fill="{SPRITE_COLORS[row[x]]}"/>')
            x += width
    return "".join(shapes)


def render_svg(calendar):
    weeks = calendar["weeks"]
    width = 2 * LEFT + len(weeks) * STEP - (STEP - BLOCK)
    heights = [sum(level > 0 for level in week) for week in weeks]
    sprite_width, sprite_height = len(BODY[0]) * PIXEL, (len(BODY) + len(LEGS_APART)) * PIXEL

    blocks = []
    for index, week in enumerate(weeks):
        x = LEFT + index * STEP
        blocks.append(f'<rect x="{x}" y="{GROUND}" width="{BLOCK}" height="3" fill="#5A4E80"/>')
        for floor, level in enumerate(level for level in week if level):
            y = GROUND - (floor + 1) * STEP + (STEP - BLOCK)
            blocks.append(f'<rect x="{x}" y="{y}" width="{BLOCK}" height="{BLOCK}" rx="1" fill="{COLORS[level]}"/>')

    def position(index):
        """Stand on the higher of the two columns under the feet."""
        under = [heights[i] for i in (index, index + 1) if 0 <= i < len(weeks)]
        return LEFT + index * STEP, GROUND - max(under, default=0) * STEP - sprite_height

    # Walk in from the left, leave on the right: the loop has no visible cut.
    stops = [(-sprite_width, position(-1)[1])]
    stops += [position(index) for index in range(len(weeks))]
    stops.append((width, GROUND - sprite_height))
    path = "".join(f"{100 * i / (len(stops) - 1):.2f}%{{transform:translate({x}px,{y}px)}}" for i, (x, y) in enumerate(stops))
    rest_x, rest_y = position(max((i for i, height in enumerate(heights) if height), default=0))
    rest_x = min(rest_x, width - sprite_width)

    stars = "".join(f'<rect x="{x}" y="{y}" width="2" height="2" fill="#FFE3A1" opacity=".6"/>' for x, y in STARS if x < width)
    active = sum(heights)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {HEIGHT}" role="img" aria-labelledby="title">
<title id="title">Pixel art character walking over {active} blocks, one for each active day of the last year</title>
<style>
.walk{{animation:walk {LOOP_SECONDS}s linear infinite}}
.a,.b{{animation:step .6s step-end infinite}}
.a{{opacity:0}}
.b{{animation-delay:-.3s}}
@keyframes walk{{{path}}}
@keyframes step{{0%{{opacity:1}}50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.walk,.a,.b{{animation:none}}}}
</style>
<rect width="{width}" height="{HEIGHT}" rx="8" fill="#332B50"/>
{stars}
{"".join(blocks)}
<g class="walk" transform="translate({rest_x},{rest_y})" shape-rendering="crispEdges">{pixels(BODY, 0)}<g class="a">{pixels(LEGS_APART, len(BODY))}</g><g class="b">{pixels(LEGS_TOGETHER, len(BODY))}</g></g>
</svg>
"""


def render_section(calendar):
    """Empty until there is real activity to show."""
    if not calendar or not calendar["total"]:
        return ""
    active = sum(level > 0 for week in calendar["weeks"] for level in week)
    total = f"{calendar['total']:,}"
    return "\n".join([
        "## Contributions", "",
        f'<img src="assets/contributions.svg" width="100%" alt="{total} contributions over {active} active days in the last year, drawn as a landscape crossed by a pixel art character.">',
        "",
        f"{total} contributions over {active} active days in the last year. One block is one active day, one column is one week, "
        "and gold marks the busiest days. Redrawn weekly from my public GitHub calendar.",
    ])
