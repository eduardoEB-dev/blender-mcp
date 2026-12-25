"""Read source triangles in local analysis coordinates. No writes to Blender data."""
import pathlib
import bpy
import numpy as np

folder = pathlib.Path(__file__).parent
names = {
    "core": "_TMP_Head_V5SmoothEyes_UpperFace",
    "nose": "V5_PlushNose",
    "ear_l": "V5_PlushEarL",
    "ear_r": "V5_PlushEarR",
    "eye_l": "_TMP_V5_EyeL_SmoothJoin",
    "eye_r": "_TMP_V5_EyeR_SmoothJoin",
    "tongue": "V5_PlushTongue",
    "arm_l": "V5_PlushArmL",
    "arm_r": "V5_PlushArmR",
}
archive = {}
for label, name in names.items():
    obj = bpy.data.objects[name]
    mesh = obj.data
    mesh.calc_loop_triangles()
    coordinates = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    indices = np.empty(len(mesh.loop_triangles)*3, dtype=np.int32)
    mesh.vertices.foreach_get("co", coordinates)
    mesh.loop_triangles.foreach_get("vertices", indices)
    matrix = np.array(obj.matrix_world, dtype=float)
    vertices = coordinates.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
    if label == "tongue":
        vertices += (220.08,-305.14,-1.32)  # Project notes document the seated pose.
    archive[label] = (vertices - (462.9,-8.35,0))[indices.reshape(-1,3)]
np.savez_compressed(folder / "source_triangles.npz", **archive)
