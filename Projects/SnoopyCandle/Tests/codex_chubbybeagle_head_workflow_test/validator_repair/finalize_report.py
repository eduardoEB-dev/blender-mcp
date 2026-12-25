import json
from pathlib import Path

folder=Path(__file__).parent
name="_TMP_Head_V5SmoothEyes_UpperFace"
rows=[]
details=[]
for stem, label in (("chubbybeagle","Default"),("chubbybeagle_fine","Weld 1e-6")):
    lines=(folder/(stem+".log")).read_text().splitlines()
    result=next((json.loads(line[8:])["results"][name] for line in lines if line.startswith("@@JSON@@")),None)
    time=next((line.split()[1] for line in lines if line.startswith("RUNTIME_S ")),None)
    if not result or time is None:
        raise SystemExit(f"Awaiting complete result for {stem}")
    rows.append(f'| ChubbyBeagle, {label} | Complete and report actual defects | Completed; mesh status {result["status"]} | PASS for validator execution | {float(time):.2f} s scan |')
    details.append(
        f'- **{label}** ([raw JSON log]({stem}.log), tolerance {result["tol"]:.6g} mm, weld {result["weld"]:.6g} mm): '
        f'{result["triangles"]:,} triangles, {result["candidate_pairs"]:,} broad-phase pairs and {result["classified_pairs"]:,} pairs classified. '
        f'{result["crossing"]:,} crossing pairs, {result["overlap"]:,} overlaps, {result["contact"]:,} contacts, '
        f'{result["ambiguous"]:,} ambiguous pairs, {result["degenerate_triangles"]:,} exact degenerate triangles and '
        f'{result["weld_collapsed_triangles"]:,} weld-collapsed triangles. Mesh result **{result["status"]}**.'
    )
geometry=json.loads((folder/"source_geometry.json").read_text())
details.append(f'- The [source census](source_geometry.json) independently counts {geometry["regional_exact_coordinate_duplicate_groups"]} exact-coordinate duplicate-triangle groups ({geometry["regional_exact_coordinate_duplicate_pairs"]} pairs) in the region. All {geometry["whole_source_edge_face_incidence"]["2"]:,} base-mesh edges have two incident faces; these geometric defects can therefore coexist with closed edge incidence.')
p=folder/"implementation_report.md"
s=p.read_text(encoding="utf-8-sig")
s=s.replace("CHUBBYBEAGLE_ROWS","\n".join(rows)).replace("CHUBBYBEAGLE_DETAILS","\n".join(details))
p.write_text(s,encoding="utf-8")
print("\n".join(rows+details))
