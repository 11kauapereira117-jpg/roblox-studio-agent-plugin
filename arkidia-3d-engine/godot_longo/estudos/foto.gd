extends Node
# Fotografa um cenario sem personagens. Uso: -- nome arquivo.png px py pz ax ay az fov
func _ready() -> void:
	var a = OS.get_cmdline_user_args(); var m = load("res://mundo.gd").new(); add_child(m); m.montar(a[0]); var f := Array(a).slice(2).map(func(x): return float(x)); m.mirar(Vector3(f[0], f[1], f[2]), Vector3(f[3], f[4], f[5]), f[6])
	if a.size() > 9: m.porta_.rotation.y = -float(a[9])
	for i in 4: await get_tree().process_frame
	var t := Time.get_ticks_msec(); await get_tree().process_frame; await RenderingServer.frame_post_draw; print("quadro ms ", Time.get_ticks_msec() - t)
	var im := get_viewport().get_texture().get_image(); im.resize(960, 540, Image.INTERPOLATE_LANCZOS); im.save_png(a[1]); get_tree().quit()
