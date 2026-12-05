import json, re, subprocess, unicodedata
# which code points does Node (Unicode 17) treat as a word char that Python (15.1) does not?
out = subprocess.run(["node", "-e", """
const W=/^[\\p{L}\\p{N}_]$/u, o=[];
for(let cp=0;cp<0x110000;cp++){ if(cp>=0xD800&&cp<=0xDFFF)continue; if(W.test(String.fromCodePoint(cp))) o.push(cp);}
console.log(JSON.stringify(o));"""], capture_output=True, text=True).stdout
js = json.loads(out)
extra = [cp for cp in js if not re.match(r"\w", chr(cp))]
assigned_in_py = [hex(cp) for cp in extra if unicodedata.category(chr(cp)) != "Cn"]
print("jsOnly", len(extra), "of which already assigned in Python's Unicode 15.1:", len(assigned_in_py), assigned_in_py[:10])
