"""M5 review 1: read gp_elite/dimensions.py at HEAD with ast (no import, no
run) and list, in _feature_index, every condition under which it raises and
every comparison it makes: does a key beyond the number of features (an
index, 'X[i]' or 'Xi') raise ValueError, as the CHANGELOG says ("a key that
names no feature raises ValueError")? Then show how _leaf_dim treats a
feature that has no entry.
    PYTHONDONTWRITEBYTECODE=1 python3 feature_index_ast.py > feature_index_ast.txt
"""
import ast
import subprocess

REPO = "/home/user/gp-elite"
src = subprocess.run(["git", "-C", REPO, "show", "HEAD:gp_elite/dimensions.py"],
                     capture_output=True, text=True).stdout
tree = ast.parse(src)
fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}

f = fns["_feature_index"]
print("_feature_index, lines %d-%d of gp_elite/dimensions.py (HEAD)" % (f.lineno, f.end_lineno))
print("  its parameters: %s" % [a.arg for a in f.args.args])
for node in ast.walk(f):
    if isinstance(node, ast.If):
        print("  line %d  if %s" % (node.lineno, ast.unparse(node.test)))
    elif isinstance(node, ast.Return):
        print("  line %d    return %s" % (node.lineno, ast.unparse(node.value)))
    elif isinstance(node, ast.Raise):
        print("  line %d    raise %s" % (node.lineno, ast.unparse(node.exc)[:70]))
uses_len = any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "len"
               for n in ast.walk(f))
print("  calls len() (a bound on the number of features): %s" % uses_len)

g = fns["_leaf_dim"]
print("\n_leaf_dim, lines %d-%d:" % (g.lineno, g.end_lineno))
for line in src.splitlines()[g.lineno - 1:g.end_lineno]:
    print("  | " + line)

c = fns["check_dimensions"]
print("\ncheck_dimensions, lines %d-%d: the loop over the keys" % (c.lineno, c.end_lineno))
for node in ast.walk(c):
    if isinstance(node, ast.For):
        print("  | " + ast.unparse(node).replace("\n", "\n  | "))

old = subprocess.run(["git", "-C", REPO, "show", "1771664:gp_elite/dimensions.py"],
                     capture_output=True, text=True).stdout
ot = ast.parse(old)
oc = [n for n in ot.body if isinstance(n, ast.FunctionDef) and n.name == "check_dimensions"][0]
print("\n1.5.0 (1771664) check_dimensions: the loop over the keys")
for node in ast.walk(oc):
    if isinstance(node, ast.For):
        print("  | " + ast.unparse(node).replace("\n", "\n  | "))
