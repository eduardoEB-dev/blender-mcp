# Shared self-intersection validator failure

Preserved original traceback in [neck_intersections.log](../neck_intersections.log), and the earlier stopped diagnostic retry in [neck_intersections_retry.log](../neck_intersections_retry.log). This feasibility study did not rerun, modify, bypass or replace the validator. The source mesh is the saved `_TMP_Head_V5SmoothEyes_UpperFace` object. The source hash is in [source_hash.json](source_hash.json); the installed validator file hash at feasibility review is in [validator_current_hash.json](validator_current_hash.json).

Original command from the workspace root, using Blender 5.1.2 installed at the path below.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' -b 'Projects/SnoopyCandle/Blender/ChubbyBeagleCandle.blend' --python-exit-code 1 -P 'C:/Users/eduar/.agents/skills/blender-asset-qa/scripts/self_intersect.py' -- --objects _TMP_Head_V5SmoothEyes_UpperFace --center 462.9,-8.35,176 --radius 73 --max-list 20
```

Self mode, no against object, default tolerance and weld, no new-face attribute. World-space center and radius are in model units, equivalent to millimeters. The exception occurs at line 174 inside `_classify` on `cb = b[[j for j in range(3) if sb[j] not in shared][0]]`: **IndexError: list index out of range**. The first checkpoint's retry added `--weld 0.000001` with identical other parameters and was stopped without a result. The logs establish no intersection counts. The sampled area, orientation and envelope checks in the feasibility study answer separate geometric questions.
