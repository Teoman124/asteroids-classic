# border_visual.gd — hang dit als kind in je game scene
extends Node2D

@export var color: Color = Color(1, 1, 1, 0.35)
@export var width: float = 2.0

func _draw() -> void:
	var rect := get_viewport_rect()
	var p := rect.position
	var e := rect.end
	draw_line(p, Vector2(e.x, p.y), color, width)
	draw_line(Vector2(e.x, p.y), e, color, width)
	draw_line(e, Vector2(p.x, e.y), color, width)
	draw_line(Vector2(p.x, e.y), p, color, width)

func _ready() -> void:
	get_viewport().size_changed.connect(queue_redraw)
