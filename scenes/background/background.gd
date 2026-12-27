# scenes/background.gd
extends Node2D

@export var star_count := 500
@export var area_size := Vector2(4000, 4000)
@export var seed_value := 12345

func _ready() -> void:
	queue_redraw()

func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	
	# Grote heldere sterren (1/5 van totaal)
	var big_count := star_count / 5
	for i in big_count:
		var pos := _random_pos(rng)
		var radius := rng.randf_range(1.5, 2.5)
		var alpha := rng.randf_range(0.7, 1.0)
		draw_circle(pos, radius, Color(1, 1, 1, alpha))
	
	# Kleine zwakke sterren (4/5 van totaal)
	for i in star_count - big_count:
		var pos := _random_pos(rng)
		var radius := rng.randf_range(0.5, 1.2)
		var alpha := rng.randf_range(0.3, 0.8)
		draw_circle(pos, radius, Color(0.85, 0.85, 1.0, alpha))

func _random_pos(rng: RandomNumberGenerator) -> Vector2:
	return Vector2(
		rng.randf_range(-area_size.x / 2.0, area_size.x / 2.0),
		rng.randf_range(-area_size.y / 2.0, area_size.y / 2.0)
	)
