# scenes/main_menu.gd
extends Control

func _ready() -> void:
	$StartPanel.visible = true
	$DifficultyPanel.visible = false

func _on_start_button_pressed() -> void:
	$StartPanel.visible = false
	$DifficultyPanel.visible = true

func _on_exit_button_pressed() -> void:
	get_tree().quit()
