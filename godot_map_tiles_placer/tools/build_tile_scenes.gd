extends SceneTree
## Создаёт сцены-обёртки tiles/*.tscn для тайлов из tiles_manifest.json
## (обёртка = Node3D с tile_snap.gd + вложенный GLB) и прописывает поле "scene".
## Запуск: godot --headless --path . --script res://tools/build_tile_scenes.gd

const BASE_DIR := "res://addons/map_tiles_placer/"
const MANIFEST_PATH := BASE_DIR + "tiles_manifest.json"
const TILES_DIR := BASE_DIR + "tiles"


func _initialize() -> void:
	var f := FileAccess.open(MANIFEST_PATH, FileAccess.READ)
	if f == null:
		push_error("cannot read manifest")
		quit(1)
		return
	var manifest = JSON.parse_string(f.get_as_text())
	f.close()
	if not (manifest is Dictionary) or not manifest.has("tiles"):
		push_error("bad manifest")
		quit(1)
		return

	var dir := DirAccess.open("res://")
	if dir != null and not dir.dir_exists("addons/map_tiles_placer/tiles"):
		dir.make_dir("addons/map_tiles_placer/tiles")

	for tile in manifest["tiles"]:
		if not (tile is Dictionary):
			continue
		var glb_rel := str(tile.get("glb", ""))
		var base := glb_rel.get_file().get_basename()
		if base == "":
			continue
		var scene_override := str(tile.get("scene_override", ""))
		var scene_rel := "tiles/%s.tscn" % base
		var manifest_scene_rel := scene_override if scene_override != "" else scene_rel
		var root_name := str(tile.get("node_name", "MapTile"))
		var text := "[gd_scene load_steps=3 format=3]\n\n"
		text += "[ext_resource type=\"PackedScene\" path=\"%s%s\" id=\"1_glb\"]\n" % [BASE_DIR, glb_rel]
		text += "[ext_resource type=\"Script\" path=\"%stile_snap.gd\" id=\"2_snap\"]\n\n" % BASE_DIR
		text += "[node name=\"%s\" type=\"Node3D\"]\n" % root_name
		text += "script = ExtResource(\"2_snap\")\n\n"
		text += "[node name=\"Model\" parent=\".\" instance=ExtResource(\"1_glb\")]\n"
		var out_path := BASE_DIR + scene_rel
		var wf := FileAccess.open(out_path, FileAccess.WRITE)
		if wf == null:
			push_error("cannot write " + out_path)
			quit(1)
			return
		wf.store_string(text)
		wf.close()
		tile["scene"] = manifest_scene_rel
		print("wrote ", out_path)

	var mf := FileAccess.open(MANIFEST_PATH, FileAccess.WRITE)
	if mf == null:
		push_error("cannot write manifest")
		quit(1)
		return
	mf.store_string(JSON.stringify(manifest, "  ") + "\n")
	mf.close()
	print("manifest updated")
	quit(0)
