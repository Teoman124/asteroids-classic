# data/gamestate.gd
extends Node

enum Difficulty { EASY, NORMAL, HARD }

var current_difficulty: int = Difficulty.NORMAL
var score: int = 0
var hp: int = 3
var max_hp: int = 3

# highscore per moeilijkheid
var highscore := {
	Difficulty.EASY: 0,
	Difficulty.NORMAL: 0,
	Difficulty.HARD: 0,
}

func start_new_game(difficulty: int) -> void:
	current_difficulty = difficulty
	score = 0
	hp = max_hp

func add_score(points: int) -> void:
	score += points
	if score > highscore[current_difficulty]:
		highscore[current_difficulty] = score

func take_damage(amount: int = 1) -> void:
	hp = max(hp - amount, 0)

func heal(amount: int = 1) -> void:
	hp = min(hp + amount, max_hp)
