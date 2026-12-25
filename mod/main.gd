extends Node
# A small mod with a settings panel. Lines that start with # are notes for
# people; Wonderdraft skips them. Keep the tabs at the start of the lines.

var _panel = null
var _greeting = null


# Cartouche calls this once, each time Wonderdraft starts.
func _cartouche_init(info):
	# The panel: a name for the code, the title people see, and no icon of its
	# own (null), so it uses the icon in mod.json.
	_panel = Cartouche.CreateModTool(self, "main", "My Mod", null)
	if _panel == null:
		return

	# Its controls, from top to bottom. "who" and "loud" are ids: Cartouche
	# remembers the value of each control that has one.
	_panel.CreateNote("Type a name and press the button.")
	_panel.CreateLineEdit("who", "", "Your name")
	_panel.CreateCheckButton("Say it loudly", "loud", false)
	var button = _panel.CreateButton("Say hello", null)
	button.connect("pressed", self, "_on_say_hello")
	_greeting = _panel.CreateLabel("")


# Runs when the button is pressed.
func _on_say_hello():
	# Get gives null until the user has changed that control.
	var who = _panel.Get("who")
	if who == null or who == "":
		who = "map"
	var text = "Hello, " + who + "!"
	if _panel.Get("loud"):
		text = text.to_upper()
	_greeting.text = text
