# data/scenemanager.gd
extends Node

const MAIN_MENU := "res://scenes/MainMenu/MainMenu.tscn"
const GAME := "res://scenes/game/Game.tscn"

var _fade_rect: ColorRect
var _is_transitioning := false

func _ready() -> void:
	# Fade-laag bovenop alles
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)

	_fade_rect = ColorRect.new()
	_fade_rect.color = Color(0, 0, 0, 0)
	_fade_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_fade_rect)

func change_scene(path: String, fade_time := 0.35) -> void:
	if _is_transitioning:
		return
	_is_transitioning = true

	# Fade out
	var tween_out := create_tween()
	tween_out.tween_property(_fade_rect, "color:a", 1.0, fade_time)
	await tween_out.finished

	# Scene wisselen
	get_tree().change_scene_to_file(path)
	await get_tree().process_frame

	# Fade in
	var tween_in := create_tween()
	tween_in.tween_property(_fade_rect, "color:a", 0.0, fade_time)
	await tween_in.finished

	_is_transitioning = false
