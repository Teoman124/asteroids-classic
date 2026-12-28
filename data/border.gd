class_name Border
extends RefCounted

# margin = halve breedte/hoogte van je sprite
static func wrap(pos: Vector2, margin: float, screen: Vector2) -> Vector2:
	if pos.x < -margin:
		pos.x = screen.x + margin
	elif pos.x > screen.x + margin:
		pos.x = -margin
	if pos.y < -margin:
		pos.y = screen.y + margin
	elif pos.y > screen.y + margin:
		pos.y = -margin
	return pos
