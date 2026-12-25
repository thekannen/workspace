extends Node

var _size = null


func _cartouche_init(info):
	var panel = Cartouche.CreateModTool(self, "main", "Undo demo", null)
	if panel == null:
		return
	panel.CreateNote("Symbol size")
	_size = panel.CreateSlider("size", 0.3, 0.1, 1.0, 0.05, false)
	panel.CreateButton("Place it in the middle", null).connect("pressed", self, "_on_place")


func _on_place():
	var g = get_node("/root/global")
	if g.canvas == null:
		return
	var brush = g.canvas.paint_sprite
	if brush.sprite_set == null or brush.sprite_set.empty():
		print("undo-demo: pick a symbol first")
		return

	# One symbol, in the same shape as a saved map.
	var node = brush.load_sprite({
		"texture": brush.sprite_set[brush.sprite_set_id].resource_path,
		"position": Vector2(g.map_width, g.map_height) / 2,
		"scale": Vector2(1, 1) * _size.value, "rotation": 0.0,
		"offset": brush.offset, "radius": brush.radius,
		"type": brush.type, "z_index": 0, "mirror": false, "sample": null,
		"custom_colors": brush.custom_colors if brush.custom_color_mode else null,
		"custom_color_mode": brush.custom_color_mode,
	})
	if node == null:
		return

	# One step in Wonderdraft's own undo history.
	var serialized = get_node("/root/common").serialize_sprites([node])
	g.canvas.history.record_sprites(brush, serialized, false)
	if not g.is_modified:
		g.set_modified()
