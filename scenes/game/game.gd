extends Node2D

const MEDIUM_FAST := preload("res://scenes/asteroide/AsteroidMediumFast.tscn")

func _ready() -> void:
	var a := MEDIUM_FAST.instantiate() as Asteroide
	add_child(a)
	a.global_position = Vector2(100, 270)
