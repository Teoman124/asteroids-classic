class_name Asteroide
extends CharacterBody2D

enum Size { SMALL = 0, MEDIUM = 1, LARGE = 2 }
enum Preset { LARGE_SLOW, LARGE_FAST, SMALL_FAST, SMALL_SLOW }

# Jouw tabel: speed = px/s, spin_time = seconden per rotatie,
# cross_time = richttijd over het scherm (voor de spawner/documentatie).
const PRESETS := {
	Preset.LARGE_SLOW: {
		"size_level": Size.LARGE,
		"speed": 200.0,
		"spin_time": 1.0,
		"cross_time": 5.0,
	},
	Preset.LARGE_FAST: {
		"size_level": Size.LARGE,
		"speed": 600.0,
		"spin_time": 1.2,
		"cross_time": 1.3,
	},
	Preset.SMALL_FAST: {
		"size_level": Size.SMALL,
		"speed": 800.0,
		"spin_time": 0.8,
		"cross_time": 1.0,
	},
	Preset.SMALL_SLOW: {
		"size_level": Size.SMALL,
		"speed": 150.0,
		"spin_time": 0.5,
		"cross_time": 5.0,
	},
}

@export_group("Beweging")
@export var speed := 200.0
@export var spin_time := 1.0
@export var direction := Vector2.ZERO

@export_group("Grootte")
@export_range(0, 2, 1) var size_level: int = Size.LARGE
@export var radius := 0.0  # 0 = automatisch op basis van size_level
@export var color := Color(0.78, 0.78, 0.78)

@export_group("Splitsen")
@export var split_scene: PackedScene

var _angular_speed := 0.0
var _dead := false


func _ready() -> void:
	collision_layer = 2
	collision_mask = 0

	if direction == Vector2.ZERO:
		direction = Vector2.RIGHT.rotated(randf_range(0.0, TAU))
	direction = direction.normalized()

	rotation = randf_range(0.0, TAU)
	_angular_speed = (TAU / max(spin_time, 0.05)) * (1.0 if randf() < 0.5 else -1.0)

	_build_visual()
	_build_collision()


func _physics_process(delta: float) -> void:
	global_position += direction * speed * delta
	rotation += _angular_speed * delta
	global_position = Border.wrap(global_position, _get_radius(), get_viewport_rect().size)


func apply_preset(preset: Preset) -> void:
	var data: Dictionary = PRESETS[preset]
	size_level = data["size_level"]
	speed = data["speed"]
	spin_time = data["spin_time"]


static func get_preset_data(preset: Preset) -> Dictionary:
	return PRESETS[preset]


func take_hit() -> void:
	if _dead:
		return
	_dead = true

	GameState.add_score(_score_value())
	_split()
	queue_free()


func _split() -> void:
	if size_level <= Size.SMALL:
		return

	var scene := _get_split_scene()
	if scene == null:
		return

	var child_size := size_level - 1

	for i in 2:
		var child := scene.instantiate() as Asteroide
		if child == null:
			continue

		child.size_level = child_size
		child.speed = speed * 1.25
		child.spin_time = max(spin_time * 0.8, 0.25)
		child.direction = direction.rotated(randf_range(-PI / 3.0, PI / 3.0))

		var parent := get_parent()
		if parent == null:
			parent = get_tree().current_scene
		parent.add_child(child)
		child.global_position = global_position


func _get_split_scene() -> PackedScene:
	if split_scene != null:
		return split_scene

	var path := get_scene_file_path()
	if path.is_empty():
		return null
	return load(path) as PackedScene


func _get_radius() -> float:
	if radius > 0.0:
		return radius

	match size_level:
		Size.LARGE:
			return 48.0
		Size.MEDIUM:
			return 26.0
		_:
			return 12.0


func _score_value() -> int:
	match size_level:
		Size.LARGE:
			return 20
		Size.MEDIUM:
			return 50
		_:
			return 100


func _build_visual() -> void:
	if has_node("Polygon2D"):
		return

	var poly := Polygon2D.new()
	poly.name = "Polygon2D"
	poly.polygon = _make_rock_polygon()
	poly.color = color
	add_child(poly)


func _make_rock_polygon() -> PackedVector2Array:
	var points := PackedVector2Array()
	var r := _get_radius()
	var count := 12

	for i in count:
		var angle := TAU * float(i) / float(count)
		var jitter := randf_range(0.72, 1.08)
		points.append(Vector2(cos(angle), sin(angle)) * r * jitter)

	return points


func _build_collision() -> void:
	if has_node("CollisionShape2D"):
		return

	var shape := CircleShape2D.new()
	shape.radius = _get_radius() * 0.85

	var collision := CollisionShape2D.new()
	collision.name = "CollisionShape2D"
	collision.shape = shape
	add_child(collision)
