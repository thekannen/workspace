extends Node

const SIDE = "/root/Editor/VBoxContainer/HBoxContainer/Contextual_Panel"
var _file = ""
var _width = 0.0


func _cartouche_init(info):
	_file = info["data_dir"] + "/width.json"
	var f = File.new()
	if f.open(_file, File.READ) == OK:
		var saved = parse_json(f.get_as_text())
		if typeof(saved) == TYPE_REAL:
			_width = saved


func _process(delta):
	if not has_node(SIDE):
		return
	var side = get_node(SIDE)
	# Wonderdraft rebuilds its editor when a map opens, and the grip goes with it.
	if not side.get_parent().has_node("Workspace_Grip"):
		_add_grip(side)
	side.get_parent().get_node("Workspace_Grip").visible = side.visible
	side.rect_min_size.x = _width

	# Fill the extra room with more symbols. Each one is about 72 pixels wide.
	var symbols = side.sprite_panel.container
	var columns = max(3, int((_width - 45) / 72))
	if symbols.columns != columns:
		symbols.columns = columns


func _add_grip(side):
	var grip = ColorRect.new()
	grip.name = "Workspace_Grip"
	grip.color = Color(1, 1, 1, 0.15)
	grip.rect_min_size.x = 10
	grip.mouse_default_cursor_shape = Control.CURSOR_HSIZE
	grip.connect("gui_input", self, "_on_grip_input", [side])
	side.get_parent().add_child(grip)
	side.get_parent().move_child(grip, side.get_index())


func _on_grip_input(event, side):
	if event is InputEventMouseMotion and event.button_mask & BUTTON_MASK_LEFT:
		var right_edge = side.rect_global_position.x + side.rect_size.x
		_width = clamp(right_edge - event.global_position.x, 0, 800)
	elif event is InputEventMouseButton and not event.pressed:
		var f = File.new()
		if f.open(_file, File.WRITE) == OK:
			f.store_string(to_json(_width))
