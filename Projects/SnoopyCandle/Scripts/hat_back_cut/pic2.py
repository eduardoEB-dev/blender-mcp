exec(open("pic.py").read().split('shot("p_hat')[0])
def rep(k,f):
    z=np.load(f); m=bpy.data.meshes.new(k+"n"); m.from_pydata(z["v"].tolist(),[],z["t"].tolist()); m.materials.append(O[k].data.materials[0]); O[k].data=m
shot("a_asm_old.png",(.55,-.83,.45),list(col),(456,0,250),230); shot("a_low_old.png",(.55,-.83,.12),list(col),(456,0,250),230)
rep("Hat","new/Hat_full.npz"); rep("Cuff","new/Cuff_full.npz")
shot("a_asm_new.png",(.55,-.83,.45),list(col),(456,0,250),230); shot("a_low_new.png",(.55,-.83,.12),list(col),(456,0,250),230)
shot("b_hat.png",(.75,-.6,.45),["Hat"]); shot("b_cuff_under.png",(-.3,.6,.9),["Cuff"]); shot("b_cuff_top.png",(-.55,.83,-.7),["Cuff"]); shot("b_side_l.png",(.99,-.1,.3),list(col),(456,0,250),230)
