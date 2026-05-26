import turtle
import math

# ----------------------------
# WINDOW SETUP
# ----------------------------
screen = turtle.Screen()
screen.title("Rotating Camera Racetrack")
screen.bgcolor("lightgray")
screen.setup(width=1200, height=900)

screen.tracer(0)

# ----------------------------
# TRACK SETUP
# ----------------------------
TRACK_WIDTH = 280
track = turtle.Turtle()
track.hideturtle()
track.speed(0)
track.width(TRACK_WIDTH)
track.color("dimgray")

S = 15



# ----------------------------
# STORE TRACK COMMANDS
# ----------------------------
track_path = []

def move_to(x, y, heading=None):
    track_path.append(("goto", x, y, heading))

def forward(dist):
    track_path.append(("forward", dist))

def circle(radius, extent):
    track_path.append(("circle", radius, extent))

# --- Build Track ---
move_to(55, -290, 90)

forward(150 * S)
circle(-60 * S, 70)
circle(125 * S, 40)
forward(90 * S)
circle(90 * S, 80)
forward(110 * S)
circle(35 * S, 160)
circle(-70 * S, 70)
forward(60 * S)
circle(-90 * S, 60)
circle(50 * S, 90)
forward(100 * S)
circle(110 * S, 85)
circle(-60 * S, 40)
forward(70 * S)
circle(32.3 * S, 146.79)
forward(5 * S)

# ----------------------------
# CAR
# ----------------------------
car = turtle.Turtle()

car.shape("triangle")
car.color("red")
car.shapesize(stretch_wid=1, stretch_len=2)

car.penup()

# Car stays centered
car.goto(0, 0)
car.setheading(90)

# ----------------------------
# SPEED DISPLAY
# ----------------------------
speed_text = turtle.Turtle()
speed_text.hideturtle()
speed_text.penup()
speed_text.color("black")

# ----------------------------
# WORLD POSITION
# ----------------------------
car_x = 55
car_y = -290

# Actual car direction
car_heading = 90

# Camera direction (smoothed)
camera_heading = 90

# ----------------------------
# PHYSICS
# ----------------------------
speed = 0

max_speed = 23
acceleration = 0.2
friction = 0.05
turn_speed = 4

keys = {
    "w": False,
    "a": False,
    "s": False,
    "d": False
}

# ----------------------------
# INPUT
# ----------------------------
def press_w():
    keys["w"] = True

def release_w():
    keys["w"] = False

def press_a():
    keys["a"] = True

def release_a():
    keys["a"] = False

def press_s():
    keys["s"] = True

def release_s():
    keys["s"] = False

def press_d():
    keys["d"] = True

def release_d():
    keys["d"] = False

# ----------------------------
# CAMERA TRANSFORM
# ----------------------------
def world_to_screen(x, y):

    global camera_heading

    # Translate relative to car
    dx = x - car_x
    dy = y - car_y

    # Rotate world opposite camera direction
    angle = math.radians(-camera_heading + 90)

    rotated_x = (
        dx * math.cos(angle)
        - dy * math.sin(angle)
    )

    rotated_y = (
        dx * math.sin(angle)
        + dy * math.cos(angle)
    )

    return rotated_x, rotated_y

# ----------------------------
# DRAW TRACK
# ----------------------------
# ----------------------------
# DRAW ONLY THE PATH
# ----------------------------
def draw_path(width, color):

    track.color(color)
    track.width(width)

    # Simulated turtle state
    sim_x = 0
    sim_y = 0
    sim_heading = 0

    for command in track_path:

        # --------------------
        # MOVE TO
        # --------------------
        if command[0] == "goto":

            _, x, y, heading = command

            sim_x = x
            sim_y = y

            if heading is not None:
                sim_heading = heading

            sx, sy = world_to_screen(sim_x, sim_y)

            track.penup()
            track.goto(sx, sy)
            track.setheading(sim_heading - car_heading + 90)
            track.pendown()

        # --------------------
        # FORWARD
        # --------------------
        elif command[0] == "forward":

            _, dist = command

            radians = math.radians(sim_heading)

            new_x = sim_x + math.cos(radians) * dist
            new_y = sim_y + math.sin(radians) * dist

            sx1, sy1 = world_to_screen(sim_x, sim_y)
            sx2, sy2 = world_to_screen(new_x, new_y)

            track.penup()
            track.goto(sx1, sy1)
            track.pendown()
            track.goto(sx2, sy2)

            sim_x = new_x
            sim_y = new_y

        # --------------------
        # CIRCLE
        # --------------------
        elif command[0] == "circle":

            _, radius, extent = command

            steps = max(8, int(abs(extent) / 4))

            step_angle = extent / steps

            step_length = (
                2 * math.pi * abs(radius)
            ) * (abs(step_angle) / 360)

            for _ in range(steps):

                if radius > 0:
                    sim_heading += step_angle
                else:
                    sim_heading -= step_angle

                radians = math.radians(sim_heading)

                new_x = sim_x + math.cos(radians) * step_length
                new_y = sim_y + math.sin(radians) * step_length

                sx1, sy1 = world_to_screen(sim_x, sim_y)
                sx2, sy2 = world_to_screen(new_x, new_y)

                track.penup()
                track.goto(sx1, sy1)
                track.pendown()
                track.goto(sx2, sy2)

                sim_x = new_x
                sim_y = new_y


# ----------------------------
# DRAW TRACK
# ----------------------------
def draw_track():

    track.clear()

    # ------------------------
    # OUTER BORDER
    # ------------------------
    draw_path(142, "white")

    # ------------------------
    # ROAD
    # ------------------------
    draw_path(130, "dimgray")

    # ------------------------
    # CENTER LINE
    # ------------------------
    draw_path(3, "yellow")

# ----------------------------
# UPDATE LOOP
# ----------------------------
def update():

    global speed
    global car_x, car_y
    global car_heading
    global camera_heading

    # ------------------------
    # ACCELERATION
    # ------------------------
    if keys["w"]:
        speed += (
                acceleration
                * (1 - abs(speed) / max_speed)
        )

    if keys["s"]:
        speed -= acceleration

    # Clamp
    if speed > max_speed:
        speed = max_speed

    if speed < -max_speed / 2:
        speed = -max_speed / 2

    # ------------------------
    # STEERING
    # ------------------------
    if speed != 0:

        steering = (
            turn_speed
            * (abs(speed) / max_speed)
        )

        if keys["a"]:
            car_heading += steering

        if keys["d"]:
            car_heading -= steering

    # ------------------------
    # FRICTION
    # ------------------------
    if speed > 0:
        speed -= friction
        if speed < 0:
            speed = 0

    elif speed < 0:
        speed += friction
        if speed > 0:
            speed = 0

    # ------------------------
    # MOVE CAR IN WORLD
    # ------------------------
    radians = math.radians(car_heading)

    car_x += math.cos(radians) * speed
    car_y += math.sin(radians) * speed

    # ------------------------
    # SMOOTH CAMERA ROTATION
    # ------------------------

    # Difference between target and camera angle
    difference = car_heading - camera_heading

    # Keep shortest rotation direction
    while difference > 180:
        difference -= 360

    while difference < -180:
        difference += 360

    # Smoothness factor
    camera_heading += difference * 0.08 
    # ------------------------
    # CAR VISUAL
    # ------------------------
    car.setheading(90)

    # ------------------------
    # DRAW
    # ------------------------
    draw_track()

    screen.update()
    # ------------------------
    # SPEED DISPLAY
    # ------------------------
    speed_text.clear()

    speed_text.goto(-560, 380)

    speed_text.write(
        f"Speed: {abs(speed):.1f}",
        font=("Arial", 20, "bold")
    )
    screen.ontimer(update, 16)

# ----------------------------
# KEYBINDS
# ----------------------------
screen.listen()

screen.onkeypress(press_w, "w")
screen.onkeyrelease(release_w, "w")

screen.onkeypress(press_a, "a")
screen.onkeyrelease(release_a, "a")

screen.onkeypress(press_s, "s")
screen.onkeyrelease(release_s, "s")

screen.onkeypress(press_d, "d")
screen.onkeyrelease(release_d, "d")

# ----------------------------
# START
# ----------------------------
draw_track()
update()

turtle.done()
