import pickle, json
r = pickle.load(open('repNew.pkl','rb'))
print('KEYS:', list(r.keys()))
for k, v in r.items():
    s = str(v)
    print(k, '->', s[:400])
