import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk

# ==========================================================
# PAINT APPLICATION
# Requirements: brush 1-100, undo, filled shapes, triangle,
# clear confirmation, six quick colors, open and save images.
# ==========================================================

# Peach color palette from the provided activity
PEACH_BG = "#FFE8D6"
PEACH_PANEL = "#FFD7BA"
PEACH_BUTTON = "#FFBE98"
PEACH_HOVER = "#FFA877"
TEXT_COLOR = "#5C3D2E"
WHITE = "#FFFFFF"
FONT_MAIN = ("Arial", 10, "bold")
FONT_TITLE = ("Arial", 18, "bold")

CANVAS_WIDTH = 900
CANVAS_HEIGHT = 550
MAX_UNDO = 50

root = tk.Tk()
root.title("My Paint Application")
root.geometry("1040x790")
root.minsize(980, 740)
root.configure(bg=PEACH_BG)

# -------------------- DRAWING DATA --------------------

image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), WHITE)
draw = ImageDraw.Draw(image)
canvas_image = None

current_color = "black"
brush_size = 5
tool = "brush"
start_x = start_y = None
last_x = last_y = None
preview_shape = None
undo_stack = []
is_filled = False

# -------------------- MAIN LAYOUT --------------------

title_label = tk.Label(
    root,
    text="My Paint Application",
    bg=PEACH_BG,
    fg=TEXT_COLOR,
    font=FONT_TITLE
)
title_label.pack(pady=(12, 4))

subtitle_label = tk.Label(
    root,
    text="Create your own drawing!",
    bg=PEACH_BG,
    fg=TEXT_COLOR,
    font=("Arial", 10)
)
subtitle_label.pack(pady=(0, 8))

canvas_frame = tk.Frame(root, bg=PEACH_BUTTON, padx=4, pady=4)
canvas_frame.pack(padx=18, pady=8)

canvas = tk.Canvas(
    canvas_frame,
    width=CANVAS_WIDTH,
    height=CANVAS_HEIGHT,
    bg=WHITE,
    cursor="cross",
    highlightthickness=0
)
canvas.pack()

# -------------------- HELPER FUNCTIONS --------------------

def save_undo_state():
    """Store the current image before a new drawing action."""
    undo_stack.append(image.copy())
    if len(undo_stack) > MAX_UNDO:
        undo_stack.pop(0)
    update_undo_button()


def update_undo_button():
    """Enable Undo only when there is an action to undo."""
    undo_button.config(state="normal" if undo_stack else "disabled")


def refresh_canvas():
    """Display the Pillow image on the Tkinter canvas."""
    global canvas_image
    canvas.delete("all")
    canvas_image = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=canvas_image)


def set_tool(selected_tool):
    """Change the active drawing tool."""
    global tool, preview_shape
    tool = selected_tool
    preview_shape = None
    tool_status.config(text=f"Active Tool: {selected_tool.title()}")
    for name, button in tool_buttons.items():
        button.config(relief="sunken" if name == selected_tool else "raised")


def set_color(color):
    """Immediately change the current drawing color."""
    global current_color, tool
    current_color = color
    color_button.config(bg=color, activebackground=color)
    set_tool("brush")
    color_status.config(text=f"Current Color: {color.upper()}")


def choose_color():
    """Open the color chooser."""
    selected = colorchooser.askcolor(
        color=current_color,
        title="Choose a drawing color"
    )
    if selected and selected[1]:
        set_color(selected[1])


def change_brush_size(value):
    """Update brush thickness from the slider."""
    global brush_size
    brush_size = int(float(value))
    brush_size_status.config(text=f"{brush_size} px")


def toggle_fill():
    """Update whether rectangles and ovals are filled."""
    global is_filled
    is_filled = fill_var.get()


def undo():
    """Restore the image from before the most recent drawing action."""
    global image, draw, preview_shape
    if undo_stack:
        image = undo_stack.pop()
        draw = ImageDraw.Draw(image)
        preview_shape = None
        refresh_canvas()
        update_undo_button()
        tool_status.config(text="Last action undone")


def clear_canvas():
    """Ask for confirmation before clearing the drawing."""
    global image, draw, preview_shape
    answer = messagebox.askyesno(
        "Clear Canvas",
        "Are you sure you want to clear the entire canvas?\n\n"
        "Choose Yes to clear or No to keep your drawing."
    )
    if answer:
        save_undo_state()
        image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), WHITE)
        draw = ImageDraw.Draw(image)
        preview_shape = None
        refresh_canvas()
        tool_status.config(text="Canvas cleared (you can Undo)")
    else:
        tool_status.config(text="Clear cancelled")


# -------------------- COLOR AND DRAWING HELPERS --------------------

def draw_brush_point(x, y, color):
    """Draw a round point so even a single click makes a mark."""
    radius = max(1, brush_size // 2)
    draw.ellipse(
        (x - radius, y - radius, x + radius, y + radius),
        fill=color
    )


def get_triangle_points(x1, y1, x2, y2):
    """Return the three points of a triangle inside the drag rectangle."""
    top_x = (x1 + x2) / 2
    return [
        (top_x, y1),
        (x1, y2),
        (x2, y2)
    ]


def draw_selected_shape(x1, y1, x2, y2):
    """Draw the selected shape into the Pillow image."""
    if tool == "line":
        draw.line(
            (x1, y1, x2, y2),
            fill=current_color,
            width=brush_size
        )

    elif tool == "rectangle":
        draw.rectangle(
            (x1, y1, x2, y2),
            outline=current_color,
            fill=current_color if is_filled else None,
            width=brush_size
        )

    elif tool == "oval":
        draw.ellipse(
            (x1, y1, x2, y2),
            outline=current_color,
            fill=current_color if is_filled else None,
            width=brush_size
        )

    elif tool == "triangle":
        points = get_triangle_points(x1, y1, x2, y2)
        draw.polygon(
            points,
            outline=current_color,
            fill=current_color if is_filled else None
        )
        # Draw the outline explicitly so brush size is respected.
        if not is_filled:
            draw.line(points + [points[0]], fill=current_color, width=brush_size)


# -------------------- MOUSE EVENTS --------------------

def start_drawing(event):
    """Prepare a new stroke or shape when the mouse is pressed."""
    global last_x, last_y, start_x, start_y, preview_shape

    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    preview_shape = None

    if tool in ("brush", "eraser"):
        save_undo_state()
        stroke_color = WHITE if tool == "eraser" else current_color
        draw_brush_point(event.x, event.y, stroke_color)
        refresh_canvas()
    else:
        save_undo_state()


def preview_shape_drawing(event):
    """Show a temporary preview while dragging a shape tool."""
    global preview_shape

    if preview_shape is not None:
        canvas.delete(preview_shape)

    x1, y1 = start_x, start_y
    x2, y2 = event.x, event.y
    outline = current_color
    width = brush_size
    fill_color = current_color if is_filled and tool in ("rectangle", "oval", "triangle") else ""

    if tool == "line":
        preview_shape = canvas.create_line(
            x1, y1, x2, y2,
            fill=outline,
            width=width
        )
    elif tool == "rectangle":
        preview_shape = canvas.create_rectangle(
            x1, y1, x2, y2,
            outline=outline,
            fill=fill_color,
            width=width
        )
    elif tool == "oval":
        preview_shape = canvas.create_oval(
            x1, y1, x2, y2,
            outline=outline,
            fill=fill_color,
            width=width
        )
    elif tool == "triangle":
        points = get_triangle_points(x1, y1, x2, y2)
        flat_points = [coordinate for point in points for coordinate in point]
        preview_shape = canvas.create_polygon(
            *flat_points,
            outline=outline,
            fill=fill_color,
            width=width
        )


def draw_motion(event):
    """Draw freehand marks or update the shape preview."""
    global last_x, last_y

    if tool in ("brush", "eraser"):
        stroke_color = WHITE if tool == "eraser" else current_color
        draw.line(
            (last_x, last_y, event.x, event.y),
            fill=stroke_color,
            width=brush_size
        )
        draw_brush_point(event.x, event.y, stroke_color)
        last_x, last_y = event.x, event.y
        refresh_canvas()
    else:
        preview_shape_drawing(event)


def finish_drawing(event):
    """Commit a shape to the saved image when the mouse is released."""
    global preview_shape

    if tool in ("line", "rectangle", "oval", "triangle"):
        if preview_shape is not None:
            canvas.delete(preview_shape)
        draw_selected_shape(start_x, start_y, event.x, event.y)
        preview_shape = None
        refresh_canvas()


# -------------------- OPEN AND SAVE IMAGE --------------------

def open_image():
    """Open an image and fit it to the canvas dimensions."""
    global image, draw, preview_shape

    file_path = filedialog.askopenfilename(
        title="Open an image",
        filetypes=[
            ("Image files", "*.png *.jpg *.jpeg *.bmp"),
            ("All files", "*.*")
        ]
    )

    if not file_path:
        return

    try:
        opened_image = Image.open(file_path).convert("RGB")
        opened_image = opened_image.resize(
            (CANVAS_WIDTH, CANVAS_HEIGHT),
            Image.Resampling.LANCZOS
        )
        save_undo_state()
        image = opened_image
        draw = ImageDraw.Draw(image)
        preview_shape = None
        refresh_canvas()
        tool_status.config(text="Image opened")
    except Exception as error:
        messagebox.showerror("Open Error", f"Could not open image:\n{error}")


def save_image():
    """Save the current canvas image."""
    file_path = filedialog.asksaveasfilename(
        title="Save your drawing",
        defaultextension=".png",
        filetypes=[
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg"),
            ("Bitmap Image", "*.bmp")
        ]
    )

    if not file_path:
        return

    try:
        # The Pillow image uses the same dimensions and drawing data as the canvas.
        image.save(file_path)
        messagebox.showinfo(
            "Saved",
            f"Your drawing has been saved successfully!\n\n"
            f"Size: {CANVAS_WIDTH} x {CANVAS_HEIGHT}"
        )
    except Exception as error:
        messagebox.showerror("Save Error", f"Could not save image:\n{error}")


# -------------------- BUTTON DESIGN --------------------

def make_button(parent, text, command, **kwargs):
    """Create a consistently styled application button."""
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=kwargs.get("bg", PEACH_BUTTON),
        fg=kwargs.get("fg", TEXT_COLOR),
        activebackground=kwargs.get("activebackground", PEACH_HOVER),
        activeforeground=TEXT_COLOR,
        font=FONT_MAIN,
        relief=kwargs.get("relief", "raised"),
        bd=1,
        padx=9,
        pady=5,
        cursor="hand2",
        state=kwargs.get("state", "normal"),
        disabledforeground="#9B806F"
    )


# -------------------- TOOLBAR: QUICK COLORS --------------------

quick_color_frame = tk.Frame(root, bg=PEACH_PANEL, padx=8, pady=7)
quick_color_frame.pack(fill="x", padx=18, pady=(5, 3))

tk.Label(
    quick_color_frame,
    text="Quick Colors:",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN
).pack(side="left", padx=(3, 8))

quick_colors = [
    ("Black", "#000000"),
    ("Red", "#FF0000"),
    ("Blue", "#0000FF"),
    ("Green", "#008000"),
    ("Yellow", "#FFFF00"),
    ("Purple", "#800080")
]

for color_name, color_value in quick_colors:
    color_swatch = tk.Button(
        quick_color_frame,
        text=color_name,
        command=lambda c=color_value: set_color(c),
        bg=color_value,
        fg="white" if color_name != "Yellow" else "black",
        activebackground=color_value,
        activeforeground="white" if color_name != "Yellow" else "black",
        font=("Arial", 9, "bold"),
        relief="raised",
        bd=1,
        padx=9,
        pady=5,
        cursor="hand2"
    )
    color_swatch.pack(side="left", padx=3)

color_button = make_button(
    quick_color_frame,
    "Choose Color",
    choose_color
)
color_button.pack(side="left", padx=(10, 4))

# -------------------- TOOLBAR: DRAWING TOOLS --------------------

tools_frame = tk.Frame(root, bg=PEACH_PANEL, padx=8, pady=7)
tools_frame.pack(fill="x", padx=18, pady=3)

tk.Label(
    tools_frame,
    text="Tools:",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN
).pack(side="left", padx=(3, 8))

tool_buttons = {}
tool_definitions = [
    ("brush", "Brush"),
    ("eraser", "Eraser"),
    ("line", "Line"),
    ("rectangle", "Rectangle"),
    ("oval", "Oval"),
    ("triangle", "Triangle")
]

for tool_name, label in tool_definitions:
    button = make_button(
        tools_frame,
        label,
        lambda selected=tool_name: set_tool(selected)
    )
    button.pack(side="left", padx=3)
    tool_buttons[tool_name] = button

fill_var = tk.BooleanVar(value=False)
fill_checkbox = tk.Checkbutton(
    tools_frame,
    text="Fill Shapes",
    variable=fill_var,
    command=toggle_fill,
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    activebackground=PEACH_PANEL,
    activeforeground=TEXT_COLOR,
    selectcolor=PEACH_BUTTON,
    font=FONT_MAIN,
    cursor="hand2"
)
fill_checkbox.pack(side="left", padx=(12, 3))

# -------------------- TOOLBAR: BRUSH SIZE AND ACTIONS --------------------

controls_frame = tk.Frame(root, bg=PEACH_PANEL, padx=8, pady=7)
controls_frame.pack(fill="x", padx=18, pady=3)

tk.Label(
    controls_frame,
    text="Brush Size:",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN
).pack(side="left", padx=(3, 5))

size_slider = tk.Scale(
    controls_frame,
    from_=1,
    to=100,
    orient="horizontal",
    command=change_brush_size,
    length=220,
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    troughcolor=PEACH_BUTTON,
    highlightthickness=0,
    activebackground=PEACH_HOVER,
    showvalue=True
)
size_slider.set(5)
size_slider.pack(side="left", padx=3)

brush_size_status = tk.Label(
    controls_frame,
    text="5 px",
    bg=PEACH_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN,
    width=6
)
brush_size_status.pack(side="left", padx=(0, 10))

undo_button = make_button(
    controls_frame,
    "Undo",
    undo,
    state="disabled"
)
undo_button.pack(side="left", padx=3)

make_button(
    controls_frame,
    "Clear",
    clear_canvas
).pack(side="left", padx=3)

make_button(
    controls_frame,
    "Open",
    open_image
).pack(side="left", padx=3)

make_button(
    controls_frame,
    "Save",
    save_image
).pack(side="left", padx=3)

# -------------------- STATUS BAR --------------------

status_frame = tk.Frame(root, bg=PEACH_BG)
status_frame.pack(fill="x", padx=22, pady=(5, 10))

tool_status = tk.Label(
    status_frame,
    text="Active Tool: Brush",
    bg=PEACH_BG,
    fg=TEXT_COLOR,
    font=("Arial", 9, "bold")
)
tool_status.pack(side="left")

color_status = tk.Label(
    status_frame,
    text="Current Color: BLACK",
    bg=PEACH_BG,
    fg=TEXT_COLOR,
    font=("Arial", 9, "bold")
)
color_status.pack(side="right")

# -------------------- CONNECT MOUSE EVENTS --------------------

canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)

# Show the blank white canvas and start the application.
refresh_canvas()
root.mainloop()
