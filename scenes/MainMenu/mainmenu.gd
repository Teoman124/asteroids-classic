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

func _on_easy_button_pressed() -> void:
	_start_game(GameState.Difficulty.EASY)

func _on_normal_button_pressed() -> void:
	_start_game(GameState.Difficulty.NORMAL)

func _on_hard_button_pressed() -> void:
	_start_game(GameState.Difficulty.HARD)

func _on_back_button_pressed() -> void:
	$StartPanel.visible = true
	$DifficultyPanel.visible = false

func _start_game(difficulty: int) -> void:
	GameState.start_new_game(difficulty)
	SceneManager.change_scene(SceneManager.GAME)
